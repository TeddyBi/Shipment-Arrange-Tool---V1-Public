"""Test normalize functions."""

from __future__ import annotations

import pytest
from datetime import date, datetime

from orr_scheduler.io.normalize import normalize_key, parse_date, parse_int


class TestNormalizeKey:
    """Test normalize_key function."""

    @pytest.mark.parametrize(
        "inp,expected",
        [
            ("abc", "ABC"),
            ("  abc  ", "ABC"),
            ("a\xa0b", "A B"),
            ("ABC", "ABC"),
            (None, ""),
            ("", ""),
            (123, "123"),
            ("820-03738-m2", "820-03738-M2"),
            ("  WK.18", "WK.18"),
        ],
    )
    def test_normalize(self, inp, expected):
        """Test various normalize_key inputs."""
        assert normalize_key(inp) == expected


class TestParseDate:
    """Test parse_date function."""

    def test_datetime(self):
        """Test parsing datetime object."""
        assert parse_date(datetime(2026, 4, 27, 10, 30)) == date(2026, 4, 27)

    def test_date(self):
        """Test parsing date object."""
        assert parse_date(date(2026, 4, 27)) == date(2026, 4, 27)

    def test_xlrd_float(self):
        """Test parsing Excel epoch float (xlrd format)."""
        # 2026-04-27 in Excel epoch
        assert parse_date(46139.0) == date(2026, 4, 27)

    def test_string(self):
        """Test parsing date strings."""
        assert parse_date("2026-04-27") == date(2026, 4, 27)
        assert parse_date("4/27/2026") == date(2026, 4, 27)

    def test_invalid(self):
        """Test parsing invalid inputs."""
        assert parse_date("not a date") is None
        assert parse_date(None) is None
        assert parse_date("") is None


class TestParseInt:
    """Test parse_int function."""

    @pytest.mark.parametrize(
        "inp,expected",
        [
            (5, 5),
            (5.7, 5),
            ("5", 5),
            ("5.7", 5),
            (None, 0),
            ("", 0),
            ("abc", 0),
        ],
    )
    def test_parse(self, inp, expected):
        """Test various parse_int inputs."""
        assert parse_int(inp) == expected

    def test_default(self):
        """Test parse_int with custom default."""
        assert parse_int(None, default=-1) == -1
