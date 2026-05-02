"""Strategy domain model stub (Phase 2)."""

from __future__ import annotations


class Strategy:
    """Base class for scheduling strategies."""

    def apply(self, material_data: dict) -> dict:
        """Apply strategy to material data.

        Args:
            material_data: Material scheduling data

        Returns:
            Modified scheduling data
        """
        # TODO: Implement in Phase 2
        ...
