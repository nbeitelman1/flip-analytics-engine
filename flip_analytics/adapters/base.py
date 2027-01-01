"""Marketplace adapter interface — fetching adapters are NOT included.

This file is an intentional stub.

The analytics core works on normalized ``Listing`` records (see
``flip_analytics.listings``). How those records are obtained from any
given marketplace is deliberately left out of this public release, out
of caution about marketplace platform terms. Supply your own source
that respects the terms of wherever you obtain listings, or load
records from a local JSON file with ``load_listings_json`` below.

No fetching code, no credentials, and no platform-specific access
logic ship in this repository.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol

from ..listings import Listing


class ListingSource(Protocol):
    """Anything that can yield normalized listings for one refresh run."""

    name: str

    def fetch(self, queries: list[str], max_distance_mi: float) -> list[Listing]:
        """Return normalized listings for the given search terms."""
        ...


class StubSource:
    """Placeholder adapter that explains itself instead of fetching."""

    name = "stub"

    def fetch(self, queries: list[str], max_distance_mi: float) -> list[Listing]:
        raise NotImplementedError(
            "Fetching adapters are intentionally not included in this "
            "release. Implement ListingSource against a data source you "
            "are permitted to use, or load a local JSON export with "
            "load_listings_json()."
        )


def load_listings_json(path: str | Path) -> list[Listing]:
    """Load normalized listings from a local JSON array of objects."""
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Listing.from_dict(row) for row in rows]
