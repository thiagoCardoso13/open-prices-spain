from __future__ import annotations

import unicodedata


def _plain(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text)
    return "".join(c for c in folded if not unicodedata.combining(c)).strip().lower()


# Banners that belong to one chain. Order does not matter: the first matching prefix wins.
_PREFIXES = {
    "carrefour": "Carrefour",
    "alcampo": "Alcampo",
    "eroski": "Eroski",
    "mercadona": "Mercadona",
    "lidl": "Lidl",
    "consum": "Consum",
    "ahorramas": "Ahorramas",
    "gadis": "Gadis",
    "bonpreu": "Bonpreu",
    "esclat": "Bonpreu",
    "supeco": "Supeco",
    "aldi": "Aldi",
}


def chain_of(brand: str | None, name: str | None) -> str:
    """Canonical chain name from the OSM brand, falling back to the shop name."""
    raw = (brand or name or "").strip()
    if not raw:
        return "Unknown"
    plain = _plain(raw)
    if plain == "dia" or plain.startswith("dia "):
        return "Dia"
    for prefix, chain in _PREFIXES.items():
        if plain.startswith(prefix):
            return chain
    return raw
