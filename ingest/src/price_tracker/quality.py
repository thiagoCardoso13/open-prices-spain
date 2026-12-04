from __future__ import annotations

import math
import statistics
from collections.abc import Iterable

from .models import Checked, Observation
from .units import unit_price

MAX_PLAUSIBLE_PRICE = 100.0  # EUR for a single supermarket item


def record_flags(obs: Observation) -> set[str]:
    """Flags decided by the record alone (outliers need the whole dataset)."""
    flags: set[str] = set()
    if obs.currency != "EUR":
        flags.add("not_eur")
    if obs.kind != "PRODUCT" or not obs.product_code:
        flags.add("no_product")
    elif obs.quantity is None:
        flags.add("unknown_unit" if obs.raw_unit else "no_quantity")
    if obs.date is None:
        flags.add("no_date")
    if obs.discounted:
        flags.add("discounted")
    if obs.location_kind != "supermarket":
        flags.add("not_supermarket")
    if obs.postcode is None:
        flags.add("no_postcode")
    if obs.price <= 0 or obs.price > MAX_PLAUSIBLE_PRICE:
        flags.add("implausible_price")
    return flags


def find_outliers(observations: Iterable[Observation], k: float = 5.0) -> set[int]:
    """Ids whose unit price is far from the rest, on a log scale (median and MAD).

    Only euro, plausible records with a computable unit price take part, and at least ten
    are needed: with fewer, a median says nothing.
    """
    points = []
    for obs in observations:
        if obs.currency != "EUR" or obs.price <= 0 or obs.price > MAX_PLAUSIBLE_PRICE:
            continue
        value = unit_price(obs.price, obs.quantity, obs.unit)
        if value:
            points.append((obs.id, math.log(value)))
    if len(points) < 10:
        return set()
    center = statistics.median(v for _, v in points)
    mad = statistics.median(abs(v - center) for _, v in points)
    spread = max(mad * 1.4826, 0.25)  # floor so a tight sample does not flag everything
    return {i for i, v in points if abs(v - center) > k * spread}


def check_all(observations: Iterable[Observation]) -> list[Checked]:
    observations = list(observations)
    outliers = find_outliers(observations)
    result = []
    for obs in observations:
        flags = record_flags(obs)
        if obs.id in outliers:
            flags.add("price_outlier")
        result.append(Checked(obs, frozenset(flags)))
    return result
