# Flip Analytics Engine

Pricing discipline for resale flipping, as working code.

Most casual resellers price from vibes: one listing that looks cheap,
one guess at what it might sell for. This engine replaces that with a
repeatable refresh: enumerate a whole category, summarize the full
set, compare it with the last run, and only then decide what is
actually a deal.

## What it does

- **Pricing research** — classifies listing titles into tracked
  furniture categories (dressers, nightstand pairs, dining sets,
  buffets & sideboards, desks) and summarizes each category by sample
  size and median asking price.
- **Margin math** — applies a per-category buy ceiling (the price at
  or under which a piece can still clear its target margin), counts
  how much of the market sits under that ceiling, and expresses resale
  estimates as a low/high range so margin is always a range, never a
  single confident number. Completed flips are scored on gross margin,
  price multiple, and days to sell.
- **Per-piece dossiers** — conservative brand, era, and catalog-match
  heuristics that only claim what a title or description supports, and
  label seller-stated ages as unverified until seen in person.
- **Run-over-run refresh tracking** — diffs a new run against earlier
  runs to find genuinely new listings, removes title+price duplicates
  inside a run, and pools per-source summaries into one snapshot per
  category. A combined median is computed from pooled prices, never by
  averaging medians.

## Architecture

```
flip_analytics/
  listings.py    Normalized Listing record + tolerant price/distance parsing
  classify.py    Title -> category rules and default buy ceilings
  pricing.py     Category summaries, ceiling checks, margin / ROI math
  dossier.py     Brand, era, and catalog-match heuristics
  refresh.py     New-vs-known diffing, dedupe, pooled snapshot combining
  adapters/
    base.py      ListingSource interface + intentional stub (see Notes)
examples/
  sample_listings.json   Synthetic example listings (invented, see Notes)
tests/
  test_core.py
```

The core is pure Python 3, standard library only. It reads records;
it does not fetch them.

## Quick start

```bash
python -m flip_analytics examples/sample_listings.json
python -m unittest discover -s tests -v
```

Or from Python:

```python
from flip_analytics import classify_title, category_summary
from flip_analytics.listings import Listing

items = [Listing(title="Solid wood dresser", price_dollars=120,
                 category="Dressers")]
print(classify_title("Pair of nightstands, set of 2"))
print(category_summary("Dressers", items))
```

## Notes

- **Fetching adapters are intentionally not included.** This release
  ships the analytics and pricing core only, plus an adapter interface
  (`flip_analytics/adapters/base.py`) that documents the contract a
  source must satisfy. The fetching adapters used in the original
  private runs are excluded out of caution about marketplace platform
  terms — the same caution that keeps a related private project of
  the author's unpublished. Implement the interface against a data
  source you are permitted to use, or feed the core a local JSON
  export.
- **Sample data is synthetic.** Every listing in `examples/` is
  invented for demonstration. The engine's real runs produced only
  aggregated statistics (sample size, median, under-ceiling counts per
  category per day); no real listing links, seller names, or personal
  buying records are included in this repository.
- **Asking prices are not sold prices.** Medians here describe what
  sellers ask. Treat them as market shape, not as proof of what a
  piece will sell for, and verify construction, materials, and maker
  marks in person before money moves.

## License

MIT — see `LICENSE`.
