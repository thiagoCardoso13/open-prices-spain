import json
from datetime import date
from pathlib import Path

from price_tracker.coverage import build_report
from price_tracker.parse import parse_record
from price_tracker.quality import check_all

FIXTURE = Path(__file__).parent / "fixtures" / "prices_sample.json"
AS_OF = date(2026, 12, 4)


def load():
    return check_all(parse_record(r) for r in json.loads(FIXTURE.read_text()))


def test_fixture_report_adds_up():
    checked = load()
    report = build_report(checked, AS_OF)
    assert report["records"] == len(checked) == 130
    assert sum(r["records"] for r in report["by_chain"]) == report["records"]
    assert sum(r["records"] for r in report["by_province"]) == report["records"]
    assert sum(r["records"] for r in report["by_month"]) <= report["records"]
    assert report["usable"] == sum(c.usable for c in checked)
    assert report["usable"] < report["records"]  # the fixture was built with bad records
    assert report["flag_counts"]["not_eur"] > 0
    assert report["flag_counts"]["no_product"] > 0


def test_report_is_json_serialisable_and_reproducible():
    first = json.dumps(build_report(load(), AS_OF), sort_keys=True)
    second = json.dumps(build_report(load(), AS_OF), sort_keys=True)
    assert first == second


def test_report_on_nothing_does_not_divide_by_zero():
    report = build_report([], AS_OF)
    assert report["records"] == 0 and report["freshness"]["share"] == 0.0
    assert report["most_needed"] == []


def test_products_and_most_needed():
    def rec(i, code, chain, name="Item"):
        return {"id": i, "type": "PRODUCT", "product_code": code, "price": 1.0, "currency": "EUR",
                "date": "2026-10-01", "product": {"code": code, "product_name": f"{name} {code}",
                "product_quantity": 100, "product_quantity_unit": "g"},
                "location": {"osm_brand": chain, "osm_tag_value": "supermarket",
                             "osm_address_postcode": "03201"}}

    rows = [rec(1, "A", "Lidl"), rec(2, "A", "Lidl"), rec(3, "A", "Mercadona"),  # history, 2 chains
            rec(4, "B", "Lidl"), rec(5, "B", "Lidl"),                              # needs 1 more
            rec(6, "C", "Dia")]                                                    # single
    report = build_report(check_all(parse_record(r) for r in rows), AS_OF)
    assert report["products"] == {"distinct": 3, "single_observation": 1, "with_history": 1,
                                  "in_several_chains": 1}
    assert [r["code"] for r in report["most_needed"]] == ["B", "C"]
    assert report["most_needed"][0]["needs"] == 1


def test_freshness_counts_the_last_twelve_months():
    def rec(i, d):
        return {"id": i, "type": "PRODUCT", "product_code": str(i), "price": 1.0, "currency": "EUR",
                "date": d, "location": {"osm_brand": "Lidl"}}

    rows = [rec(1, "2026-11-01"), rec(2, "2025-12-05"), rec(3, "2025-12-03"), rec(4, None)]
    report = build_report(check_all(parse_record(r) for r in rows), AS_OF)
    assert report["freshness"]["last_12_months"] == 2


def test_only_supermarkets_count_as_chains_for_a_product():
    def rec(i, kind, brand):
        return {"id": i, "type": "PRODUCT", "product_code": "P", "price": 1.0, "currency": "EUR",
                "date": "2026-10-01", "product": {"code": "P", "product_name": "Pan"},
                "location": {"osm_brand": brand, "osm_tag_value": kind}}

    rows = [rec(1, "supermarket", "Lidl"), rec(2, "mall", "Centro Comercial X")]
    report = build_report(check_all(parse_record(r) for r in rows), AS_OF)
    assert report["products"]["in_several_chains"] == 0
    assert report["most_needed"][0]["chains"] == ["Lidl"]
