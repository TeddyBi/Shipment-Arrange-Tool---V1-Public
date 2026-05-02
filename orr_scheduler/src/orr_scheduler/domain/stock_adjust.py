"""Stock adjustment domain model."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel


class StockAdjustment(BaseModel):
    """Stock adjustment entry from Config Master."""

    upn: str  # normalized
    qty: int  # >= 0 enforced at validation
    adjust_date: date
