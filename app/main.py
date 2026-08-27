"""Entrypoint - stateless, run once then exit (spec §5).

Executed via: uv run python -m app.main  (dev) or docker compose run --rm scraper (prod).
Cron triggers it weekly: 0 3 * * 0  (Sunday 03:00)

Java analogy: Spring Boot CommandLineRunner / main() - no web server, just a job.
"""

import os
from datetime import date, timedelta, timezone, datetime

import httpx

from app.parsers.cnbb_parser import CnbbParser
from app.parsers.vatican_parser import VaticanParser
from app.services.scraper_service import ScraperService
from app.sources.cnbb import CnbbSource
from app.sources.vatican import VaticanSource


def main() -> None:
    """Main job: read env, scrape 14 days, POST to Spring."""
    # Config from .env / env vars (see .env.example)
    import_url = os.getenv("LITURGY_IMPORT_URL", "http://localhost:8080/internal/v1/liturgy/import")
    import_token = os.getenv("LITURGY_IMPORT_TOKEN", "change-me")
    days_ahead = int(os.getenv("SCRAPER_DAYS_AHEAD", "14"))
    timeout = int(os.getenv("HTTP_TIMEOUT_SECONDS", "30"))

    # TODO:
    # 1. Create httpx.Client(timeout=timeout)
    # 2. Instantiate sources + parsers
    # 3. Create ScraperService
    # 4. Calculate period: today -> today + days_ahead
    # 5. batch = service.scrape_period(start, end)
    # 6. result = service.send_to_spring(batch, import_url, import_token)
    # 7. print(result), handle errors, exit code 0/1

    raise NotImplementedError


if __name__ == "__main__":
    main()
