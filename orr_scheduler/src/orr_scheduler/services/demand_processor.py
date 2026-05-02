"""Demand processor service."""

from __future__ import annotations

from loguru import logger

from orr_scheduler.config.constants import DEMAND_COL_BL
from orr_scheduler.domain.config_master import ConfigMaster
from orr_scheduler.domain.demand import DemandBlock, DemandFile, WeekColumn
from orr_scheduler.domain.processed import NoDataMaterial, ProcessedBlock


class DemandProcessor:
    """Process demand blocks into processed blocks."""

    def __init__(self, config: ConfigMaster) -> None:
        """Initialize processor.

        Args:
            config: Config Master data
        """
        self.config = config

    def process(
        self, demand: DemandFile
    ) -> tuple[list[ProcessedBlock], list[NoDataMaterial]]:
        """Process all demand blocks.

        Returns:
            Tuple of (valid_blocks, no_data_materials)
            - Blocks WITHOUT group_index are excluded from valid_blocks
            - Any UPN missing group_index/mpq/project is added to no_data_materials
        """
        valid: list[ProcessedBlock] = []
        no_data: list[NoDataMaterial] = []

        for block in demand.blocks:
            mat = self.config.get_material(block.upn)

            if mat is None or not mat.has_group:
                # Cannot process for F1.1 outputs
                no_data.append(
                    NoDataMaterial(
                        upn=block.upn,
                        missing_group_index=True,
                        missing_mpq=(mat is None or mat.mpq is None),
                        missing_project=(mat is None or not mat.project),
                        note="Excluded from main outputs (no Group Index)",
                    )
                )
                logger.warning(f"UPN {block.upn} excluded — no Group Index")
                continue

            # Has group: process & check optional fields for warning
            cum_delta = self._compute_cum_delta(block, demand.week_columns)
            cum_demand = self._compute_cum_demand(block, demand.week_columns)

            valid.append(
                ProcessedBlock(
                    upn=block.upn,
                    group_index=mat.group_index,
                    stock=block.stock,
                    bl=block.bl,
                    weekly_demand=block.weekly_demand,
                    weekly_cum_delta=cum_delta,
                    weekly_cum_demand=cum_demand,
                    row_demand=block.row_demand,
                )
            )

            # Still warn if MPQ or Project missing
            missing_fields = mat.missing_fields  # list, e.g. ["MPQ"]
            if missing_fields:
                no_data.append(
                    NoDataMaterial(
                        upn=block.upn,
                        missing_group_index=False,
                        missing_mpq=mat.mpq is None,
                        missing_project=not mat.project,
                        note=f"Missing: {', '.join(missing_fields)}",
                    )
                )

        logger.info(f"Processed {len(valid)} blocks, {len(no_data)} no-data materials")
        return valid, no_data

    def _compute_cum_delta(
        self, block: DemandBlock, week_columns: list[WeekColumn]
    ) -> dict[int, int]:
        """Compute Cum.Delta for each week.

        Cum.Delta[M] = STOCK - B/L
        Cum.Delta[N] = Cum.Delta[M] - Demand[N] + adjust_qty (if date matches)
        Cum.Delta[col_i] = Cum.Delta[col_i-1] - Demand[col_i] + adjust_qty (if match)
        """
        result: dict[int, int] = {}
        bl_col = DEMAND_COL_BL - 1  # 0-based index of col M

        # Seed at col M
        seed = block.stock - block.bl
        result[bl_col] = seed

        adjust = self.config.get_stock_adjust(block.upn)

        prev = seed
        for wc in week_columns:
            demand_val = block.weekly_demand.get(wc.col_index, 0)
            adjust_qty = 0
            if adjust is not None and adjust.adjust_date == wc.week_date:
                adjust_qty = adjust.qty
            cur = prev - demand_val + adjust_qty
            result[wc.col_index] = cur
            prev = cur

        return result

    def _compute_cum_demand(
        self, block: DemandBlock, week_columns: list[WeekColumn]
    ) -> dict[int, int]:
        """Compute Cum.Demand for each week.

        CumDemand[M] = B/L (seed)
        CumDemand[col_i] = CumDemand[col_i-1] + Demand[col_i]
        """
        result: dict[int, int] = {}
        bl_col = DEMAND_COL_BL - 1
        result[bl_col] = block.bl

        prev = block.bl
        for wc in week_columns:
            cur = prev + block.weekly_demand.get(wc.col_index, 0)
            result[wc.col_index] = cur
            prev = cur

        return result
