"""Tests for CNBB parser with saved HTML fixtures (spec §8).

If CNBB changes HTML structure, these tests break -> you fix parser.
Java analogy: @SpringBootTest with MockMvc + fixture files.
"""

from datetime import date
from pathlib import Path

import pytest

from app.parsers.cnbb_parser import CnbbParser
from app.models.liturgy import CelebrationType

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "cnbb"


def _load_fixture(name: str) -> str:
    """Helper to load HTML fixture."""
    # TODO: return (FIXTURES_DIR / name).read_text(encoding="utf-8")
    raise NotImplementedError


def test_parse_normal_day():
    """Normal weekday: 1 reading + psalm + gospel."""
    # TODO:
    # html = _load_fixture("normal_day.html")  # save real HTML first
    # celebration, season, parts, note = CnbbParser().parse(html, date(2026, 8, 24))
    # assert celebration.type == CelebrationType.WEEKDAY
    # assert len(parts.readings) == 3
    raise NotImplementedError


def test_parse_sunday():
    """Sunday: includes second reading."""
    # TODO: html = _load_fixture("sunday.html")
    # assert len(parts.readings) == 4  # first, psalm, second, gospel
    raise NotImplementedError


def test_parse_solemnity():
    """Solemnity: high rank, white/red color."""
    # TODO: check CelebrationType.SOLEMNITY
    raise NotImplementedError


def test_parse_alternative_readings():
    """Case 'Jo 11,19-27 ou Lc 10,38-42' -> Reading.options with 2 entries."""
    # TODO: find reading where text is None but options is list
    raise NotImplementedError
