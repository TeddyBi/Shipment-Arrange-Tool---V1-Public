"""Test Group Aggregator."""

from __future__ import annotations

from orr_scheduler.domain.processed import ProcessedBlock
from orr_scheduler.services.group_aggregator import GroupAggregator


def test_aggregate_two_groups() -> None:
    """Test aggregating blocks into two groups."""
    pb1 = ProcessedBlock(
        upn="A",
        group_index=1,
        stock=0,
        bl=0,
        weekly_demand={13: 1},
        weekly_cum_delta={12: 10, 13: 5},
        weekly_cum_demand={12: 0, 13: 1},
        row_demand=0,
    )
    pb2 = ProcessedBlock(
        upn="B",
        group_index=1,
        stock=0,
        bl=0,
        weekly_demand={13: 2},
        weekly_cum_delta={12: 20, 13: 15},
        weekly_cum_demand={12: 0, 13: 2},
        row_demand=3,
    )
    pb3 = ProcessedBlock(
        upn="C",
        group_index=2,
        stock=0,
        bl=0,
        weekly_demand={13: 3},
        weekly_cum_delta={12: 5, 13: 0},
        weekly_cum_demand={12: 0, 13: 3},
        row_demand=6,
    )

    summaries = GroupAggregator().aggregate([pb1, pb2, pb3])
    assert [s.group_index for s in summaries] == [1, 2]
    assert summaries[0].weekly_group_cum_delta == {12: 30, 13: 20}
    assert summaries[1].weekly_group_cum_delta == {12: 5, 13: 0}


def test_aggregate_single_group() -> None:
    """Test aggregating blocks into single group."""
    pb1 = ProcessedBlock(
        upn="A",
        group_index=5,
        stock=100,
        bl=10,
        weekly_demand={13: 5},
        weekly_cum_delta={12: 90, 13: 85},
        weekly_cum_demand={12: 10, 13: 15},
        row_demand=0,
    )

    summaries = GroupAggregator().aggregate([pb1])
    assert len(summaries) == 1
    assert summaries[0].group_index == 5
    assert summaries[0].weekly_group_cum_delta == {12: 90, 13: 85}
    assert len(summaries[0].materials) == 1


def test_aggregate_empty() -> None:
    """Test aggregating empty list."""
    summaries = GroupAggregator().aggregate([])
    assert len(summaries) == 0
