from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable
from datetime import date, timedelta
from typing import Any

from .models import Checked

MIN_FOR_HISTORY = 3  # observations a product needs before a price history means anything


def build_report(checked: Iterable[Checked], as_of: date, top: int = 20) -> dict[str, Any]:
    """Coverage and quality figures as plain JSON-ready data. `as_of` keeps it reproducible."""
    items = list(checked)
    total = len(items)

    flag_counts: Counter[str] = Counter()
    for c in items:
        flag_counts.update(c.flags)

    by_chain: dict[str, dict[str, Any]] = {}
    for c in items:
        row = by_chain.setdefault(c.obs.chain, {"chain": c.obs.chain, "records": 0, "usable": 0})
        row["records"] += 1
        row["usable"] += c.usable
    by_province = Counter(c.obs.province or "Unknown" for c in items)
    by_month = Counter(c.obs.date.strftime("%Y-%m") for c in items if c.obs.date)

    cutoff = as_of - timedelta(days=365)
    recent = sum(1 for c in items if c.obs.date and c.obs.date >= cutoff)

    products: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"obs": 0, "chains": set(), "name": None}
    )
    for c in items:
        o = c.obs
        if o.kind != "PRODUCT" or not o.product_code:
            continue
        entry = products[o.product_code]
        entry["obs"] += 1
        # Only supermarkets count as chains: a mall or a day centre is not a place to compare.
        if o.location_kind == "supermarket":
            entry["chains"].add(o.chain)
        entry["name"] = entry["name"] or o.product_name

    thin = [
        {"code": code, "name": e["name"], "observations": e["obs"],
         "needs": MIN_FOR_HISTORY - e["obs"], "chains": sorted(e["chains"])}
        for code, e in products.items()
        if e["name"] and e["obs"] < MIN_FOR_HISTORY
    ]
    # Closest to a usable history first, then by name so the output is stable.
    thin.sort(key=lambda r: (-r["observations"], r["name"].lower(), r["code"]))

    return {
        "as_of": as_of.isoformat(),
        "records": total,
        "usable": sum(1 for c in items if c.usable),
        "flag_counts": dict(sorted(flag_counts.items())),
        "by_chain": sorted(by_chain.values(), key=lambda r: (-r["records"], r["chain"])),
        "by_province": [{"province": p, "records": n} for p, n in by_province.most_common()],
        "by_month": [{"month": m, "records": n} for m, n in sorted(by_month.items())],
        "freshness": {
            "last_12_months": recent,
            "share": round(recent / total, 4) if total else 0.0,
        },
        "products": {
            "distinct": len(products),
            "single_observation": sum(1 for e in products.values() if e["obs"] == 1),
            "with_history": sum(1 for e in products.values() if e["obs"] >= MIN_FOR_HISTORY),
            "in_several_chains": sum(1 for e in products.values() if len(e["chains"]) >= 2),
        },
        "most_needed": thin[:top],
    }
