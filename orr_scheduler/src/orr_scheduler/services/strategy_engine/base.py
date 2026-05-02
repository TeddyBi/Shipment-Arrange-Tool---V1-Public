"""Strategy engine base stub (Phase 2)."""

from __future__ import annotations


class StrategyBase:
    """Base class for all strategies."""

    def apply(self, material_data: dict) -> dict:
        """Apply strategy.

        Args:
            material_data: Material data

        Returns:
            Modified data
        """
        # TODO: Implement in Phase 2
        ...
