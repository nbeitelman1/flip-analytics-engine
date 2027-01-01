"""Normalized listing records and tolerant field parsing.

Every data source is normalized into the same small shape before any
analytics run. The core never fetches anything itself: it only reads
records that an adapter (see ``flip_analytics.adapters``) or a file
already produced.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Listing:
    """One normalized resale listing."""

    title: str
    price_dollars: float | None = None
    location: str | None = None
    distance_mi: float | None = None
    platform: str = "unknown"
    category: str | None = None
    description: str = ""
    condition: str | None = None
    resale_low_dollars: float | None = None
    resale_high_dollars: float | None = None
    source_ref: str | None = None
    extra: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, row: dict) -> "Listing":
        return cls(
            title=str(row.get("title") or ""),
            price_dollars=parse_price(row.get("price", row.get("priceDollars"))),
            location=row.get("location"),
            distance_mi=parse_distance_mi(row.get("distance", row.get("distanceMi"))),
            platform=str(row.get("platform") or "unknown"),
            category=row.get("category", row.get("categoryName")),
            description=str(row.get("description") or ""),
            condition=row.get("condition"),
            resale_low_dollars=row.get("resaleLowDollars"),
            resale_high_dollars=row.get("resaleHighDollars"),
            source_ref=row.get("source_ref") or row.get("sourceRef"),
        )


def parse_price(value) -> float | None:
    """Parse prices like '$1,250', '1250', 'Free', or a number."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return None
    if text.lower() == "free":
        return 0.0
    match = re.search(r"\$?\s*([\d,]+(?:\.\d+)?)", text)
    if not match:
        return None
    try:
        return float(match.group(1).replace(",", ""))
    except ValueError:
        return None


def parse_distance_mi(value) -> float | None:
    """Parse distances like '3.2 mi', '<1 mi', or a number."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower()
    if text.startswith("<1"):
        return 0.5
    match = re.search(r"([\d.]+)", text)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def in_range(listing: Listing, max_distance_mi: float = 20.5,
             local_places: set[str] | None = None) -> bool:
    """Range check: distance when known, otherwise a local-place list.

    ``local_places`` is caller-supplied configuration (lowercase place
    names). No places are baked into the core.
    """
    if listing.distance_mi is not None:
        return listing.distance_mi <= max_distance_mi
    if local_places:
        place = (listing.location or "").split(",")[0].strip().lower()
        return place in local_places
    return True
