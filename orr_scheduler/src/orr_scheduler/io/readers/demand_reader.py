"""Demand file reader."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import xlrd
from loguru import logger
from xlrd.xldate import xldate_as_datetime

from orr_scheduler.config.constants import (
    DEMAND_COL_BL,
    DEMAND_COL_REMARK,
    DEMAND_COL_STOCK,
    DEMAND_COL_UPN,
    DEMAND_COL_WEEK_START,
    DEMAND_DATA_START_ROW,
    REMARK_CFM_PO,
    REMARK_CUM_DELTA,
    REMARK_DEMAND,
)
from orr_scheduler.domain.demand import DemandBlock, DemandFile, WeekColumn
from orr_scheduler.io.normalize import normalize_key, parse_date, parse_int
from orr_scheduler.utils.exceptions import DemandSchemaError, FileReadError


class DemandReader:
    """Reader for Weekly Demand .xls file."""

    def __init__(self, path: Path) -> None:
        """Initialize reader.

        Args:
            path: Path to Demand .xls file
        """
        self.path = path

    def load(self) -> DemandFile:
        """Load the entire Demand file.

        Returns:
            DemandFile object with blocks and week columns

        Raises:
            FileReadError: file cannot be opened
            DemandSchemaError: required columns missing
        """
        if not self.path.exists():
            raise FileReadError(f"Demand file not found: {self.path}")

        try:
            book = xlrd.open_workbook(str(self.path))
        except Exception as exc:
            raise FileReadError(f"Cannot open Demand file: {exc}") from exc

        sheet = book.sheet_by_index(0)
        sheet_name = normalize_key(sheet.name)

        # Detect week columns from row 1 (0-based row 0)
        week_columns = self._detect_week_columns(sheet, book.datemode)
        if not week_columns:
            raise DemandSchemaError(
                "No valid date columns found in row 1 from N1 onward"
            )

        # Read raw rows for write-back
        raw_rows: list[list[Any]] = []
        for r in range(sheet.nrows):
            raw_rows.append([sheet.cell_value(r, c) for c in range(sheet.ncols)])

        blocks = self._parse_blocks(sheet, week_columns)

        logger.info(f"Loaded {len(blocks)} demand blocks, {len(week_columns)} weeks")
        return DemandFile(
            sheet_name=sheet_name,
            week_columns=week_columns,
            blocks=blocks,
            raw_rows=raw_rows,
        )

    def _detect_week_columns(self, sheet, datemode: int) -> list[WeekColumn]:  # type: ignore[no-untyped-def]
        """Walk row 0 from col N (index 13) onward; collect cells with valid dates."""
        result: list[WeekColumn] = []
        row1 = 0  # 0-based row 1 of file
        row2 = 1
        for c in range(DEMAND_COL_WEEK_START - 1, sheet.ncols):
            cell_val = sheet.cell_value(row1, c)
            if cell_val == "" or cell_val is None:
                continue
            # xlrd returns dates as float in datemode
            dt = None
            if isinstance(cell_val, float):
                try:
                    dt = xldate_as_datetime(cell_val, datemode).date()
                except Exception:
                    dt = None
            elif isinstance(cell_val, str):
                dt = parse_date(cell_val)

            if dt is None:
                continue

            label = normalize_key(sheet.cell_value(row2, c))
            result.append(WeekColumn(col_index=c, week_date=dt, week_label=label))
        return result

    def _parse_blocks(self, sheet, week_columns: list[WeekColumn]) -> list[DemandBlock]:  # type: ignore[no-untyped-def]
        """Walk data rows, expecting groups of 3: Demand / CFM PO / Cum. Delta."""
        blocks: list[DemandBlock] = []
        r = DEMAND_DATA_START_ROW - 1  # 0-based

        while r < sheet.nrows:
            remark = normalize_key(sheet.cell_value(r, DEMAND_COL_REMARK - 1))
            if remark == "":
                r += 1
                continue

            if remark != REMARK_DEMAND:
                # malformed; skip & let verifier catch
                r += 1
                continue

            # Expect 3-row block starting at r
            if r + 2 >= sheet.nrows:
                logger.warning(f"Block at row {r+1} truncated")
                break

            r2 = normalize_key(sheet.cell_value(r + 1, DEMAND_COL_REMARK - 1))
            r3 = normalize_key(sheet.cell_value(r + 2, DEMAND_COL_REMARK - 1))

            if r2 != REMARK_CFM_PO or r3 != REMARK_CUM_DELTA:
                logger.warning(f"Block at row {r+1} has wrong sub-rows: {r2}, {r3}")
                r += 1
                continue

            upn = normalize_key(sheet.cell_value(r, DEMAND_COL_UPN - 1))
            stock = parse_int(sheet.cell_value(r, DEMAND_COL_STOCK - 1))
            bl = parse_int(sheet.cell_value(r, DEMAND_COL_BL - 1))

            weekly_demand: dict[int, int] = {}
            weekly_cfm_po: dict[int, int] = {}
            for wc in week_columns:
                weekly_demand[wc.col_index] = parse_int(
                    sheet.cell_value(r, wc.col_index)
                )
                weekly_cfm_po[wc.col_index] = parse_int(
                    sheet.cell_value(r + 1, wc.col_index)
                )

            blocks.append(
                DemandBlock(
                    upn=upn,
                    row_demand=r,
                    stock=stock,
                    bl=bl,
                    weekly_demand=weekly_demand,
                    weekly_cfm_po=weekly_cfm_po,
                )
            )
            r += 3

        return blocks
