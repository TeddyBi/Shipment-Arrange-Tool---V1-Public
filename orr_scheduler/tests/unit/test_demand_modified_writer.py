"""Test Demand Modified Writer."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from openpyxl import load_workbook

from orr_scheduler.domain.demand import DemandFile, DemandBlock, WeekColumn
from orr_scheduler.domain.processed import (
    GroupSummary,
    NoDataMaterial,
    ProcessedBlock,
)
from orr_scheduler.io.writers.demand_modified_writer import DemandModifiedWriter


@pytest.fixture
def tiny_demand_file() -> DemandFile:
    """Create tiny demand file."""
    wc1 = WeekColumn(col_index=13, week_date=date(2026, 4, 27), week_label="WK.18")
    wc2 = WeekColumn(col_index=14, week_date=date(2026, 5, 4), week_label="WK.19")

    # Raw rows (header + 1 block)
    raw_rows = [
        [""] * 13 + [date(2026, 4, 27), date(2026, 5, 4)],  # Row 1: dates
        [""] * 13 + ["WK.18", "WK.19"],  # Row 2: week labels
        ["", "", "", "MAT-001"] + [""] * 9 + [100, 200],  # Row 3: Demand
        ["", "", "", ""] + [""] * 9 + [0, 0],  # Row 4: CFM PO
        ["", "", "", ""] + [""] * 9 + [0, 0],  # Row 5: Cum.Delta (to be updated)
    ]

    block = DemandBlock(
        upn="MAT-001",
        row_demand=2,  # 0-indexed
        stock=1000,
        bl=200,
        weekly_demand={13: 100, 14: 200},
        weekly_cfm_po={13: 0, 14: 0},
    )

    return DemandFile(
        sheet_name="Sheet1",
        week_columns=[wc1, wc2],
        blocks=[block],
        raw_rows=raw_rows,
    )


@pytest.fixture
def tiny_processed() -> list[ProcessedBlock]:
    """Create tiny processed blocks."""
    return [
        ProcessedBlock(
            upn="MAT-001",
            group_index=1,
            stock=1000,
            bl=200,
            weekly_demand={13: 100, 14: 200},
            weekly_cum_delta={12: 800, 13: 700, 14: 500},
            weekly_cum_demand={12: 200, 13: 300, 14: 500},
            row_demand=2,
        )
    ]


@pytest.fixture
def tiny_groups(tiny_processed: list[ProcessedBlock]) -> list[GroupSummary]:
    """Create tiny group summaries."""
    return [
        GroupSummary(
            group_index=1,
            materials=tiny_processed,
            weekly_group_cum_delta={12: 800, 13: 700, 14: 500},
        )
    ]


@pytest.fixture
def tiny_no_data() -> list[NoDataMaterial]:
    """Create tiny no data materials."""
    return [
        NoDataMaterial(
            upn="MAT-999",
            missing_group_index=True,
            missing_mpq=True,
            missing_project=True,
            note="Test material",
        )
    ]


def test_write_creates_file(
    tmp_path: Path,
    tiny_demand_file: DemandFile,
    tiny_processed: list[ProcessedBlock],
    tiny_groups: list[GroupSummary],
    tiny_no_data: list[NoDataMaterial],
) -> None:
    """Test that writer creates output file."""
    writer = DemandModifiedWriter()
    out = writer.write(
        tmp_path, tiny_demand_file, tiny_processed, tiny_groups, tiny_no_data
    )

    assert out.exists()
    assert out.name.startswith("Weekly_Demand_Modified_")
    assert out.suffix == ".xlsx"


def test_write_has_three_sheets(
    tmp_path: Path,
    tiny_demand_file: DemandFile,
    tiny_processed: list[ProcessedBlock],
    tiny_groups: list[GroupSummary],
    tiny_no_data: list[NoDataMaterial],
) -> None:
    """Test that output has 3 sheets."""
    writer = DemandModifiedWriter()
    out = writer.write(
        tmp_path, tiny_demand_file, tiny_processed, tiny_groups, tiny_no_data
    )

    wb = load_workbook(out)
    assert "Demand Detail" in wb.sheetnames
    assert "Group Demand" in wb.sheetnames
    assert "No Data Material" in wb.sheetnames


def test_group_demand_structure(
    tmp_path: Path,
    tiny_demand_file: DemandFile,
    tiny_processed: list[ProcessedBlock],
    tiny_groups: list[GroupSummary],
    tiny_no_data: list[NoDataMaterial],
) -> None:
    """Test Group Demand sheet structure."""
    writer = DemandModifiedWriter()
    out = writer.write(
        tmp_path, tiny_demand_file, tiny_processed, tiny_groups, tiny_no_data
    )

    wb = load_workbook(out)
    gd = wb["Group Demand"]

    # Check headers
    assert gd["A2"].value == "Group Index"
    assert gd["B2"].value == "Material in group"
    assert gd["C2"].value == "Strategy"
    assert gd["D2"].value == "Tag"

    # Check material row
    assert gd["A3"].value == 1  # group_index
    assert gd["B3"].value == "MAT-001"  # upn
    assert gd["D3"].value == "CUM Demand"

    # Check group total row (row 4)
    assert gd["A4"].value == 1
    assert gd["D4"].value == "CUM Delta"


def test_no_data_sheet_structure(
    tmp_path: Path,
    tiny_demand_file: DemandFile,
    tiny_processed: list[ProcessedBlock],
    tiny_groups: list[GroupSummary],
    tiny_no_data: list[NoDataMaterial],
) -> None:
    """Test No Data Material sheet structure."""
    writer = DemandModifiedWriter()
    out = writer.write(
        tmp_path, tiny_demand_file, tiny_processed, tiny_groups, tiny_no_data
    )

    wb = load_workbook(out)
    nd = wb["No Data Material"]

    # Check headers
    assert nd["A1"].value == "UPN"
    assert nd["B1"].value == "Missing Group Index"
    assert nd["C1"].value == "Missing MPQ"
    assert nd["D1"].value == "Missing Project"
    assert nd["E1"].value == "Note"

    # Check data
    assert nd["A2"].value == "MAT-999"
    assert nd["B2"].value == "Yes"
    assert nd["C2"].value == "Yes"
    assert nd["D2"].value == "Yes"
    assert nd["E2"].value == "Test material"
