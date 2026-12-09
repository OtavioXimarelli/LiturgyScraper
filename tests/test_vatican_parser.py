"""Tests for Vatican parser with saved HTML fixtures (spec §8)."""

from pathlib import Path

from app.models.liturgy import ReadingType
from app.parsers.vatican_parser import VaticanParser

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "vatican"


def _load_fixture(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def test_parse_normal_day():
    """Extract readings from Vatican normal day."""
    readings = VaticanParser().parse_readings(_load_fixture("normal_day.html"))

    assert [reading.type for reading in readings] == [
        ReadingType.FIRST_READING,
        ReadingType.GOSPEL,
    ]
    assert readings[0].reference == "2Ts 2,1-3a.14-17"


def test_parse_sunday():
    """Sunday should have second reading."""
    readings = VaticanParser().parse_readings(_load_fixture("sunday.html"))

    assert len(readings) == 3
    assert readings[1].type == ReadingType.SECOND_READING
    assert readings[1].reference == "Rm 11,33-36"


def test_reference_extraction():
    """References like 'Mt 22,34-40' must be extracted cleanly."""
    readings = VaticanParser().parse_readings(_load_fixture("sunday.html"))

    assert readings[-1].reference == "Mt 16,13-20"


def test_parse_merged_reference():
    """Some pages glue the reference to the title without a space.

    Seen in production on 2026-12-13: "…aos Tessalonicenses5,16-24".
    """
    readings = VaticanParser().parse_readings(_load_fixture("merged_reference.html"))

    assert [reading.type for reading in readings] == [
        ReadingType.FIRST_READING,
        ReadingType.SECOND_READING,
        ReadingType.GOSPEL,
    ]
    second = readings[1]
    assert second.reference == "1Ts 5,16-24"
    assert second.title == "Leitura da Primeira Carta de São Paulo aos Tessalonicenses"
    assert second.text == "Irmãos: 16 Estai sempre alegres!"


def test_parse_reference_less_gospel():
    """A gospel section without any reference must parse as text-only.

    Seen in production on 2026-12-12: the page has only title and text.
    Cross-validation then reports the missing reference instead of
    discarding the whole Vatican source (and its content hash).
    """
    readings = VaticanParser().parse_readings(_load_fixture("reference_less_gospel.html"))

    assert readings[0].reference == "Ecl 48,1-4.9-11"
    gospel = readings[-1]
    assert gospel.type == ReadingType.GOSPEL
    assert gospel.reference is None
    assert gospel.title == "Proclamação do Evangelho segundo São Mateus"
    assert gospel.text.startswith("Ao descerem do monte,")
