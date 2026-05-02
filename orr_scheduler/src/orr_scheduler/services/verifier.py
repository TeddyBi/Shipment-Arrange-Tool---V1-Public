"""Verifier service - validates Config Master and Demand files.

Implements 21 V-codes (V01-V21) per IMPLEMENTATION_PLAN.md §8.2.
"""

from __future__ import annotations

from pathlib import Path

from loguru import logger

from orr_scheduler.domain.config_master import ConfigMaster
from orr_scheduler.domain.demand import DemandFile
from orr_scheduler.domain.verification import CheckResult, VerificationReport

MAX_DETAIL_ITEMS = 10  # Max items to show in details


class Verifier:
    """Verifier for Config Master and Demand files."""

    def __init__(
        self, *, config_path: Path, demand_path: Path, output_dir: Path
    ) -> None:
        """Initialize verifier.

        Args:
            config_path: Path to Config Master .xlsx
            demand_path: Path to Demand .xls
            output_dir: Output directory for results
        """
        self.config_path = config_path
        self.demand_path = demand_path
        self.output_dir = output_dir

    def run_pre_load(self) -> VerificationReport:
        """Run pre-load checks (V01, V02, V19).

        Returns:
            VerificationReport with results
        """
        results: list[CheckResult] = []

        # V01: Config Master file exists
        if not self.config_path.exists():
            results.append(
                CheckResult(
                    code="V01",
                    severity="ERROR",
                    title_vi="File Config Master không tồn tại",
                    message_en="Config Master file not found",
                    details=[str(self.config_path)],
                )
            )

        # V02: Demand file exists
        if not self.demand_path.exists():
            results.append(
                CheckResult(
                    code="V02",
                    severity="ERROR",
                    title_vi="File Demand không tồn tại",
                    message_en="Demand file not found",
                    details=[str(self.demand_path)],
                )
            )

        # V19: Output directory exists or can be created
        if not self.output_dir.exists():
            try:
                self.output_dir.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                results.append(
                    CheckResult(
                        code="V19",
                        severity="ERROR",
                        title_vi="Không thể tạo thư mục output",
                        message_en="Cannot create output directory",
                        details=[str(e)],
                    )
                )

        return VerificationReport(results=results)

    def run_all(self, config: ConfigMaster, demand: DemandFile) -> VerificationReport:
        """Run all checks with loaded data (V03-V21).

        Args:
            config: Loaded Config Master
            demand: Loaded Demand file

        Returns:
            VerificationReport with all results
        """
        results: list[CheckResult] = []

        # V03-V08: Schema validation
        results.extend(self._check_schema(config, demand))

        # V09-V11: Material data completeness
        results.extend(self._check_material_data(config, demand))

        # V12-V14: Stock adjustments
        results.extend(self._check_stock_adjustments(config, demand))

        # V15-V18: Demand blocks
        results.extend(self._check_demand_blocks(demand))

        # V20-V21: Business rules
        results.extend(self._check_business_rules(config, demand))

        error_count = len([r for r in results if r.severity == "ERROR"])
        warn_count = len([r for r in results if r.severity == "WARN"])
        logger.info(
            f"Verification complete: {error_count} errors, {warn_count} warnings"
        )

        return VerificationReport(results=results)

    def _check_schema(
        self, config: ConfigMaster, demand: DemandFile
    ) -> list[CheckResult]:
        """V03-V08: Schema validation."""
        results: list[CheckResult] = []

        # V04: Demand has week columns
        if not demand.week_columns:
            results.append(
                CheckResult(
                    code="V04",
                    severity="ERROR",
                    title_vi="Không tìm thấy cột tuần",
                    message_en="No week columns found in Demand file",
                    details=["Expected date columns from N1 onward"],
                )
            )

        # V05: At least 1 demand block
        if not demand.blocks:
            results.append(
                CheckResult(
                    code="V05",
                    severity="WARN",
                    title_vi="Không có demand block",
                    message_en="No demand blocks found",
                    details=["File may be empty"],
                )
            )

        # V06: Week dates are 7 days apart
        for i in range(len(demand.week_columns) - 1):
            wc1 = demand.week_columns[i]
            wc2 = demand.week_columns[i + 1]
            delta = (wc2.week_date - wc1.week_date).days
            if delta != 7:
                detail = (
                    f"{wc1.week_label} ({wc1.week_date}) to "
                    f"{wc2.week_label} ({wc2.week_date}): {delta} days"
                )
                results.append(
                    CheckResult(
                        code="V06",
                        severity="ERROR",
                        title_vi="Khoảng cách tuần không đúng 7 ngày",
                        message_en="Week dates not 7 days apart",
                        details=[detail],
                    )
                )

        # V07: All demand blocks have UPN
        for block in demand.blocks:
            if not block.upn:
                results.append(
                    CheckResult(
                        code="V07",
                        severity="ERROR",
                        title_vi="Block thiếu UPN",
                        message_en="Demand block missing UPN",
                        details=[f"Row {block.row_demand + 1}"],
                    )
                )

        # V08: All UPNs are unique (no duplicates)
        upn_counts: dict[str, int] = {}
        for block in demand.blocks:
            upn_counts[block.upn] = upn_counts.get(block.upn, 0) + 1
        duplicates = [upn for upn, count in upn_counts.items() if count > 1]
        if duplicates:
            shown = duplicates[:MAX_DETAIL_ITEMS]
            more = "..." if len(duplicates) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V08",
                    severity="ERROR",
                    title_vi="UPN trùng lặp",
                    message_en="Duplicate UPNs in Demand file",
                    details=[f"Duplicates: {', '.join(shown)}{more}"],
                )
            )

        return results

    def _check_material_data(
        self, config: ConfigMaster, demand: DemandFile
    ) -> list[CheckResult]:
        """V09-V11: Material data completeness."""
        results: list[CheckResult] = []

        upns_in_demand = {block.upn for block in demand.blocks}

        missing_group = []
        missing_mpq = []
        missing_project = []

        for upn in upns_in_demand:
            mat = config.get_material(upn)
            if mat is None:
                missing_group.append(upn)
                missing_mpq.append(upn)
                missing_project.append(upn)
            else:
                if mat.group_index is None:
                    missing_group.append(upn)
                if mat.mpq is None:
                    missing_mpq.append(upn)
                if not mat.project:
                    missing_project.append(upn)

        # V09: Missing Group Index
        if missing_group:
            shown = missing_group[:MAX_DETAIL_ITEMS]
            more = "..." if len(missing_group) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V09",
                    severity="WARN",
                    title_vi=f"{len(missing_group)} UPN thiếu Group Index",
                    message_en=f"{len(missing_group)} UPNs missing Group Index",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        # V10: Missing MPQ
        if missing_mpq:
            shown = missing_mpq[:MAX_DETAIL_ITEMS]
            more = "..." if len(missing_mpq) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V10",
                    severity="WARN",
                    title_vi=f"{len(missing_mpq)} UPN thiếu MPQ",
                    message_en=f"{len(missing_mpq)} UPNs missing MPQ",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        # V11: Missing Project
        if missing_project:
            shown = missing_project[:MAX_DETAIL_ITEMS]
            more = "..." if len(missing_project) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V11",
                    severity="WARN",
                    title_vi=f"{len(missing_project)} UPN thiếu Project",
                    message_en=f"{len(missing_project)} UPNs missing Project",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        return results

    def _check_stock_adjustments(
        self, config: ConfigMaster, demand: DemandFile
    ) -> list[CheckResult]:
        """V12-V14: Stock adjustment validation."""
        results: list[CheckResult] = []

        week_dates = {wc.week_date for wc in demand.week_columns}

        # V12: Stock adjust qty >= 0
        negative_qty = []
        for upn, adj in config.stock_adjustments.items():
            if adj.qty < 0:
                negative_qty.append(f"{upn} ({adj.qty})")
        if negative_qty:
            shown = negative_qty[:MAX_DETAIL_ITEMS]
            more = "..." if len(negative_qty) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V12",
                    severity="ERROR",
                    title_vi="Stock adjustment có qty âm",
                    message_en="Stock adjustments with negative qty",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        # V13: Stock adjust date must match a week date
        date_mismatch = []
        for upn, adj in config.stock_adjustments.items():
            if adj.adjust_date not in week_dates:
                date_mismatch.append(f"{upn} ({adj.adjust_date})")
        if date_mismatch:
            shown = date_mismatch[:MAX_DETAIL_ITEMS]
            more = "..." if len(date_mismatch) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V13",
                    severity="ERROR",
                    title_vi="Ngày stock adjustment không khớp tuần",
                    message_en="Stock adjustment dates don't match week dates",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        return results

    def _check_demand_blocks(self, demand: DemandFile) -> list[CheckResult]:
        """V15-V18: Demand block validation."""
        results: list[CheckResult] = []

        # V15: Stock >= 0
        negative_stock = []
        for block in demand.blocks:
            if block.stock < 0:
                negative_stock.append(f"{block.upn} ({block.stock})")
        if negative_stock:
            shown = negative_stock[:MAX_DETAIL_ITEMS]
            more = "..." if len(negative_stock) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V15",
                    severity="ERROR",
                    title_vi="Block có stock âm",
                    message_en="Demand blocks with negative stock",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        # V16: B/L >= 0
        negative_bl = []
        for block in demand.blocks:
            if block.bl < 0:
                negative_bl.append(f"{block.upn} ({block.bl})")
        if negative_bl:
            shown = negative_bl[:MAX_DETAIL_ITEMS]
            more = "..." if len(negative_bl) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V16",
                    severity="ERROR",
                    title_vi="Block có B/L âm",
                    message_en="Demand blocks with negative B/L",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        # V17: Weekly demand >= 0
        negative_demand = []
        for block in demand.blocks:
            for col_idx, qty in block.weekly_demand.items():
                if qty < 0:
                    negative_demand.append(f"{block.upn} col {col_idx} ({qty})")
        if negative_demand:
            shown = negative_demand[:MAX_DETAIL_ITEMS]
            more = "..." if len(negative_demand) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V17",
                    severity="ERROR",
                    title_vi="Weekly demand có giá trị âm",
                    message_en="Negative weekly demand values",
                    details=[f"Entries: {', '.join(shown)}{more}"],
                )
            )

        # V18: Weekly CFM PO >= 0
        negative_cfm = []
        for block in demand.blocks:
            for col_idx, qty in block.weekly_cfm_po.items():
                if qty < 0:
                    negative_cfm.append(f"{block.upn} col {col_idx} ({qty})")
        if negative_cfm:
            shown = negative_cfm[:MAX_DETAIL_ITEMS]
            more = "..." if len(negative_cfm) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V18",
                    severity="ERROR",
                    title_vi="Weekly CFM PO có giá trị âm",
                    message_en="Negative weekly CFM PO values",
                    details=[f"Entries: {', '.join(shown)}{more}"],
                )
            )

        return results

    def _check_business_rules(
        self, config: ConfigMaster, demand: DemandFile
    ) -> list[CheckResult]:
        """V20-V21: Business rule validation."""
        results: list[CheckResult] = []

        # V20: Group Index must be > 0 if present
        invalid_gi = []
        for upn, mat in config.materials.items():
            if mat.group_index is not None and mat.group_index <= 0:
                invalid_gi.append(f"{upn} (GI={mat.group_index})")
        if invalid_gi:
            shown = invalid_gi[:MAX_DETAIL_ITEMS]
            more = "..." if len(invalid_gi) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V20",
                    severity="ERROR",
                    title_vi="Group Index không hợp lệ (<= 0)",
                    message_en="Materials with invalid Group Index (<= 0)",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        # V21: UPNs in demand should exist in Config Master (warning only)
        upns_in_demand = {block.upn for block in demand.blocks}
        upns_in_config = set(config.materials.keys())
        missing_in_config = upns_in_demand - upns_in_config
        if missing_in_config:
            shown = list(missing_in_config)[:MAX_DETAIL_ITEMS]
            more = "..." if len(missing_in_config) > MAX_DETAIL_ITEMS else ""
            results.append(
                CheckResult(
                    code="V21",
                    severity="WARN",
                    title_vi=f"{len(missing_in_config)} UPN không có trong Config Master",
                    message_en=f"{len(missing_in_config)} UPNs in Demand not found in Config Master",
                    details=[f"UPNs: {', '.join(shown)}{more}"],
                )
            )

        return results
