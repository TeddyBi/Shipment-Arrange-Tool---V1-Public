"""Group aggregator service."""

from __future__ import annotations

from collections import defaultdict

from orr_scheduler.domain.processed import GroupSummary, ProcessedBlock


class GroupAggregator:
    """Aggregate processed blocks by group index."""

    def aggregate(self, blocks: list[ProcessedBlock]) -> list[GroupSummary]:
        """Group blocks by group_index ascending.

        Within a group, materials retain their input order (file appearance order).

        Args:
            blocks: List of processed blocks

        Returns:
            List of GroupSummary sorted by group_index
        """
        grouped: dict[int, list[ProcessedBlock]] = defaultdict(list)
        for b in blocks:
            grouped[b.group_index].append(b)

        summaries: list[GroupSummary] = []
        for gi in sorted(grouped.keys()):
            mats = grouped[gi]
            group_cd: dict[int, int] = defaultdict(int)
            for m in mats:
                for col, val in m.weekly_cum_delta.items():
                    group_cd[col] += val
            summaries.append(
                GroupSummary(
                    group_index=gi,
                    materials=mats,
                    weekly_group_cum_delta=dict(group_cd),
                )
            )
        return summaries
