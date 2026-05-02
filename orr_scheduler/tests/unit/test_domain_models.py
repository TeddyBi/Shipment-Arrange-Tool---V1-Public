"""Test domain models."""

from __future__ import annotations

import pytest
from datetime import date

from orr_scheduler.domain.material import Material
from orr_scheduler.domain.stock_adjust import StockAdjustment
from orr_scheduler.domain.demand import WeekColumn, DemandBlock, DemandFile
from orr_scheduler.domain.config_master import ConfigMaster
from orr_scheduler.domain.processed import ProcessedBlock, GroupSummary, NoDataMaterial


class TestMaterial:
    """Test Material model."""

    def test_material_missing_fields_all(self):
        """Test material with all fields missing."""
        m = Material(upn="ABC")
        assert m.missing_fields == ["Group Index", "MPQ", "Project"]
        assert not m.has_group

    def test_material_complete(self):
        """Test material with all fields present."""
        m = Material(upn="ABC", group_index=1, mpq=10, project=["FG1"])
        assert m.missing_fields == []
        assert m.has_group

    def test_material_partial_missing(self):
        """Test material with some fields missing."""
        m = Material(upn="ABC", group_index=1)
        assert m.missing_fields == ["MPQ", "Project"]
        assert m.has_group

    def test_material_multiple_projects(self):
        """Test material with multiple projects."""
        m = Material(upn="ABC", group_index=1, mpq=10, project=["FG1", "FG2", "FG3"])
        assert m.missing_fields == []
        assert len(m.project) == 3


class TestStockAdjustment:
    """Test StockAdjustment model."""

    def test_stock_adjustment_creation(self):
        """Test creating stock adjustment."""
        adj = StockAdjustment(upn="ABC", qty=100, adjust_date=date(2026, 5, 1))
        assert adj.upn == "ABC"
        assert adj.qty == 100
        assert adj.adjust_date == date(2026, 5, 1)


class TestDemandModels:
    """Test Demand-related models."""

    def test_week_column(self):
        """Test WeekColumn model."""
        wc = WeekColumn(col_index=13, week_date=date(2026, 5, 1), week_label="WK.18")
        assert wc.col_index == 13
        assert wc.week_date == date(2026, 5, 1)
        assert wc.week_label == "WK.18"

    def test_demand_block(self):
        """Test DemandBlock model."""
        block = DemandBlock(
            upn="ABC",
            row_demand=5,
            stock=100,
            bl=50,
            weekly_demand={13: 10, 14: 20},
            weekly_cfm_po={13: 5, 14: 10},
        )
        assert block.upn == "ABC"
        assert block.stock == 100
        assert block.bl == 50
        assert block.weekly_demand[13] == 10
        assert block.weekly_cfm_po[14] == 10

    def test_demand_file(self):
        """Test DemandFile model."""
        wc = WeekColumn(col_index=13, week_date=date(2026, 5, 1), week_label="WK.18")
        block = DemandBlock(upn="ABC", row_demand=5, stock=100, bl=50)
        df = DemandFile(
            sheet_name="Sheet1",
            week_columns=[wc],
            blocks=[block],
            raw_rows=[["A", "B", "C"]],
        )
        assert df.sheet_name == "Sheet1"
        assert len(df.week_columns) == 1
        assert len(df.blocks) == 1
        assert len(df.raw_rows) == 1


class TestConfigMaster:
    """Test ConfigMaster model."""

    def test_config_master_get_material(self):
        """Test getting material from ConfigMaster."""
        m1 = Material(upn="ABC", group_index=1, mpq=10, project=["FG1"])
        m2 = Material(upn="DEF", group_index=2, mpq=20, project=["FG2"])
        cm = ConfigMaster(materials={"ABC": m1, "DEF": m2}, stock_adjustments={})

        assert cm.get_material("ABC") == m1
        assert cm.get_material("DEF") == m2
        assert cm.get_material("XYZ") is None

    def test_config_master_get_stock_adjust(self):
        """Test getting stock adjustment from ConfigMaster."""
        adj = StockAdjustment(upn="ABC", qty=100, adjust_date=date(2026, 5, 1))
        cm = ConfigMaster(materials={}, stock_adjustments={"ABC": adj})

        assert cm.get_stock_adjust("ABC") == adj
        assert cm.get_stock_adjust("XYZ") is None


class TestProcessedModels:
    """Test Processed-related models."""

    def test_processed_block(self):
        """Test ProcessedBlock model."""
        pb = ProcessedBlock(
            upn="ABC",
            group_index=1,
            stock=100,
            bl=50,
            weekly_demand={13: 10, 14: 20},
            weekly_cum_delta={13: 40, 14: 20},
            weekly_cum_demand={13: 60, 14: 80},
            row_demand=5,
        )
        assert pb.upn == "ABC"
        assert pb.group_index == 1
        assert pb.weekly_cum_delta[13] == 40

    def test_group_summary(self):
        """Test GroupSummary model."""
        pb1 = ProcessedBlock(
            upn="ABC",
            group_index=1,
            stock=100,
            bl=50,
            weekly_demand={13: 10},
            weekly_cum_delta={13: 40},
            weekly_cum_demand={13: 60},
            row_demand=5,
        )
        pb2 = ProcessedBlock(
            upn="DEF",
            group_index=1,
            stock=200,
            bl=100,
            weekly_demand={13: 20},
            weekly_cum_delta={13: 80},
            weekly_cum_demand={13: 120},
            row_demand=10,
        )
        gs = GroupSummary(
            group_index=1,
            materials=[pb1, pb2],
            weekly_group_cum_delta={13: 120},
        )
        assert gs.group_index == 1
        assert len(gs.materials) == 2
        assert gs.weekly_group_cum_delta[13] == 120

    def test_no_data_material(self):
        """Test NoDataMaterial model."""
        ndm = NoDataMaterial(
            upn="ABC",
            missing_group_index=True,
            missing_mpq=False,
            missing_project=True,
            note="Missing critical data",
        )
        assert ndm.upn == "ABC"
        assert ndm.missing_group_index is True
        assert ndm.missing_mpq is False
        assert ndm.missing_project is True
        assert ndm.note == "Missing critical data"
