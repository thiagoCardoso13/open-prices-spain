from __future__ import annotations

import json
from collections.abc import Iterable
from datetime import date
from pathlib import Path
from typing import Any

from .coverage import build_report
from .parse import ParseError, parse_record
from .quality import check_all


def build_snapshot(raw_records: Iterable[dict[str, Any]], as_of: date) -> dict[str, Any]:
    """Parse, check and summarise raw records. Broken records are counted, not hidden."""
    observations = []
    rejected = 0
    duplicates = 0
    seen: set[Any] = set()
    for raw in raw_records:
        # Pages can shift if someone adds a price while we read, so the same id may come twice.
        if raw.get("id") in seen:
            duplicates += 1
            continue
        seen.add(raw.get("id"))
        try:
            observations.append(parse_record(raw))
        except ParseError:
            rejected += 1
    report = build_report(check_all(observations), as_of)
    report["rejected"] = rejected
    report["duplicates_skipped"] = duplicates
    report["source"] = {
        "name": "Open Prices (Open Food Facts)",
        "url": "https://prices.openfoodfacts.org",
        "licence": "ODbL",
        "country": "ES",
    }
    return report


def write_snapshot(snapshot: dict[str, Any], path: Path) -> None:
    """Write JSON with stable key order and a trailing newline, so git diffs stay small."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
