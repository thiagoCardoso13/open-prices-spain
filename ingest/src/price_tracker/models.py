from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Observation:
    """One price record from Open Prices, normalised."""

    id: int
    kind: str  # "PRODUCT" or "CATEGORY"
    product_code: str | None
    product_name: str | None
    categories: tuple[str, ...]
    chain: str
    location_id: int | None
    location_kind: str | None  # OSM shop type, e.g. "supermarket"
    city: str | None
    postcode: str | None
    province: str | None
    date: date | None
    price: float
    currency: str | None
    discounted: bool
    quantity: float | None  # product quantity in `unit`
    unit: str | None  # "g" or "ml" after normalisation
    raw_unit: str | None  # the unit as published, kept to tell "missing" from "unknown"


@dataclass(frozen=True)
class Checked:
    """An observation with its quality flags."""

    obs: Observation
    flags: frozenset[str]

    @property
    def usable(self) -> bool:
        return not (self.flags & BLOCKING_FLAGS)


# Flags that make a record unfit for comparing prices.
BLOCKING_FLAGS = frozenset(
    {"not_eur", "no_product", "no_quantity", "unknown_unit", "price_outlier", "implausible_price"}
)
# Flags that only describe the record.
INFO_FLAGS = frozenset({"no_date", "discounted", "not_supermarket", "no_postcode"})
