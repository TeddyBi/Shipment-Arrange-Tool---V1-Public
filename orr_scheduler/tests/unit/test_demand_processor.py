"""Test Demand Processor."""

from __future__ import annotations

import pytest
from pathlib import Path
from datetime import date

from orr_scheduler.domain.config_master import ConfigMaster, Material, StockAdjustment
from orr_scheduler.domain.demand import DemandFile, DemandBlock, WeekColumn
from orr_scheduler.services.demand_processor import DemandProcessor


def test_process_with_group_index() -> None:
    """Test processing blocks with valid group index."""
    # Create config with material
    mat = Material(upn="MAT-001", group_index=1, mpq=100, project=["FG_A"])
    config = ConfigMaster(materials={"MAT-001": mat}, stock_adjustments={})

    # Create demand
    wc = WeekColumn(col_index=13, week_date=date(2026, 4, 27), week_label="WK.18")
    block = DemandBlock(
        upn="MAT-001",
        row_demand=2,
        stock=1000,
        bl=200,
        weekly_demand={13: 100},
        weekly_cfm_po={13: 0},
    )
    demand = DemandFile(
        sheet_name="Sheet1",
        week_columns=[wc],
        blocks=[block],
        raw_rows=[],
    )

    processor = DemandProcessor(config)
    valid, no_data = processor.process(demand)

    assert len(valid) == 1
    assert len(no_data) == 0

    pb = valid[0]
    assert pb.upn == "MAT-001"
    assert pb.group_index == 1
    assert pb.stock == 1000
    assert pb.bl == 200

    # Check cum_delta: seed = 1000 - 200 = 800
    # col M (12): 800
    # col N (13): 800 - 100 = 700
    assert pb.weekly_cum_delta[12] == 800
    assert pb.weekly_cum_delta[13] == 700

    # Check cum_demand: seed = 200
    # col M (12): 200
    # col N (13): 200 + 100 = 300
    assert pb.weekly_cum_demand[12] == 200
    assert pb.weekly_cum_demand[13] == 300


def test_process_without_group_index() -> None:
    """Test processing blocks without group index."""
    # Create config without group index
    mat = Material(upn="MAT-002", group_index=None, mpq=None, project=[])
    config = ConfigMaster(materials={"MAT-002": mat}, stock_adjustments={})

    # Create demand
    wc = WeekColumn(col_index=13, week_date=date(2026, 4, 27), week_label="WK.18")
    block = DemandBlock(
        upn="MAT-002",
        row_demand=2,
        stock=500,
        bl=100,
        weekly_demand={13: 50},
        weekly_cfm_po={13: 0},
    )
    demand = DemandFile(
        sheet_name="Sheet1",
        week_columns=[wc],
        blocks=[block],
        raw_rows=[],
    )

    processor = DemandProcessor(config)
    valid, no_data = processor.process(demand)

    assert len(valid) == 0
    assert len(no_data) == 1

    nd = no_data[0]
    assert nd.upn == "MAT-002"
    assert nd.missing_group_index is True
    assert nd.missing_mpq is True
    assert nd.missing_project is True


def test_process_with_stock_adjustment() -> None:
    """Test processing with stock adjustment."""
    # Create config with stock adjustment
    mat = Material(upn="MAT-003", group_index=2, mpq=50, project=["FG_B"])
    adj = StockAdjustment(upn="MAT-003", qty=500, adjust_date=date(2026, 4, 27))
    config = ConfigMaster(
        materials={"MAT-003": mat},
        stock_adjustments={"MAT-003": adj},
    )

    # Create demand
    wc = WeekColumn(col_index=13, week_date=date(2026, 4, 27), week_label="WK.18")
    block = DemandBlock(
        upn="MAT-003",
        row_demand=2,
        stock=100,
        bl=50,
        weekly_demand={13: 200},
        weekly_cfm_po={13: 0},
    )
    demand = DemandFile(
        sheet_name="Sheet1",
        week_columns=[wc],
        blocks=[block],
        raw_rows=[],
    )

    processor = DemandProcessor(config)
    valid, no_data = processor.process(demand)

    assert len(valid) == 1
    pb = valid[0]

    # Check cum_delta with adjustment:
    # seed = 100 - 50 = 50
    # col M (12): 50
    # col N (13): 50 - 200 + 500 = 350
    assert pb.weekly_cum_delta[12] == 50
    assert pb.weekly_cum_delta[13] == 350


def test_process_missing_optional_fields() -> None:
    """Test processing with missing MPQ/Project but has group index."""
    # Create config with group but missing MPQ
    mat = Material(upn="MAT-004", group_index=3, mpq=None, project=[])
    config = ConfigMaster(materials={"MAT-004": mat}, stock_adjustments={})

    # Create demand
    wc = WeekColumn(col_index=13, week_date=date(2026, 4, 27), week_label="WK.18")
    block = DemandBlock(
        upn="MAT-004",
        row_demand=2,
        stock=100,
        bl=0,
        weekly_demand={13: 10},
        weekly_cfm_po={13: 0},
    )
    demand = DemandFile(
        sheet_name="Sheet1",
        week_columns=[wc],
        blocks=[block],
        raw_rows=[],
    )

    processor = DemandProcessor(config)
    valid, no_data = processor.process(demand)

    # Should be in valid (has group index)
    assert len(valid) == 1
    # But also in no_data (missing MPQ/Project)
    assert len(no_data) == 1

    nd = no_data[0]
    assert nd.upn == "MAT-004"
    assert nd.missing_group_index is False
    assert nd.missing_mpq is True
    assert nd.missing_project is True
