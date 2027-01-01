"""Pricing math: medians, buy ceilings, margins, and ROI discipline.

The point of this module is restraint. Asking prices are noisy, so the
engine summarizes a whole category (median, sample size, share under
the buy ceiling) instead of trusting any single listing, and it keeps
resale estimates as an explicit low/high range so margin is always
shown as a range too.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass

from .classify import DEFAULT_CEILINGS
from .listings import Listing


@dataclass
class CategorySummary:
    category: str
    sample_size: int
    median_dollars: float
    under_ceiling: int | None
    ceiling_dollars: float | None

    def to_dict(self) -> dict:
        return {
            "sampleSize": self.sample_size,
            "median": self.median_dollars,
            "underCeiling": self.under_ceiling,
            "ceiling": self.ceiling_dollars,
        }


def under_ceiling(prices: list[float], ceiling: float | None) -> int | None:
    if ceiling is None:
        return None
    return sum(1 for p in prices if p <= ceiling)


def category_summary(
    category: str,
    listings: list[Listing],
    ceilings: dict[str, float | None] | None = None,
) -> CategorySummary:
    ceilings = DEFAULT_CEILINGS if ceilings is None else ceilings
    ceiling = ceilings.get(category)
    prices = [x.price_dollars for x in listings if x.price_dollars is not None]
    return CategorySummary(
        category=category,
        sample_size=len(listings),
        median_dollars=statistics.median(prices) if prices else 0.0,
        under_ceiling=under_ceiling(prices, ceiling),
        ceiling_dollars=ceiling,
    )


def summarize_by_category(
    listings: list[Listing],
    ceilings: dict[str, float | None] | None = None,
) -> dict[str, dict]:
    by_cat: dict[str, list[Listing]] = {}
    for item in listings:
        if item.category:
            by_cat.setdefault(item.category, []).append(item)
    return {
        cat: category_summary(cat, items, ceilings).to_dict()
        for cat, items in by_cat.items()
    }


@dataclass
class Margin:
    low_dollars: float | None
    high_dollars: float | None

    @property
    def is_positive(self) -> bool | None:
        if self.low_dollars is None:
            return None
        return self.low_dollars > 0


def margin(listing: Listing) -> Margin:
    """Resale range minus asking price. Either side may be unknown."""
    if listing.price_dollars is None:
        return Margin(None, None)
    low = (
        listing.resale_low_dollars - listing.price_dollars
        if listing.resale_low_dollars is not None
        else None
    )
    high = (
        listing.resale_high_dollars - listing.price_dollars
        if listing.resale_high_dollars is not None
        else None
    )
    return Margin(low, high)


def passes_ceiling(listing: Listing,
                   ceilings: dict[str, float | None] | None = None) -> bool | None:
    """True/False when a ceiling applies to the category, else None."""
    ceilings = DEFAULT_CEILINGS if ceilings is None else ceilings
    ceiling = ceilings.get(listing.category or "")
    if ceiling is None or listing.price_dollars is None:
        return None
    return listing.price_dollars <= ceiling


def selling_margin(buy_dollars: float | None, sell_dollars: float | None,
                   days_to_sell: float | None = None) -> dict:
    """What actually happened on a completed flip, when both prices exist."""
    gross = (
        sell_dollars - buy_dollars
        if buy_dollars is not None and sell_dollars is not None
        else None
    )
    multiple = (
        sell_dollars / buy_dollars
        if buy_dollars and sell_dollars is not None
        else None
    )
    return {
        "grossDollars": gross,
        "multiple": multiple,
        "daysToSell": days_to_sell,
        "meetsThreeXRule": (multiple is not None and multiple >= 3.0),
    }
