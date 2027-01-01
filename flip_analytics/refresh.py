"""Run-over-run refresh tracking.

A refresh is only useful compared with the last one. This module holds
the comparison logic the dated runs shared: which listings are new
(by a caller-supplied reference key), which are duplicates inside one
run (same title and price), and how per-source summaries combine into
one snapshot per category.
"""

from __future__ import annotations

import statistics

from .classify import DEFAULT_CEILINGS
from .listings import Listing


def diff_new(listings: list[Listing], known_refs: set[str]) -> list[Listing]:
    """Listings whose reference key was not seen in earlier runs."""
    return [x for x in listings if x.source_ref and x.source_ref not in known_refs]


def dedupe_by_title_price(listings: list[Listing]) -> list[Listing]:
    """Drop exact title+price duplicates, keeping first occurrence."""
    seen: set[tuple[str, float | None]] = set()
    unique: list[Listing] = []
    for item in listings:
        key = (item.title, item.price_dollars)
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def combine_summaries(
    per_source: list[dict[str, dict]],
    ceilings: dict[str, float | None] | None = None,
) -> dict[str, dict]:
    """Combine per-source category summaries into one snapshot.

    Each input maps category -> {"sampleSize", "prices" or "median",
    ...}. Sources that report raw prices are preferred, because a
    combined median must be computed from the pooled prices, never by
    averaging medians.
    """
    ceilings = DEFAULT_CEILINGS if ceilings is None else ceilings
    pooled_prices: dict[str, list[float]] = {}
    pooled_counts: dict[str, int] = {}
    for summary in per_source:
        for cat, row in summary.items():
            pooled_counts[cat] = pooled_counts.get(cat, 0) + int(row.get("sampleSize", 0))
            prices = row.get("prices")
            if prices:
                pooled_prices.setdefault(cat, []).extend(float(p) for p in prices)
    out: dict[str, dict] = {}
    for cat, count in pooled_counts.items():
        prices = pooled_prices.get(cat, [])
        ceiling = ceilings.get(cat)
        out[cat] = {
            "sampleSize": count,
            "median": statistics.median(prices) if prices else 0.0,
            "underCeiling": (
                sum(1 for p in prices if p <= ceiling)
                if ceiling is not None and prices else None
            ),
        }
    return out
