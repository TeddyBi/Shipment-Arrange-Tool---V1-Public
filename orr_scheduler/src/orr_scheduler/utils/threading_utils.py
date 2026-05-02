"""Threading utilities for UI/service communication."""

from __future__ import annotations

import queue
import threading
from collections.abc import Callable
from typing import Any


class WorkerThread(threading.Thread):
    """Background worker thread.

    Pushes results/progress through a Queue.
    UI polls the queue via root.after(100, ...).
    """

    def __init__(
        self,
        target: Callable[..., Any],
        *,
        args: tuple[Any, ...] = (),
        kwargs: dict[str, Any] | None = None,
    ) -> None:
        """Initialize worker thread.

        Args:
            target: Function to run in background
            args: Positional arguments for target
            kwargs: Keyword arguments for target
        """
        super().__init__(daemon=True)
        self._target = target
        self._args = args
        self._kwargs = kwargs or {}
        self.result_queue: queue.Queue[tuple[str, Any]] = queue.Queue()

    def run(self) -> None:
        """Execute target function and push result to queue."""
        try:
            result = self._target(*self._args, **self._kwargs)
            self.result_queue.put(("ok", result))
        except Exception as exc:
            self.result_queue.put(("error", exc))
