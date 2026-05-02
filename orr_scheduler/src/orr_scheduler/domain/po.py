"""PO domain models stub (Phase 2)."""

from __future__ import annotations


class OpenPO:
    """Open purchase order."""

    def __init__(self, po_number: str, item: str, qty: int) -> None:
        """Initialize open PO.

        Args:
            po_number: PO number
            item: Item number
            qty: Quantity
        """
        # TODO: Implement in Phase 2
        ...


class ScheduledPO:
    """Scheduled purchase order with delivery date."""

    def __init__(self, open_po: OpenPO, delivery_date: str) -> None:
        """Initialize scheduled PO.

        Args:
            open_po: Open PO
            delivery_date: Scheduled delivery date
        """
        # TODO: Implement in Phase 2
        ...
