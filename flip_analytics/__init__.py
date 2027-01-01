"""Flip Analytics Engine — resale pricing and refresh analytics core."""

from .classify import CATEGORIES, DEFAULT_CEILINGS, classify_title
from .dossier import catalog_match, detect_age, detect_brand
from .listings import Listing, parse_distance_mi, parse_price
from .pricing import category_summary, margin, selling_margin, under_ceiling
from .refresh import combine_summaries, dedupe_by_title_price, diff_new

__all__ = [
    "CATEGORIES",
    "DEFAULT_CEILINGS",
    "Listing",
    "catalog_match",
    "category_summary",
    "classify_title",
    "combine_summaries",
    "dedupe_by_title_price",
    "detect_age",
    "detect_brand",
    "diff_new",
    "margin",
    "parse_distance_mi",
    "parse_price",
    "selling_margin",
    "under_ceiling",
]

__version__ = "1.0.0"
