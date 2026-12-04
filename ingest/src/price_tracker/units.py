from __future__ import annotations

# Factor to the base unit: grams for mass, millilitres for volume.
_TO_BASE = {"mg": ("g", 0.001), "g": ("g", 1.0), "kg": ("g", 1000.0),
            "ml": ("ml", 1.0), "cl": ("ml", 10.0), "dl": ("ml", 100.0), "l": ("ml", 1000.0)}


def normalise_quantity(quantity: float | None, unit: str | None) -> tuple[float | None, str | None]:
    """Convert a quantity to grams or millilitres. Unknown units give (None, None)."""
    if quantity is None or unit is None or quantity <= 0:
        return None, None
    entry = _TO_BASE.get(unit.strip().lower())
    if entry is None:
        return None, None
    base, factor = entry
    return quantity * factor, base


def unit_price(price: float, quantity: float | None, unit: str | None) -> float | None:
    """Price per kilogram (unit "g") or per litre (unit "ml"), or None if not computable."""
    if quantity is None or unit not in ("g", "ml") or quantity <= 0:
        return None
    return price / quantity * 1000.0
