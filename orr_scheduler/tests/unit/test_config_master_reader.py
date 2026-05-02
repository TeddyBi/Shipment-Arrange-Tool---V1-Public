"""Test Config Master reader."""

from __future__ import annotations

import pytest
from pathlib import Path
from openpyxl import Workbook
from datetime import datetime

from orr_scheduler.io.readers.config_master_reader import ConfigMasterReader
from orr_scheduler.utils.exceptions import FileReadError, ConfigSchemaError


@pytest.fixture
def tiny_config(tmp_path: Path) -> Path:
    """Build a minimal valid Config Master."""
    wb = Workbook()
    # MRP Setting
    ws = wb.active
    ws.title = "MRP Setting"
    ws["A4"] = "UPN"
    ws["B4"] = "Group Index"
    ws["F4"] = "UPN"
    ws["G4"] = "Project"
    ws["K4"] = "UPN"
    ws["L4"] = "MPQ"

    ws["A5"] = "MAT-001"
    ws["B5"] = 1
    ws["A6"] = "MAT-002"
    ws["B6"] = 1
    ws["A7"] = "MAT-003"
    ws["B7"] = 2

    ws["F5"] = "MAT-001"
    ws["G5"] = "FG_A/FG_B"
    ws["F6"] = "MAT-002"
    ws["G6"] = "FG_A"

    ws["K5"] = "MAT-001"
    ws["L5"] = 100
    ws["K6"] = "MAT-002"
    ws["L6"] = 50

    # Sheet Stratergy (placeholder)
    wb.create_sheet("Sheet Stratergy")

    # Sheet Stock Adjust
    ws_sa = wb.create_sheet("Sheet Stock Adjust")
    ws_sa["A1"] = "UPN"
    ws_sa["B1"] = "Adjust Qty"
    ws_sa["C1"] = "Adjust Time"
    ws_sa["A2"] = "MAT-001"
    ws_sa["B2"] = 500
    ws_sa["C2"] = datetime(2026, 5, 4)

    p = tmp_path / "config.xlsx"
    wb.save(p)
    return p


def test_load_full(tiny_config: Path) -> None:
    """Test loading full config with all data."""
    cm = ConfigMasterReader(tiny_config).load()
    assert len(cm.materials) == 3

    m1 = cm.get_material("MAT-001")
    assert m1 is not None
    assert m1.group_index == 1
    assert m1.mpq == 100
    assert m1.project == ["FG_A", "FG_B"]

    m3 = cm.get_material("MAT-003")
    assert m3 is not None
    assert m3.group_index == 2
    assert m3.mpq is None
    assert m3.project == []

    sa = cm.get_stock_adjust("MAT-001")
    assert sa is not None
    assert sa.qty == 500


def test_case_insensitive(tiny_config: Path) -> None:
    """Test that UPN keys are normalized (uppercase)."""
    cm = ConfigMasterReader(tiny_config).load()
    # input was "MAT-001", normalize_key uppercases everything
    assert cm.get_material("mat-001") is None  # store key is upper
    assert cm.get_material("MAT-001") is not None


def test_file_not_found(tmp_path: Path) -> None:
    """Test error when file doesn't exist."""
    with pytest.raises(FileReadError):
        ConfigMasterReader(tmp_path / "nope.xlsx").load()


def test_missing_sheet(tmp_path: Path) -> None:
    """Test error when required sheet is missing."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Wrong Sheet"
    p = tmp_path / "bad.xlsx"
    wb.save(p)

    with pytest.raises(ConfigSchemaError, match="Missing required sheet"):
        ConfigMasterReader(p).load()


def test_empty_materials(tmp_path: Path) -> None:
    """Test loading config with no materials."""
    wb = Workbook()
    ws = wb.active
    ws.title = "MRP Setting"
    ws["A4"] = "UPN"
    ws["B4"] = "Group Index"
    ws["F4"] = "UPN"
    ws["G4"] = "Project"
    ws["K4"] = "UPN"
    ws["L4"] = "MPQ"

    wb.create_sheet("Sheet Stratergy")
    ws_sa = wb.create_sheet("Sheet Stock Adjust")
    ws_sa["A1"] = "UPN"
    ws_sa["B1"] = "Adjust Qty"
    ws_sa["C1"] = "Adjust Time"

    p = tmp_path / "empty.xlsx"
    wb.save(p)

    cm = ConfigMasterReader(p).load()
    assert len(cm.materials) == 0
    assert len(cm.stock_adjustments) == 0


def test_project_split(tmp_path: Path) -> None:
    """Test that project values are split by '/'."""
    wb = Workbook()
    ws = wb.active
    ws.title = "MRP Setting"
    ws["A4"] = "UPN"
    ws["B4"] = "Group Index"
    ws["F4"] = "UPN"
    ws["G4"] = "Project"
    ws["K4"] = "UPN"
    ws["L4"] = "MPQ"

    ws["F5"] = "MAT-001"
    ws["G5"] = "FG_A/FG_B/FG_C"

    wb.create_sheet("Sheet Stratergy")
    wb.create_sheet("Sheet Stock Adjust")

    p = tmp_path / "projects.xlsx"
    wb.save(p)

    cm = ConfigMasterReader(p).load()
    m1 = cm.get_material("MAT-001")
    assert m1 is not None
    assert m1.project == ["FG_A", "FG_B", "FG_C"]
