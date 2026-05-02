"""Verification domain models."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["ERROR", "WARN", "INFO"]


class CheckResult(BaseModel):
    """Result of a single verification check."""

    code: str  # e.g. "V01"
    severity: Severity
    title_vi: str  # Vietnamese title shown in UI
    message_en: str  # English log message
    details: list[str] = Field(default_factory=list)  # specific items (UPNs, etc.)

    @property
    def is_blocking(self) -> bool:
        """Check if this result blocks execution."""
        return self.severity == "ERROR"


class VerificationReport(BaseModel):
    """Collection of verification results."""

    results: list[CheckResult]

    @property
    def has_error(self) -> bool:
        """Check if report contains any blocking errors."""
        return any(r.is_blocking for r in self.results)

    @property
    def errors(self) -> list[CheckResult]:
        """Get all ERROR results."""
        return [r for r in self.results if r.severity == "ERROR"]

    @property
    def warnings(self) -> list[CheckResult]:
        """Get all WARN results."""
        return [r for r in self.results if r.severity == "WARN"]
