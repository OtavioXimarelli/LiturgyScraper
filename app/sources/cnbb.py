"""CNBB source - Primary source (spec §3).

Responsibility: HTTP fetching only. No parsing.
Java analogy: @Repository / HttpClient adapter with @Retryable.
"""

from datetime import date

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential


class CnbbSource:
    """Fetches raw HTML from CNBB / Igreja em Oração.

    BASE_URL = https://liturgiadiaria.edicoescnbb.com.br/
    """

    BASE_URL = "https://liturgiadiaria.edicoescnbb.com.br/"

    def __init__(self, client: httpx.Client):
        # injected client = like Spring RestClient / CloseableHttpClient
        self.client = client

    @retry(
        wait=wait_exponential(multiplier=1, min=10, max=30),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def fetch_html(self, target_date: date) -> str:
        """Fetch raw HTML for a single date.

        Args:
            target_date: LocalDate to fetch (e.g. date(2026, 8, 24))

        Returns:
            Raw HTML string (for source_hash + parser input)
        """
        # TODO: build URL for target_date, do self.client.get(url, timeout=...), raise_for_status()
        raise NotImplementedError

    def fetch_many(self, dates: list[date]) -> dict[date, str]:
        """Fetch many dates sequentially (14-day window).

        Returns:
            dict mapping date -> raw HTML. Failures should be logged, not crash whole batch.
        """
        # TODO: loop over dates, call fetch_html, collect results
        raise NotImplementedError
