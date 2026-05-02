"""Processed demand domain models."""

from __future__ import annotations

from pydantic import BaseModel


class ProcessedBlock(BaseModel):
    """Processed demand block with calculated values."""

    upn: str
    group_index: int  # required (None UPNs excluded)
    stock: int
    bl: int
    weekly_demand: dict[int, int]
    weekly_cum_delta: dict[int, int]  # col_index -> value
    weekly_cum_demand: dict[int, int]  # col_index -> value
    row_demand: int  # for write-back


class GroupSummary(BaseModel):
    """Group-level aggregation."""

    group_index: int
    materials: list[ProcessedBlock]
    weekly_group_cum_delta: dict[int, int]


class NoDataMaterial(BaseModel):
    """Material missing required data."""

    upn: str
    missing_group_index: bool
    missing_mpq: bool
    missing_project: bool
    note: str = ""
