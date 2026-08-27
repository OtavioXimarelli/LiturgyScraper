"""Vatican parser - HTML -> Readings only (spec §6, §19).

Used only for validation (compare references with CNBB).
Java analogy: second Mapper, lighter - only extracts what's needed for comparison.
"""

from bs4 import BeautifulSoup

from app.models.liturgy import Reading


class VaticanParser:
    """Parses Vatican News HTML into list of readings."""

    def parse_readings(self, html: str) -> list[Reading]:
        """Extract readings for cross-validation.

        Vatican HTML structure differs from CNBB, but we only need
        reference + type to compare.
        """
        # TODO: soup = BeautifulSoup(html, "lxml"), find reading elements
        raise NotImplementedError

    def _parse_single_reading(self, element) -> Reading:
        """Parse one Vatican reading block."""
        # TODO: similar to CnbbParser._parse_single_reading but different selectors
        raise NotImplementedError
