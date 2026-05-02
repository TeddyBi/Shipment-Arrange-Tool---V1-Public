"""Material domain model."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Material(BaseModel):
    """Material (UPN) with metadata from Config Master."""

    upn: str  # normalized
    group_index: int | None = None
    project: list[str] = Field(default_factory=list)
    mpq: int | None = None

    @property
    def has_group(self) -> bool:
        """Check if material has valid group index."""
        return self.group_index is not None

    @property
    def missing_fields(self) -> list[str]:
        """Get list of missing required fields."""
        missing = []
        if self.group_index is None:
            missing.append("Group Index")
        if self.mpq is None:
            missing.append("MPQ")
        if not self.project:
            missing.append("Project")
        return missing
