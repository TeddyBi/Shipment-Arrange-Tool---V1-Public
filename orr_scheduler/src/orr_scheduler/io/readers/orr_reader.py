"""ORR file reader stub (Phase 2)."""

from __future__ import annotations

from pathlib import Path


class OrrReader:
    """Reader for ORR (Open PO) file."""

    def __init__(self, path: Path) -> None:
        """Initialize reader.

        Args:
            path: Path to ORR file
        """
        self.path = path

    def load(self) -> list[dict[str, str]]:
        """Load ORR file.

        Returns:
            List of open PO records
        """
        # TODO: Implement in Phase 2
        ...
