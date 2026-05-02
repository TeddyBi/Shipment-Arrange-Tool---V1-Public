"""Config Master reader."""

from __future__ import annotations

from pathlib import Path

from loguru import logger
from openpyxl import load_workbook

from orr_scheduler.config.constants import (
    COL_GROUP_INDEX_UPN,
    COL_GROUP_INDEX_VAL,
    COL_MPQ_UPN,
    COL_MPQ_VAL,
    COL_PROJECT_UPN,
    COL_PROJECT_VAL,
    MRP_DATA_START_ROW,
    SHEET_MRP_SETTING,
    SHEET_STOCK_ADJUST,
)
from orr_scheduler.domain.config_master import ConfigMaster
from orr_scheduler.domain.material import Material
from orr_scheduler.domain.stock_adjust import StockAdjustment
from orr_scheduler.io.normalize import normalize_key, parse_date, parse_int
from orr_scheduler.utils.exceptions import ConfigSchemaError, FileReadError


class ConfigMasterReader:
    """Reader for Config Master Excel file."""

    def __init__(self, path: Path) -> None:
        """Initialize reader.

        Args:
            path: Path to Config Master .xlsx file
        """
        self.path = path

    def load(self) -> ConfigMaster:
        """Load the entire Config Master file.

        Returns:
            ConfigMaster object with materials and stock adjustments

        Raises:
            FileReadError: file cannot be opened
            ConfigSchemaError: required sheet/column missing
        """
        if not self.path.exists():
            raise FileReadError(f"Config Master not found: {self.path}")

        try:
            wb = load_workbook(self.path, data_only=True, read_only=False)
        except Exception as exc:
            raise FileReadError(f"Cannot open Config Master: {exc}") from exc

        # Validate sheet presence
        for sheet in [SHEET_MRP_SETTING, SHEET_STOCK_ADJUST]:
            if sheet not in wb.sheetnames:
                raise ConfigSchemaError(f"Missing required sheet: {sheet}")

        materials = self._load_materials(wb[SHEET_MRP_SETTING])
        stock_adjustments = self._load_stock_adjustments(wb[SHEET_STOCK_ADJUST])

        logger.info(
            f"Loaded {len(materials)} materials, {len(stock_adjustments)} stock adjustments"
        )
        return ConfigMaster(materials=materials, stock_adjustments=stock_adjustments)

    def _load_materials(self, ws) -> dict[str, Material]:  # type: ignore[no-untyped-def]
        """Read 3 sub-tables (Group Index | Project | MPQ) and merge by UPN."""
        materials: dict[str, Material] = {}
        invalid_int = -9999  # sentinel value for invalid int

        # Walk Group Index table (cols A-B)
        for row in ws.iter_rows(min_row=MRP_DATA_START_ROW, values_only=True):
            upn_raw = row[COL_GROUP_INDEX_UPN - 1]
            val = row[COL_GROUP_INDEX_VAL - 1]
            upn = normalize_key(upn_raw)
            if not upn:
                continue
            gi = parse_int(val, default=invalid_int)
            gi_val = None if gi == invalid_int else gi
            mat = materials.setdefault(upn, Material(upn=upn))
            mat.group_index = gi_val

        # Walk Project table (cols F-G)
        for row in ws.iter_rows(min_row=MRP_DATA_START_ROW, values_only=True):
            upn_raw = row[COL_PROJECT_UPN - 1]
            val = row[COL_PROJECT_VAL - 1]
            upn = normalize_key(upn_raw)
            if not upn:
                continue
            mat = materials.setdefault(upn, Material(upn=upn))
            if val:
                mat.project = [p.strip() for p in str(val).split("/") if p.strip()]

        # Walk MPQ table (cols K-L)
        for row in ws.iter_rows(min_row=MRP_DATA_START_ROW, values_only=True):
            upn_raw = row[COL_MPQ_UPN - 1]
            val = row[COL_MPQ_VAL - 1]
            upn = normalize_key(upn_raw)
            if not upn:
                continue
            mat = materials.setdefault(upn, Material(upn=upn))
            mpq = parse_int(val, default=invalid_int)
            if mpq != invalid_int:
                mat.mpq = mpq

        return materials

    def _load_stock_adjustments(self, ws) -> dict[str, StockAdjustment]:  # type: ignore[no-untyped-def]
        """Read Stock Adjust sheet: A=UPN, B=Qty, C=Date.

        Each UPN appears at most once (D-04 / Q-F1-04). If duplicate, last-write-wins
        and verifier V18 emits warning.
        """
        adjustments: dict[str, StockAdjustment] = {}
        for row in ws.iter_rows(min_row=2, max_col=3, values_only=True):
            upn_raw, qty_raw, date_raw = row
            upn = normalize_key(upn_raw)
            if not upn:
                continue
            qty = parse_int(qty_raw)
            adjust_date = parse_date(date_raw)
            if adjust_date is None:
                logger.warning(f"Stock Adjust: UPN {upn} has invalid date, skipped")
                continue
            adjustments[upn] = StockAdjustment(
                upn=upn, qty=qty, adjust_date=adjust_date
            )
        return adjustments
