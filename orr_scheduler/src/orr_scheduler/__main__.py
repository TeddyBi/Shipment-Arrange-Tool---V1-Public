"""Application entry point."""

from __future__ import annotations

from orr_scheduler.utils.logging_setup import setup_logging


def main() -> None:
    """Main entry point for ORR Scheduler."""
    setup_logging()

    # TODO: Implement in Phase 2
    # from orr_scheduler.ui.main_window import MainWindow
    # window = MainWindow()
    # window.run()

    print("ORR Scheduler v0.1.0")
    print("Phase 1 setup complete. Phase 2 implementation pending.")


if __name__ == "__main__":
    main()
