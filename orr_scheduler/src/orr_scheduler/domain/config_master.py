"""Config Master aggregate model."""

from __future__ import annotations

from pydantic import BaseModel

from orr_scheduler.domain.material import Material
from orr_scheduler.domain.stock_adjust import StockAdjustment


class ConfigMaster(BaseModel):
    """Aggregate of all Config Master data."""

    materials: dict[str, Material]  # upn -> Material
    stock_adjustments: dict[str, StockAdjustment]  # upn -> adjustment
    # strategies: ... (Phase 2)

    def get_material(self, upn: str) -> Material | None:
        """Get material by UPN.

        Args:
            upn: Material UPN (should be normalized)

        Returns:
            Material or None if not found
        """
        return self.materials.get(upn)

    def get_stock_adjust(self, upn: str) -> StockAdjustment | None:
        """Get stock adjustment by UPN.

        Args:
            upn: Material UPN (should be normalized)

        Returns:
            StockAdjustment or None if not found
        """
        return self.stock_adjustments.get(upn)
