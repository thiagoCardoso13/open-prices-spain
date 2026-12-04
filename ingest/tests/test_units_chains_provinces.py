import pytest

from price_tracker.chains import chain_of
from price_tracker.provinces import clean_postcode, province_of
from price_tracker.units import normalise_quantity, unit_price


@pytest.mark.parametrize(
    ("brand", "name", "chain"),
    [
        ("Carrefour Express", None, "Carrefour"),
        ("Carrefour Market", None, "Carrefour"),
        ("Carrefour", "x", "Carrefour"),
        ("Dia", None, "Dia"),
        ("Dia %", None, "Dia"),
        ("Diagonal Market", None, "Diagonal Market"),
        ("Esclat", None, "Bonpreu"),
        ("Supeco", None, "Supeco"),
        ("Ahorramás", None, "Ahorramas"),
        (None, "Mercadona Alicante", "Mercadona"),
        (None, None, "Unknown"),
        ("  ", None, "Unknown"),
    ],
)
def test_chain_of(brand, name, chain):
    assert chain_of(brand, name) == chain


def test_supeco_is_not_merged_into_carrefour():
    # Same owner, but a different banner and price level: kept apart on purpose.
    assert chain_of("Supeco", None) != chain_of("Carrefour", None)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("03201", "03201"), ("03 201", "03201"), ("3201", None), ("99999", None), ("abcde", None),
     (None, None), ("", None)],
)
def test_clean_postcode(value, expected):
    assert clean_postcode(value) == expected


def test_province_of():
    assert province_of("03201") == "Alicante"
    assert province_of("28001") == "Madrid"
    assert province_of("07001") == "Illes Balears"
    assert province_of("nonsense") is None


@pytest.mark.parametrize(
    ("quantity", "unit", "expected"),
    [(500, "g", (500, "g")), (1, "kg", (1000, "g")), (33, "cl", (330, "ml")),
     (1.5, "l", (1500, "ml")), (250, "ML", (250, "ml")), (2, "pieces", (None, None)),
     (0, "g", (None, None)), (-3, "g", (None, None)), (None, "g", (None, None)),
     (100, None, (None, None))],
)
def test_normalise_quantity(quantity, unit, expected):
    assert normalise_quantity(quantity, unit) == expected


def test_unit_price_per_kilo_and_litre():
    assert unit_price(1.20, 500, "g") == pytest.approx(2.40)
    assert unit_price(0.90, 1000, "ml") == pytest.approx(0.90)


def test_unit_price_needs_a_known_unit_and_positive_quantity():
    assert unit_price(1.0, None, "g") is None
    assert unit_price(1.0, 100, None) is None
    assert unit_price(1.0, 0, "g") is None
