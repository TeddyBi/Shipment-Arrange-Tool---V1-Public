"""Custom exception hierarchy for ORR Scheduler."""

from __future__ import annotations


class OrrSchedulerError(Exception):
    """Base exception for all ORR Scheduler errors."""


class FileReadError(OrrSchedulerError):
    """Raised when a file cannot be read."""


class FileWriteError(OrrSchedulerError):
    """Raised when a file cannot be written."""


class VerificationError(OrrSchedulerError):
    """Raised when verifier finds blocking ERRORs."""


class ConfigSchemaError(OrrSchedulerError):
    """Raised when Config Master schema is invalid."""


class DemandSchemaError(OrrSchedulerError):
    """Raised when Demand file schema is invalid."""
