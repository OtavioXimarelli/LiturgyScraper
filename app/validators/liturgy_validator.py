"""Validation + hashing (spec §14-16, §19).

Two hashes per day:
- source_hash  = SHA256(raw HTML) - for audit
- content_hash = SHA256(canonical JSON of liturgical content) - for change detection

Plus cross-source validation: CNBB (PRIMARY) vs Vatican (VALIDATION).
Java analogy: Domain Service + Bean Validation.
"""

import hashlib
import json

from app.models.liturgy import LiturgicalDay, Reading, Validation, ValidationStatus


def calculate_source_hash(raw_html: str) -> str:
    """SHA256 of raw HTML string (spec §14.1).

    Returns:
        "sha256:<hex>" e.g. "sha256:abc123..."
    """
    # TODO: hashlib.sha256(raw_html.encode("utf-8")).hexdigest()
    raise NotImplementedError


def calculate_content_hash(canonical_data: dict) -> str:
    """SHA256 of canonical JSON (spec §16).

    Must be deterministic: sort_keys=True, separators=(",", ":"), ensure_ascii=False.
    Do NOT include scrapedAt, URLs, versions - only liturgical content.
    """
    # TODO:
    # canonical = json.dumps(canonical_data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    # return f"sha256:{hashlib.sha256(canonical.encode('utf-8')).hexdigest()}"
    raise NotImplementedError


def content_hash_for_day(day: LiturgicalDay) -> str:
    """Helper: builds canonical dict from LiturgicalDay and hashes it."""
    # TODO: day.model_dump(by_alias=True, exclude_none=True) -> filter only relevant fields -> calculate_content_hash
    raise NotImplementedError


def cross_validate(
    cnbb_readings: list[Reading],
    vatican_readings: list[Reading],
) -> Validation:
    """Compare CNBB vs Vatican readings (spec §19).

    Compares reference strings (e.g. "Mt 22,34-40") for each type.

    Returns:
        Validation with status VALID/WARNING/REVIEW_REQUIRED and warnings list.
        Example warning: "GOSPEL_REFERENCE_MISMATCH: CNBB=Mt 22,34-40 Vatican=Mt 22,35-40"
    """
    # TODO: map by ReadingType, compare references, build warnings, decide status
    raise NotImplementedError
