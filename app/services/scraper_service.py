"""Scraper orchestration service (spec §4-5, §20).

Responsibility: orchestrates fetch -> parse -> validate -> hash -> batch -> POST.
Java analogy: @Service with @Transactional importBatch().

Flow per date:
  CNBB fetch -> CNBB parse -> Vatican fetch -> Vatican parse -> cross_validate -> hashes -> LiturgicalDay

Flow for period (14 days):
  loop days -> collect LiturgicalDay list -> build LiturgyImportRequest -> POST to Spring
"""

from datetime import date, datetime, timedelta, timezone

import httpx

from app.models.liturgy import (
    LiturgicalDay,
    LiturgyImportRequest,
    Period,
    SourceInfo,
    SourceName,
    SourceRole,
)


class ScraperService:
    """Orchestrates the whole scraping pipeline."""

    def __init__(self, cnbb_source, vatican_source, cnbb_parser, vatican_parser):
        # Constructor injection like Spring - pass adapters/parsers in
        self.cnbb_source = cnbb_source
        self.vatican_source = vatican_source
        self.cnbb_parser = cnbb_parser
        self.vatican_parser = vatican_parser

    def scrape_period(self, start: date, end: date) -> LiturgyImportRequest:
        """Scrape inclusive period [start, end] -> batch envelope.

        Steps:
          1. generate date range
          2. for each date: self._build_day(date)
          3. filter out None (failed days)
          4. build LiturgyImportRequest with schema_version, scraper_version, scraped_at, period
        """
        # TODO: loop, collect days, build Period + LiturgyImportRequest
        raise NotImplementedError

    def _build_day(self, target_date: date) -> LiturgicalDay | None:
        """Scrape single day. Returns None if both sources fail (logged)."""
        # TODO:
        # cnbb_html = self.cnbb_source.fetch_html(target_date)  # may raise
        # celebration, season, parts, note = self.cnbb_parser.parse(cnbb_html, target_date)
        # vatican_html = try fetch, parse for validation (optional, don't fail whole day if missing)
        # validation = cross_validate(...)
        # source_hash/content_hash -> SourceInfo
        # return LiturgicalDay(...)
        raise NotImplementedError

    def _build_source_info(
        self,
        name: SourceName,
        role: SourceRole,
        url: str | None,
        raw_html: str,
        content_hash: str | None,
    ) -> SourceInfo:
        """Helper to create SourceInfo with collected_at=now and hashes."""
        # TODO: calculate_source_hash(raw_html), build SourceInfo
        raise NotImplementedError

    def send_to_spring(self, batch: LiturgyImportRequest, import_url: str, token: str) -> dict:
        """POST batch to Spring Boot (spec §20).

        Endpoint: POST /internal/v1/liturgy/import
        Headers: Authorization: Bearer <token>
        Body: batch.model_dump_json(by_alias=True, exclude_none=True)

        Returns:
            Parsed JSON response: {importId, status, processed, created, updated, unchanged}
        """
        # TODO: httpx.post(import_url, content=batch.model_dump_json(by_alias=True, exclude_none=True), headers=...)
        raise NotImplementedError
