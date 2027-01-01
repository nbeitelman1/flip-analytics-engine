"""Title classification for second-hand furniture categories.

Extracted from the per-run refresh scripts, where the same classifier
was copied forward and refined run after run. The rules are title-only
on purpose: a title is the one field every source reliably provides.
"""

from __future__ import annotations

import re

CATEGORIES = [
    "Dressers",
    "Nightstand pairs",
    "Dining sets",
    "Buffets & sideboards",
    "Desks",
]

# Buy ceilings in dollars. A ceiling is a discipline rule, not a
# valuation: at or under it, a piece can clear the target margin after
# supplies and time. ``None`` means no ceiling is enforced.
DEFAULT_CEILINGS: dict[str, float | None] = {
    "Dressers": 150,
    "Nightstand pairs": 80,
    "Dining sets": 160,
    "Buffets & sideboards": 150,
    "Desks": None,
}


def classify_title(title: str) -> list[str]:
    """Return every category a listing title matches (possibly none)."""
    t = (title or "").lower().replace("dinning", "dining")
    cats: list[str] = []

    if re.search(
        r"dresser|armoire|bureau|wardrobe|chest of drawers|chifforobe"
        r"|gentleman.?s chest",
        t,
    ) or (("chest" in t) and "tool" not in t):
        if "tool chest" not in t and "toy chest" not in t:
            cats.append("Dressers")

    # Pairs only: a single nightstand is a different, slower market.
    if re.search(r"nightstand|night stand|bedside", t):
        if re.search(
            r"pair|set of 2|two|\b2\b|x2|\(2\)|matching.*night|nightstands", t
        ):
            cats.append("Nightstand pairs")

    if re.search(r"dining|dinette|kitchen table|breakfast nook", t):
        if re.search(
            r"dining set|dining table|dinette|kitchen table set"
            r"|table (and|&|with|w/)|table set|dining room",
            t,
        ):
            cats.append("Dining sets")

    if re.search(r"buffet|sideboard|credenza", t):
        cats.append("Buffets & sideboards")

    if re.search(r"\bdesk\b|desks", t) and "desktop" not in t.replace(
        "desk top", ""
    ):
        cats.append("Desks")

    return cats


def primary_category(title: str, preferred: list[str] | None = None) -> str | None:
    """Pick one category, preferring a caller-supplied search group."""
    cats = classify_title(title)
    if not cats:
        return None
    if preferred:
        for group in preferred:
            if group in cats:
                return group
    return cats[0]
