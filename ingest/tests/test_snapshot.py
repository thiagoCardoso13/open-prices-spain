import json
from datetime import date
from pathlib import Path

from price_tracker.__main__ import main
from price_tracker.snapshot import build_snapshot, write_snapshot

FIXTURE = Path(__file__).parent / "fixtures" / "prices_sample.json"
AS_OF = date(2026, 12, 4)


def records():
    return json.loads(FIXTURE.read_text())


def test_snapshot_counts_rejected_and_duplicate_records():
    rows = records() + [records()[0], {"id": 999999, "price": None}]
    snap = build_snapshot(rows, AS_OF)
    assert snap["records"] == 130
    assert snap["duplicates_skipped"] == 1
    assert snap["rejected"] == 1
    assert snap["source"]["licence"] == "ODbL"


def test_written_snapshot_is_stable_json(tmp_path):
    out = tmp_path / "data" / "coverage.json"
    write_snapshot(build_snapshot(records(), AS_OF), out)
    first = out.read_text()
    write_snapshot(build_snapshot(list(reversed(records())), AS_OF), out)
    assert first.endswith("\n")
    assert json.loads(first)["records"] == 130
    # Same data in another order gives the same flag and chain figures.
    again = json.loads(out.read_text())
    assert again["flag_counts"] == json.loads(first)["flag_counts"]


def test_cli_writes_the_snapshot(tmp_path, monkeypatch):
    monkeypatch.setattr("price_tracker.__main__.iter_country_records", lambda c: iter(records()))
    out = tmp_path / "c.json"
    assert main(["--out", str(out)]) == 0
    assert json.loads(out.read_text())["records"] == 130


def test_cli_keeps_old_snapshot_when_the_api_returns_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("price_tracker.__main__.iter_country_records", lambda c: iter([]))
    out = tmp_path / "c.json"
    out.write_text("old")
    assert main(["--out", str(out)]) == 1
    assert out.read_text() == "old"
    assert "no records" in capsys.readouterr().err


def test_cli_reports_api_failures(tmp_path, monkeypatch, capsys):
    from price_tracker.client import ApiError

    def boom(country):
        raise ApiError("down")
        yield  # pragma: no cover

    monkeypatch.setattr("price_tracker.__main__.iter_country_records", boom)
    assert main(["--out", str(tmp_path / "c.json")]) == 1
    assert "down" in capsys.readouterr().err
