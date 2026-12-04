from datetime import date

import pytest

from price_tracker.parse import ParseError, parse_record
from price_tracker.quality import check_all, find_outliers, record_flags


def raw(**over):
    base = {
        "id": 1, "type": "PRODUCT", "product_code": "111", "price": 1.5, "currency": "EUR",
        "price_is_discounted": False, "date": "2026-11-02",
        "product": {"code": "111", "product_name": "Leche", "product_quantity": 1,
                    "product_quantity_unit": "l", "categories_tags": ["en:milks"]},
        "location": {"id": 9, "osm_name": "Mercadona", "osm_brand": "Mercadona",
                     "osm_tag_value": "supermarket", "osm_address_postcode": "03201",
                     "osm_address_city": "Elche"},
    }
    base.update(over)
    return base


def test_parse_complete_record():
    o = parse_record(raw())
    assert (o.chain, o.province, o.date) == ("Mercadona", "Alicante", date(2026, 11, 2))
    assert (o.quantity, o.unit) == (1000, "ml")
    assert o.categories == ("en:milks",)


def test_parse_tolerates_missing_optional_parts():
    o = parse_record(raw(product=None, location=None, date=None, product_code=None))
    assert o.chain == "Unknown" and o.date is None and o.quantity is None


def test_parse_reads_price_given_as_text_with_comma():
    assert parse_record(raw(price="2,49")).price == 2.49


@pytest.mark.parametrize("bad", [{"id": None}, {"price": None}, {"price": "abc"}, {"price": True}])
def test_parse_rejects_records_without_id_or_price(bad):
    with pytest.raises(ParseError):
        parse_record(raw(**bad))


def test_clean_record_has_no_flags():
    assert record_flags(parse_record(raw())) == set()


@pytest.mark.parametrize(
    ("over", "flag"),
    [
        ({"currency": "USD"}, "not_eur"),
        ({"currency": None}, "not_eur"),
        ({"type": "CATEGORY", "product_code": None}, "no_product"),
        ({"date": None}, "no_date"),
        ({"price_is_discounted": True}, "discounted"),
        ({"price": 995.0}, "implausible_price"),
        ({"price": 0}, "implausible_price"),
    ],
)
def test_record_flags(over, flag):
    assert flag in record_flags(parse_record(raw(**over)))


def test_missing_vs_unknown_quantity_are_told_apart():
    no_qty = raw()
    no_qty["product"] = {"code": "111", "product_name": "x"}
    unknown = raw()
    unknown["product"] = {"code": "111", "product_quantity": 2, "product_quantity_unit": "pieces"}
    assert "no_quantity" in record_flags(parse_record(no_qty))
    assert "unknown_unit" in record_flags(parse_record(unknown))


def test_location_flags():
    r = raw()
    r["location"] = {"osm_tag_value": "fuel", "osm_address_postcode": "bad"}
    flags = record_flags(parse_record(r))
    assert {"not_supermarket", "no_postcode"} <= flags


def _many(prices):
    return [parse_record(raw(id=i + 1, price=p)) for i, p in enumerate(prices)]


def test_outlier_found_on_unit_price():
    obs = _many([1.0, 1.1, 0.9, 1.2, 1.0, 1.05, 0.95, 1.1, 1.0, 1.15, 60.0])
    assert find_outliers(obs) == {11}


def test_no_outliers_in_a_small_sample():
    assert find_outliers(_many([1.0, 1.1, 90.0])) == set()


def test_outlier_search_ignores_other_currencies_and_implausible_prices():
    obs = _many([1.0] * 12)
    obs.append(parse_record(raw(id=99, price=500.0, currency="USD")))
    assert find_outliers(obs) == set()


def test_check_all_marks_outliers_as_blocking():
    checked = check_all(_many([1.0, 1.1, 0.9, 1.2, 1.0, 1.05, 0.95, 1.1, 1.0, 1.15, 60.0]))
    bad = [c for c in checked if "price_outlier" in c.flags]
    assert len(bad) == 1 and not bad[0].usable
    assert sum(c.usable for c in checked) == 10
