"""Per-piece research heuristics: brand, era, and catalog hints.

These functions only claim what a title or description actually
supports. Every age result is phrased as seller-stated and flagged for
in-person verification, because a listing title is a claim, not proof.
"""

from __future__ import annotations

import re

BRANDS = [
    "IKEA", "Thomasville", "Bassett", "Bernhardt", "Ethan Allen",
    "Drexel", "Lexington", "Broyhill", "Hooker", "Hekman", "Stanley",
    "Theodore Alexander", "Ashley Furniture", "Ashley", "Pottery Barn",
    "Cindy Crawford", "Haverty's", "Havertys", "Kincaid", "Founders",
    "Bombay Company", "Dixie", "Michael Amini", "Tommy Bahama",
    "Rachael Ray", "Rachel Ray", "Rooms To Go", "Sauder", "SICOTAS",
    "Pier 1", "Babcock", "Huntley", "Century", "Henredon", "Lane",
    "American Drew", "Kling", "Emperor", "Aspen Home", "Varidesk",
    "Meridian", "World Market", "Cortina", "Century Furniture",
    "Signature Home Furnishings", "Stanley Furniture",
]

_NAMED_LINES = (
    r"\b(Peninsula|Grand Cayman|TARVA|HEMNES|ALEX|Old Tavern"
    r"|Country Craftsman|Antique Pine|Asian Campaign|Palm Court"
    r"|Riverdale)\b"
)


def detect_brand(title: str, description: str = "") -> str | None:
    text = f"{title} {description or ''}"
    for brand in BRANDS:
        if re.search(r"\b" + re.escape(brand) + r"\b", text, re.I):
            return brand
    return None


def detect_age(title: str, description: str = "") -> str | None:
    t = f"{title} {description or ''}"
    m = re.search(r"circa\s*(18|19|20)\d{2}\s*[-–]\s*(18|19|20)\d{2}", t, re.I)
    if m:
        return f"Seller-stated era: {m.group(0)}; verify in person"
    m = re.search(r"\b(19[2-9]0s|1970s|1970’s|1980s|1980’s|1800s|1900s)\b", t)
    if m:
        return f"Seller-stated era: {m.group(0)}; verify in person"
    m = re.search(r"\b(19\d{2})\b", t)
    if m:
        return f"Seller-stated year/era: {m.group(1)}; verify in person"
    low = t.lower()
    if "mid-century" in low or re.search(r"\bmcm\b", low):
        return "Mid-century style (c. 1950s-1970s) per seller title; verify in person"
    if "art deco" in low:
        return ("Art Deco style per seller title (original era "
                "c. 1920s-1940s if period); verify in person")
    if "antique" in low:
        return ("Seller-described as antique in the title - era not "
                "further specified; verify in person")
    if "vintage" in low:
        return ("Seller-described as vintage in the title - era not "
                "further specified; verify in person")
    return None


def catalog_match(title: str, brand: str | None = None) -> str | None:
    m = re.search(r"[Mm]odel\s+([0-9A-Za-z\-]+)", title)
    if m:
        maker = brand or "manufacturer"
        return f"Seller lists model {m.group(1)} in the title - match against {maker} catalogs"
    for pattern in [r'"([^"]{3,40})"', _NAMED_LINES]:
        m = re.search(pattern, title)
        if m:
            maker = brand or "manufacturer"
            return f"Named line/collection in title: {m.group(1)} - match against {maker} catalogs"
    return None


def build_dossier(title: str, description: str = "") -> dict:
    brand = detect_brand(title, description)
    return {
        "brand": brand,
        "ageEstimate": detect_age(title, description),
        "catalogMatch": catalog_match(title, brand),
    }
