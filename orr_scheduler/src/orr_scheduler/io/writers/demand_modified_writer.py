"""Demand modified writer."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from loguru import logger
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from orr_scheduler.config.constants import (
    OUTPUT_SHEET_DEMAND_DETAIL,
    OUTPUT_SHEET_GROUP_DEMAND,
    OUTPUT_SHEET_NO_DATA,
)
from orr_scheduler.domain.demand import DemandFile
from orr_scheduler.domain.processed import GroupSummary, NoDataMaterial, ProcessedBlock


class DemandModifiedWriter:
    """Writer for Weekly Demand Modified output."""

    BOLD = Font(bold=True)
    GROUP_TOTAL_FILL = PatternFill("solid", fgColor="FFD0E4F5")
    NUM_FMT = "#,##0;[Red]-#,##0"
    DATE_FMT = "m/d/yyyy"

    def write(
        self,
        output_dir: Path,
        demand: DemandFile,
        processed: list[ProcessedBlock],
        groups: list[GroupSummary],
        no_data: list[NoDataMaterial],
    ) -> Path:
        """Write output file with 3 sheets.

        Args:
            output_dir: Output directory
            demand: Original demand file data
            processed: Processed blocks
            groups: Group summaries
            no_data: No data materials

        Returns:
            Path to created file
        """
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = output_dir / f"Weekly_Demand_Modified_{ts}.xlsx"

        wb = Workbook()
        wb.remove(wb.active)  # Remove default sheet

        # Sheet 1: Demand Detail
        self._write_demand_detail(wb, demand, processed)

        # Sheet 2: Group Demand
        self._write_group_demand(wb, demand, groups)

        # Sheet 3: No Data Material
        self._write_no_data(wb, no_data)

        wb.save(output_path)
        logger.info(f"Wrote output file: {output_path}")
        return output_path

    def _write_demand_detail(
        self, wb: Workbook, demand: DemandFile, processed: list[ProcessedBlock]
    ) -> None:
        """Write Demand Detail sheet."""
        ws = wb.create_sheet(OUTPUT_SHEET_DEMAND_DETAIL)

        # Copy raw rows (headers + all data)
        for r_idx, row in enumerate(demand.raw_rows, start=1):
            for c_idx, val in enumerate(row, start=1):
                ws.cell(r_idx, c_idx, val)

        # Update with processed data
        for block in processed:
            row_demand = block.row_demand + 1  # 1-indexed
            # Update group index (col C = 3) for all 3 rows
            ws.cell(row_demand, 3, block.group_index)
            ws.cell(row_demand + 1, 3, block.group_index)
            ws.cell(row_demand + 2, 3, block.group_index)

            # Update UPN (col D = 4) for CFM PO and Cum.Delta rows
            ws.cell(row_demand + 1, 4, block.upn)
            ws.cell(row_demand + 2, 4, block.upn)

            # Update Cum.Delta values (row_demand+2)
            for col_idx, val in block.weekly_cum_delta.items():
                ws.cell(row_demand + 2, col_idx + 1, val)

        # Apply formatting
        for col in range(1, ws.max_column + 1):
            ws.cell(1, col).font = self.BOLD
            ws.cell(2, col).font = self.BOLD

        # Numeric format for cols L onwards (12+)
        for row in range(3, ws.max_row + 1):
            for col in range(12, ws.max_column + 1):
                ws.cell(row, col).number_format = self.NUM_FMT

        # Freeze pane at A3
        ws.freeze_panes = "A3"

    def _write_group_demand(
        self, wb: Workbook, demand: DemandFile, groups: list[GroupSummary]
    ) -> None:
        """Write Group Demand sheet."""
        ws = wb.create_sheet(OUTPUT_SHEET_GROUP_DEMAND)

        # Row 1: week dates
        ws.cell(1, 1, "")
        ws.cell(1, 2, "")
        ws.cell(1, 3, "")
        ws.cell(1, 4, "")
        for i, wc in enumerate(demand.week_columns):
            ws.cell(1, 5 + i, wc.week_date)
            ws.cell(1, 5 + i).number_format = self.DATE_FMT

        # Row 2: headers
        ws.cell(2, 1, "Group Index")
        ws.cell(2, 2, "Material in group")
        ws.cell(2, 3, "Strategy")
        ws.cell(2, 4, "Tag")
        for i, wc in enumerate(demand.week_columns):
            ws.cell(2, 5 + i, wc.week_label)

        # Apply bold to rows 1-2
        for col in range(1, 5 + len(demand.week_columns)):
            ws.cell(1, col).font = self.BOLD
            ws.cell(2, col).font = self.BOLD

        # Data rows
        current_row = 3
        for group in groups:
            # Material rows
            for mat in group.materials:
                ws.cell(current_row, 1, group.group_index)
                ws.cell(current_row, 2, mat.upn)
                ws.cell(current_row, 3, "")
                ws.cell(current_row, 4, "CUM Demand")
                for i, wc in enumerate(demand.week_columns):
                    val = mat.weekly_cum_demand.get(wc.col_index, 0)
                    ws.cell(current_row, 5 + i, val)
                    ws.cell(current_row, 5 + i).number_format = self.NUM_FMT
                current_row += 1

            # Group total row
            ws.cell(current_row, 1, group.group_index)
            ws.cell(current_row, 2, "")
            ws.cell(current_row, 3, "")
            ws.cell(current_row, 4, "CUM Delta")
            for i, wc in enumerate(demand.week_columns):
                val = group.weekly_group_cum_delta.get(wc.col_index, 0)
                ws.cell(current_row, 5 + i, val)
                ws.cell(current_row, 5 + i).number_format = self.NUM_FMT

            # Bold + fill for group total row
            for col in range(1, 5 + len(demand.week_columns)):
                ws.cell(current_row, col).font = self.BOLD
                ws.cell(current_row, col).fill = self.GROUP_TOTAL_FILL

            current_row += 1
            # Blank separator row
            current_row += 1

        # Freeze pane at E3
        ws.freeze_panes = "E3"

    def _write_no_data(self, wb: Workbook, no_data: list[NoDataMaterial]) -> None:
        """Write No Data Material sheet."""
        ws = wb.create_sheet(OUTPUT_SHEET_NO_DATA)

        # Headers
        ws.cell(1, 1, "UPN")
        ws.cell(1, 2, "Missing Group Index")
        ws.cell(1, 3, "Missing MPQ")
        ws.cell(1, 4, "Missing Project")
        ws.cell(1, 5, "Note")

        for col in range(1, 6):
            ws.cell(1, col).font = self.BOLD

        # Data
        for i, nd in enumerate(no_data, start=2):
            ws.cell(i, 1, nd.upn)
            ws.cell(i, 2, "Yes" if nd.missing_group_index else "")
            ws.cell(i, 3, "Yes" if nd.missing_mpq else "")
            ws.cell(i, 4, "Yes" if nd.missing_project else "")
            ws.cell(i, 5, nd.note)
