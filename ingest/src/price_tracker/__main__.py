from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .client import ApiError, iter_country_records
from .snapshot import build_snapshot, write_snapshot

DEFAULT_OUT = Path(__file__).resolve().parents[3] / "web" / "public" / "data" / "coverage.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the Spain coverage snapshot.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--country", default="ES")
    args = parser.parse_args(argv)

    try:
        records = list(iter_country_records(args.country))
    except ApiError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if not records:
        # An empty answer is more likely a broken request than an empty country: keep old data.
        print("error: the API returned no records; snapshot not written", file=sys.stderr)
        return 1

    snapshot = build_snapshot(records, date.today())
    write_snapshot(snapshot, args.out)
    print(f"{snapshot['records']} records, {snapshot['usable']} usable -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
