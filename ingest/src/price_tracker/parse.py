from __future__ import annotations

from datetime import date
from typing import Any

from .chains import chain_of
from .models import Observation
from .provinces import clean_postcode, province_of
from .units import normalise_quantity


class ParseError(ValueError):
    """The record is too broken to describe (no id or no numeric price)."""


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.replace(",", "."))
        except ValueError:
            return None
    return None


def _date(value: Any) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def parse_record(raw: dict[str, Any]) -> Observation:
    """Turn one Open Prices record into an Observation. Optional fields may be missing."""
    record_id = raw.get("id")
    price = _number(raw.get("price"))
    if not isinstance(record_id, int) or price is None:
        raise ParseError(f"record without id or numeric price: {raw.get('id')!r}")

    product = raw.get("product") or {}
    location = raw.get("location") or {}
    raw_unit = product.get("product_quantity_unit")
    quantity, unit = normalise_quantity(_number(product.get("product_quantity")), raw_unit)
    postcode = clean_postcode(location.get("osm_address_postcode"))

    return Observation(
        id=record_id,
        kind=raw.get("type") or "PRODUCT",
        product_code=raw.get("product_code") or product.get("code") or None,
        product_name=(product.get("product_name") or None),
        categories=tuple(product.get("categories_tags") or ()),
        chain=chain_of(location.get("osm_brand"), location.get("osm_name")),
        location_id=location.get("id"),
        location_kind=location.get("osm_tag_value"),
        city=location.get("osm_address_city"),
        postcode=postcode,
        province=province_of(postcode),
        date=_date(raw.get("date")),
        price=price,
        currency=raw.get("currency"),
        discounted=bool(raw.get("price_is_discounted")),
        quantity=quantity,
        unit=unit,
        raw_unit=raw_unit or None,
    )
