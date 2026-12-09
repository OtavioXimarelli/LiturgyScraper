#!/usr/bin/env bash
# Run the liturgy scraper (read-only dry-run) and save the batch JSON to responses/.
#
# Usage:
#   ./run_scraper.sh                                # next 14 days from today
#   ./run_scraper.sh --days 1                       # today only
#   ./run_scraper.sh --start-date 2026-12-08        # 14 days from a given date
#   ./run_scraper.sh -s 2026-12-08 -d 7 -o responses
#
# Output: responses/<start-date>.json (overwritten on re-run of the same date).
# Scraper logs go to stderr; only the batch JSON is written to the file.

set -euo pipefail

cd "$(dirname "$0")"

DAYS="${SCRAPER_DAYS_AHEAD:-14}"
START_DATE="$(date +%F)"
OUTPUT_DIR="responses"

while [[ $# -gt 0 ]]; do
    case "$1" in
        -s|--start-date) START_DATE="$2"; shift 2 ;;
        -d|--days) DAYS="$2"; shift 2 ;;
        -o|--output-dir) OUTPUT_DIR="$2"; shift 2 ;;
        -h|--help)
            sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'
            exit 0 ;;
        *) echo "Unknown option: $1 (see --help)" >&2; exit 2 ;;
    esac
done

mkdir -p "$OUTPUT_DIR"
OUTPUT_FILE="${OUTPUT_DIR}/${START_DATE}.json"

echo "Scraping ${DAYS} day(s) from ${START_DATE} -> ${OUTPUT_FILE}" >&2

# Scrape into a temp file first; only publish a complete, valid batch on success.
TMP_FILE="$(mktemp)"
trap 'rm -f "$TMP_FILE"' EXIT
uv run python -m app.main --dry-run --start-date "$START_DATE" --days "$DAYS" > "$TMP_FILE"
mv "$TMP_FILE" "$OUTPUT_FILE"

python3 - "$OUTPUT_FILE" <<'EOF'
import json
import sys

batch = json.load(open(sys.argv[1]))
print(f"Saved {len(batch['days'])} day(s): {batch['period']['from']} -> {batch['period']['to']}")
EOF
