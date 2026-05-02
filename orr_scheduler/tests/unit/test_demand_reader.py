"""Test Demand reader."""

from __future__ import annotations

import pytest
from pathlib import Path
import xlwt
from datetime import datetime, date

from orr_scheduler.io.readers.demand_reader import DemandReader
from orr_scheduler.utils.exceptions import FileReadError


@pytest.fixture
def tiny_demand(tmp_path: Path) -> Path:
    """Build minimal valid .xls with 2 UPN blocks, 3 weeks."""
    wb = xlwt.Workbook()
    ws = wb.add_sheet("DemandSheet")

    # Row 1 (0-based row 0): dates from col N (idx 13)
    date_style = xlwt.easyxf(num_format_str="M/D/YYYY")
    ws.write(0, 13, datetime(2026, 4, 27), date_style)
    ws.write(0, 14, datetime(2026, 5, 4), date_style)
    ws.write(0, 15, datetime(2026, 5, 11), date_style)

    # Row 2: headers
    ws.write(1, 2, "Material Group")
    ws.write(1, 3, "USI P/N")
    ws.write(1, 9, "Remark")
    ws.write(1, 11, "STOCK")
    ws.write(1, 12, "B/L")
    ws.write(1, 13, "WK.18")
    ws.write(1, 14, "WK.19")
    ws.write(1, 15, "WK.20")

    # Block 1: UPN=MAT-001 (rows 3,4,5)
    ws.write(2, 3, "MAT-001")
    ws.write(2, 9, "Demand")
    ws.write(2, 11, 27500)
    ws.write(2, 12, 6946)
    ws.write(2, 13, 1240)
    ws.write(2, 14, 5383)
    ws.write(2, 15, 4583)
    ws.write(3, 9, "CFM PO")
    ws.write(3, 13, 0)
    ws.write(3, 14, 0)
    ws.write(3, 15, 0)
    ws.write(4, 9, "Cum. Delta")  # values present in source but to be recomputed

    # Block 2: UPN=MAT-002 (rows 6,7,8)
    ws.write(5, 3, "MAT-002")
    ws.write(5, 9, "Demand")
    ws.write(5, 11, 1)
    ws.write(5, 12, 0)
    ws.write(5, 13, 400)
    ws.write(5, 14, 898)
    ws.write(5, 15, 0)
    ws.write(6, 9, "CFM PO")
    ws.write(7, 9, "Cum. Delta")

    p = tmp_path / "demand.xls"
    wb.save(str(p))
    return p


def test_load_basic(tiny_demand: Path) -> None:
    """Test loading basic demand file."""
    df = DemandReader(tiny_demand).load()
    assert len(df.week_columns) == 3
    assert df.week_columns[0].week_date == date(2026, 4, 27)
    assert df.week_columns[0].week_label == "WK.18"

    assert len(df.blocks) == 2
    b1 = df.blocks[0]
    assert b1.upn == "MAT-001"
    assert b1.stock == 27500
    assert b1.bl == 6946
    assert b1.weekly_demand[13] == 1240
    assert b1.weekly_demand[14] == 5383


def test_real_demo_file() -> None:
    """Smoke test against real demo file."""
    p = Path("samples/Demand Demo.xls")
    if not p.exists():
        pytest.skip("demo file not in samples/")
    df = DemandReader(p).load()
    assert len(df.blocks) > 0
    # Verify block 1 (59-738787-01)
    b1 = next((b for b in df.blocks if b.upn == "59-738787-01"), None)
    if b1:
        assert b1.stock == 27500
        assert b1.bl == 6946


def test_file_not_found(tmp_path: Path) -> None:
    """Test error when file doesn't exist."""
    with pytest.raises(FileReadError):
        DemandReader(tmp_path / "nope.xls").load()
