"""CLI: summarize a local JSON file of normalized listings.

Usage:
    python -m flip_analytics examples/sample_listings.json

Prints one line per category (sample size, median ask, count at or
under the buy ceiling) plus a JSON summary. This is the same summary
shape each dated refresh run saved as its snapshot.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .adapters.base import load_listings_json
from .classify import primary_category
from .pricing import summarize_by_category


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    listings = load_listings_json(Path(argv[0]))
    for item in listings:
        if not item.category:
            item.category = primary_category(item.title)
    listings = [x for x in listings if x.category]
    summary = summarize_by_category(listings)
    for cat, row in summary.items():
        print(
            f"{cat}: n={row['sampleSize']} median=${row['median']:g} "
            f"underCeiling={row['underCeiling']}"
        )
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
