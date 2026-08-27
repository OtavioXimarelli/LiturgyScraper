"""Tests for Vatican parser with saved HTML fixtures (spec §8)."""

from pathlib import Path

from app.parsers.vatican_parser import VaticanParser

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "vatican"


def _load_fixture(name: str) -> str:
    raise NotImplementedError


def test_parse_normal_day():
    """Extract readings from Vatican normal day."""
    # TODO:
    # html = _load_fixture("normal_day.html")
    # readings = VaticanParser().parse_readings(html)
    # assert any(r.type.value == "GOSPEL" for r in readings)
    raise NotImplementedError


def test_parse_sunday():
    """Sunday should have second reading."""
    # TODO: assert len(readings) == 4
    raise NotImplementedError


def test_reference_extraction():
    """References like 'Mt 22,34-40' must be extracted cleanly."""
    # TODO: check reading.reference matches regex
    raise NotImplementedError
