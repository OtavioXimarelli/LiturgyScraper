"""Vatican News source - Validation source (spec §3).

Responsibility: HTTP fetching only.
URL pattern: https://www.vaticannews.va/pt/palavra-do-dia/YYYY/MM/DD.html
Java analogy: second @Repository adapter, used for cross-validation.
"""

from datetime import date

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential


class VaticanSource:
    """Fetches raw HTML from Vatican News — Palavra do Dia."""

    BASE_URL = "https://www.vaticannews.va/pt/palavra-do-dia"

    def __init__(self, client: httpx.Client):
        self.client = client

    @retry(
        wait=wait_exponential(multiplier=1, min=10, max=30),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def fetch_html(self, target_date: date) -> str:
        """Fetch raw HTML for a single date.

        URL example: .../palavra-do-dia/2026/08/21.html
        Use f-string: f"{BASE_URL}/{target_date:%Y/%m/%d}.html"
        """
        # TODO: format URL, GET, raise_for_status(), return text
        raise NotImplementedError

    def fetch_many(self, dates: list[date]) -> dict[date, str]:
        """Fetch many dates for validation."""
        # TODO: same as CnbbSource.fetch_many but for Vatican
        raise NotImplementedError
