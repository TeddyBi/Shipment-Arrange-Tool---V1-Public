"""Data normalization utilities."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

import pandas as pd
from dateutil.parser import parse as date_parse
from xlrd.xldate import xldate_as_datetime

NBSP = "\xa0"


def normalize_key(value: Any) -> str:
    """Normalize a string key for case-insensitive, whitespace-tolerant comparison.

    Used for: UPN, Project name, Material Group, sheet names, Remark labels.
    Returns empty string for None/NaN.

    Args:
        value: Value to normalize

    Returns:
        Normalized uppercase string with whitespace stripped
    """
    if value is None:
        return ""
    if isinstance(value, float) and pd.isna(value):
        return ""
    return str(value).replace(NBSP, " ").strip().upper()


def parse_date(value: Any) -> date | None:  # noqa: PLR0911
    """Parse cell value to date. Returns None for empty/invalid.

    Handles: datetime, date, Excel float (xlrd), string formats.

    Args:
        value: Value to parse

    Returns:
        Parsed date or None if invalid
    """
    if value is None or value == "":
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, (int, float)):
        # xlrd Excel epoch float
        try:
            return xldate_as_datetime(value, 0).date()
        except Exception:
            return None
    if isinstance(value, str):
        try:
            return date_parse(value).date()
        except Exception:
            return None
    return None


def parse_int(value: Any, default: int = 0) -> int:
    """Parse cell to int. Empty/NaN/invalid → default. Float → truncate.

    Args:
        value: Value to parse
        default: Default value if parsing fails

    Returns:
        Parsed integer or default
    """
    if value is None or value == "":
        return default
    if isinstance(value, float) and pd.isna(value):
        return default
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default
