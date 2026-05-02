"""Schedule writer stub (Phase 2)."""

from __future__ import annotations

from pathlib import Path


class ScheduleWriter:
    """Writer for schedule output file."""

    def __init__(self, output_path: Path) -> None:
        """Initialize writer.

        Args:
            output_path: Path for output file
        """
        self.output_path = output_path

    def write(self, schedule_data: list) -> None:
        """Write schedule output.

        Args:
            schedule_data: Scheduled PO data
        """
        # TODO: Implement in Phase 2
        ...
