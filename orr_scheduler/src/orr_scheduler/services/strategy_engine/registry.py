"""Strategy registry stub (Phase 2)."""

from __future__ import annotations


class StrategyRegistry:
    """Registry for all strategies."""

    def register(self, name: str, strategy_class: type) -> None:
        """Register a strategy.

        Args:
            name: Strategy name
            strategy_class: Strategy class
        """
        # TODO: Implement in Phase 2
        ...

    def get(self, name: str):
        """Get strategy by name.

        Args:
            name: Strategy name

        Returns:
            Strategy instance
        """
        # TODO: Implement in Phase 2
        ...
