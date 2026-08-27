"""CNBB parser - HTML -> Pydantic models (spec §6, §10-12).

Stack: BeautifulSoup + lxml.
Java analogy: JSoup Mapper / Converter<String, Domain>.
"""

from datetime import date

from bs4 import BeautifulSoup

from app.models.liturgy import Celebration, LiturgicalParts, LiturgicalSeason, Reading


class CnbbParser:
    """Parses CNBB HTML into domain objects."""

    def parse(
        self, html: str, target_date: date
    ) -> tuple[Celebration, LiturgicalSeason, LiturgicalParts, str | None]:
        """Parse full day.

        Returns:
            (celebration, liturgical_season, parts, note)
            note = optional footnote like "Hoje, omite-se a Festa de Santa Rosa..."
            Returns None for note if not present.
        """
        # TODO:
        # soup = BeautifulSoup(html, "lxml")
        # celebration = self._parse_celebration(soup)
        # season = self._parse_season(soup)
        # parts = LiturgicalParts(readings=self._parse_readings(soup))
        # note = self._parse_note(soup)
        raise NotImplementedError

    def _parse_celebration(self, soup: BeautifulSoup) -> Celebration:
        """Extract name, type (WEEKDAY/SUNDAY/MEMORIAL/FEAST/SOLEMNITY), color."""
        # TODO: find selectors, map "verde" -> LiturgicalColor.GREEN etc.
        raise NotImplementedError

    def _parse_season(self, soup: BeautifulSoup) -> LiturgicalSeason:
        """Extract season name, week number, liturgical year (A/B/C)."""
        # TODO: parse "Tempo Comum - 21a Semana - Ano A"
        raise NotImplementedError

    def _parse_readings(self, soup: BeautifulSoup) -> list[Reading]:
        """Extract readings list. Handle alternative readings (options field)."""
        # TODO: iterate over reading blocks, handle "ou" case -> options
        raise NotImplementedError

    def _parse_single_reading(self, element) -> Reading:
        """Parse one reading block -> Reading."""
        # TODO: extract type, reference (Mt 22,34-40), title, response, text
        raise NotImplementedError

    def _parse_note(self, soup: BeautifulSoup) -> str | None:
        """Extract optional note about omitted celebrations."""
        raise NotImplementedError
