"""Integration test for full pipeline."""

from __future__ import annotations

from pathlib import Path

import pytest
from openpyxl import load_workbook

from orr_scheduler.io.readers.config_master_reader import ConfigMasterReader
from orr_scheduler.io.readers.demand_reader import DemandReader
from orr_scheduler.io.writers.demand_modified_writer import DemandModifiedWriter
from orr_scheduler.services.demand_processor import DemandProcessor
from orr_scheduler.services.group_aggregator import GroupAggregator
from orr_scheduler.services.verifier import Verifier


@pytest.mark.integration
def test_full_pipeline_with_demo_files(tmp_path: Path) -> None:
    """Test full pipeline with demo files if available."""
    # Try to find demo files
    project_root = Path(__file__).parent.parent.parent
    samples_dir = project_root / "samples"

    config_path = samples_dir / "Config Master Demo.xlsx"
    demand_path = samples_dir / "Demand Demo.xls"

    if not config_path.exists() or not demand_path.exists():
        pytest.skip("Demo files not available in samples/")

    # Load data
    cm = ConfigMasterReader(config_path).load()
    df = DemandReader(demand_path).load()

    # Verify
    verifier = Verifier(
        config_path=config_path, demand_path=demand_path, output_dir=tmp_path
    )
    pre_report = verifier.run_pre_load()
    assert not pre_report.has_error, "Pre-load checks failed"

    full_report = verifier.run_all(cm, df)
    # Demo files may have warnings but should not have critical errors

    # Process
    proc = DemandProcessor(cm)
    valid, no_data = proc.process(df)

    assert len(valid) > 0, "Should have valid blocks"

    # Aggregate
    groups = GroupAggregator().aggregate(valid)
    assert len(groups) > 0, "Should have groups"

    # Write
    out = DemandModifiedWriter().write(tmp_path, df, valid, groups, no_data)
    assert out.exists()

    # Verify output structure
    wb = load_workbook(out)
    assert "Demand Detail" in wb.sheetnames
    assert "Group Demand" in wb.sheetnames
    assert "No Data Material" in wb.sheetnames


@pytest.mark.integration
def test_pipeline_with_minimal_data(tmp_path: Path) -> None:
    """Test pipeline with minimal synthetic data."""
    from datetime import date
    from openpyxl import Workbook
    import xlwt

    # Create minimal config
    wb_config = Workbook()
    ws = wb_config.active
    ws.title = "MRP Setting"
    ws["A4"] = "UPN"
    ws["B4"] = "Group Index"
    ws["F4"] = "UPN"
    ws["G4"] = "Project"
    ws["K4"] = "UPN"
    ws["L4"] = "MPQ"
    ws["A5"] = "TEST-001"
    ws["B5"] = 1
    ws["F5"] = "TEST-001"
    ws["G5"] = "PROJECT_A"
    ws["K5"] = "TEST-001"
    ws["L5"] = 100
    wb_config.create_sheet("Sheet Stratergy")
    wb_config.create_sheet("Sheet Stock Adjust")
    config_path = tmp_path / "config.xlsx"
    wb_config.save(config_path)

    # Create minimal demand
    wb_demand = xlwt.Workbook()
    ws_demand = wb_demand.add_sheet("Sheet1")
    date_style = xlwt.easyxf(num_format_str="M/D/YYYY")
    ws_demand.write(0, 13, date(2026, 4, 27), date_style)
    ws_demand.write(0, 14, date(2026, 5, 4), date_style)
    ws_demand.write(1, 13, "WK.18")
    ws_demand.write(1, 14, "WK.19")

    # Block for TEST-001
    ws_demand.write(2, 3, "TEST-001")
    ws_demand.write(2, 9, "Demand")
    ws_demand.write(2, 11, 1000)  # Stock
    ws_demand.write(2, 12, 100)  # B/L
    ws_demand.write(2, 13, 50)  # Week 1 demand
    ws_demand.write(2, 14, 75)  # Week 2 demand

    ws_demand.write(3, 9, "CFM PO")
    ws_demand.write(3, 13, 0)
    ws_demand.write(3, 14, 0)

    ws_demand.write(4, 9, "Cum. Delta")
    ws_demand.write(4, 13, 0)
    ws_demand.write(4, 14, 0)

    demand_path = tmp_path / "demand.xls"
    wb_demand.save(str(demand_path))

    # Run pipeline
    cm = ConfigMasterReader(config_path).load()
    df = DemandReader(demand_path).load()

    verifier = Verifier(
        config_path=config_path, demand_path=demand_path, output_dir=tmp_path
    )
    report = verifier.run_all(cm, df)
    assert not report.has_error

    proc = DemandProcessor(cm)
    valid, no_data = proc.process(df)
    assert len(valid) == 1

    groups = GroupAggregator().aggregate(valid)
    assert len(groups) == 1

    out = DemandModifiedWriter().write(tmp_path, df, valid, groups, no_data)
    assert out.exists()

    # Verify output
    wb_out = load_workbook(out)
    gd = wb_out["Group Demand"]
    assert gd["A3"].value == 1  # group_index
    assert gd["B3"].value == "TEST-001"
