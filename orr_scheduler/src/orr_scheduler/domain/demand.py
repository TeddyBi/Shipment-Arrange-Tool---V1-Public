"""Demand file domain models."""

from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel, Field


class WeekColumn(BaseModel):
    """Week column metadata from demand file."""

    col_index: int  # 0-based; 13 == col N
    week_date: date
    week_label: str  # e.g. "WK.18"


class DemandBlock(BaseModel):
    """3-row demand block for a single UPN."""

    upn: str  # normalized
    row_demand: int  # 0-based row of "Demand" line
    stock: int
    bl: int  # B/L = demand pre-window
    weekly_demand: dict[int, int] = Field(default_factory=dict)
    weekly_cfm_po: dict[int, int] = Field(default_factory=dict)
    # Cum.Delta NOT stored — recomputed in service layer


class DemandFile(BaseModel):
    """Parsed demand file with all blocks and metadata."""

    sheet_name: str
    week_columns: list[WeekColumn]
    blocks: list[DemandBlock]
    raw_rows: list[list[Any]]  # for write-back format preservation

    model_config = {"arbitrary_types_allowed": True}
