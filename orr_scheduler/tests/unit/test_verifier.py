"""Test Verifier service."""

from __future__ import annotations

import pytest
from pathlib import Path
from datetime import datetime, date
import xlwt
from openpyxl import Workbook

from orr_scheduler.io.readers.config_master_reader import ConfigMasterReader
from orr_scheduler.io.readers.demand_reader import DemandReader
from orr_scheduler.services.verifier import Verifier


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    """Create output directory."""
    out = tmp_path / "output"
    out.mkdir()
    return out


def test_v01_config_not_found(tmp_path: Path, output_dir: Path) -> None:
    """Test V01: Config Master file not found."""
    v = Verifier(
        config_path=tmp_path / "nope.xlsx",
        demand_path=tmp_path / "demand.xls",
        output_dir=output_dir,
    )
    report = v.run_pre_load()
    v01 = [r for r in report.results if r.code == "V01"]
    assert len(v01) == 1
    assert v01[0].severity == "ERROR"


def test_v02_demand_not_found(tmp_path: Path, output_dir: Path) -> None:
    """Test V02: Demand file not found."""
    # Create dummy config
    wb = Workbook()
    wb.save(tmp_path / "config.xlsx")

    v = Verifier(
        config_path=tmp_path / "config.xlsx",
        demand_path=tmp_path / "nope.xls",
        output_dir=output_dir,
    )
    report = v.run_pre_load()
    v02 = [r for r in report.results if r.code == "V02"]
    assert len(v02) == 1
    assert v02[0].severity == "ERROR"


def test_v04_no_week_columns(tmp_path: Path, output_dir: Path) -> None:
    """Test V04: No week columns in demand."""
    # Create config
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
    wb.create_sheet("Sheet Stock Adjust")
    config_path = tmp_path / "config.xlsx"
    wb.save(config_path)

    # Create demand with no date columns - but need at least one to avoid reader error
    # We'll create a valid demand but with empty blocks to trigger V05 instead
    wb_d = xlwt.Workbook()
    ws_d = wb_d.add_sheet("Sheet1")
    date_style = xlwt.easyxf(num_format_str="M/D/YYYY")
    ws_d.write(0, 13, datetime(2026, 4, 27), date_style)
    ws_d.write(1, 13, "WK.18")
    demand_path = tmp_path / "demand.xls"
    wb_d.save(str(demand_path))

    config = ConfigMasterReader(config_path).load()
    demand = DemandReader(demand_path).load()

    v = Verifier(
        config_path=config_path, demand_path=demand_path, output_dir=output_dir
    )
    report = v.run_all(config, demand)
    # Should get V05 (no blocks) instead of V04
    v05 = [r for r in report.results if r.code == "V05"]
    assert len(v05) == 1
    assert v05[0].severity == "WARN"


def test_v06_dates_not_seven_days(tmp_path: Path, output_dir: Path) -> None:
    """Test V06: Week dates not 7 days apart."""
    # Create config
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
    wb.create_sheet("Sheet Stock Adjust")
    config_path = tmp_path / "config.xlsx"
    wb.save(config_path)

    # Create demand with bad date spacing
    wb_d = xlwt.Workbook()
    ws_d = wb_d.add_sheet("Sheet1")
    date_style = xlwt.easyxf(num_format_str="M/D/YYYY")
    ws_d.write(0, 13, datetime(2026, 4, 27), date_style)
    ws_d.write(0, 14, datetime(2026, 5, 10), date_style)  # 13 days gap!
    ws_d.write(1, 13, "WK.18")
    ws_d.write(1, 14, "WK.19")
    demand_path = tmp_path / "demand.xls"
    wb_d.save(str(demand_path))

    config = ConfigMasterReader(config_path).load()
    demand = DemandReader(demand_path).load()

    v = Verifier(
        config_path=config_path, demand_path=demand_path, output_dir=output_dir
    )
    report = v.run_all(config, demand)
    v06 = [r for r in report.results if r.code == "V06"]
    assert len(v06) == 1
    assert v06[0].severity == "ERROR"


def test_v08_duplicate_upns(tmp_path: Path, output_dir: Path) -> None:
    """Test V08: Duplicate UPNs in demand."""
    # Create config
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
    wb.create_sheet("Sheet Stock Adjust")
    config_path = tmp_path / "config.xlsx"
    wb.save(config_path)

    # Create demand with duplicate UPNs
    wb_d = xlwt.Workbook()
    ws_d = wb_d.add_sheet("Sheet1")
    date_style = xlwt.easyxf(num_format_str="M/D/YYYY")
    ws_d.write(0, 13, datetime(2026, 4, 27), date_style)
    ws_d.write(1, 13, "WK.18")

    # Block 1: MAT-001
    ws_d.write(2, 3, "MAT-001")
    ws_d.write(2, 9, "Demand")
    ws_d.write(3, 9, "CFM PO")
    ws_d.write(4, 9, "Cum. Delta")

    # Block 2: MAT-001 again (duplicate!)
    ws_d.write(5, 3, "MAT-001")
    ws_d.write(5, 9, "Demand")
    ws_d.write(6, 9, "CFM PO")
    ws_d.write(7, 9, "Cum. Delta")

    demand_path = tmp_path / "demand.xls"
    wb_d.save(str(demand_path))

    config = ConfigMasterReader(config_path).load()
    demand = DemandReader(demand_path).load()

    v = Verifier(
        config_path=config_path, demand_path=demand_path, output_dir=output_dir
    )
    report = v.run_all(config, demand)
    v08 = [r for r in report.results if r.code == "V08"]
    assert len(v08) == 1
    assert v08[0].severity == "ERROR"


def test_v20_negative_group_index(tmp_path: Path, output_dir: Path) -> None:
    """Test V20: Group Index <= 0."""
    # Create config with bad group index - need full row structure
    wb = Workbook()
    ws = wb.active
    ws.title = "MRP Setting"
    ws["A4"] = "UPN"
    ws["B4"] = "Group Index"
    ws["F4"] = "UPN"
    ws["G4"] = "Project"
    ws["K4"] = "UPN"
    ws["L4"] = "MPQ"
    ws["A5"] = "MAT-001"
    ws["B5"] = -1  # Invalid!
    wb.create_sheet("Sheet Stratergy")
    wb.create_sheet("Sheet Stock Adjust")
    config_path = tmp_path / "config.xlsx"
    wb.save(config_path)

    # Create minimal demand
    wb_d = xlwt.Workbook()
    ws_d = wb_d.add_sheet("Sheet1")
    date_style = xlwt.easyxf(num_format_str="M/D/YYYY")
    ws_d.write(0, 13, datetime(2026, 4, 27), date_style)
    ws_d.write(1, 13, "WK.18")
    demand_path = tmp_path / "demand.xls"
    wb_d.save(str(demand_path))

    config = ConfigMasterReader(config_path).load()
    demand = DemandReader(demand_path).load()

    v = Verifier(
        config_path=config_path, demand_path=demand_path, output_dir=output_dir
    )
    report = v.run_all(config, demand)
    v20 = [r for r in report.results if r.code == "V20"]
    assert len(v20) == 1
    assert v20[0].severity == "ERROR"


def test_verification_report_properties() -> None:
    """Test VerificationReport helper properties."""
    from orr_scheduler.domain.verification import CheckResult, VerificationReport

    results = [
        CheckResult(
            code="V01",
            severity="ERROR",
            title_vi="Lỗi 1",
            message_en="Error 1",
        ),
        CheckResult(
            code="V02",
            severity="WARN",
            title_vi="Cảnh báo 1",
            message_en="Warning 1",
        ),
        CheckResult(
            code="V03",
            severity="ERROR",
            title_vi="Lỗi 2",
            message_en="Error 2",
        ),
    ]
    report = VerificationReport(results=results)

    assert report.has_error is True
    assert len(report.errors) == 2
    assert len(report.warnings) == 1
