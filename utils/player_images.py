"""
Player Images Utility
---------------------
Loads player_image.csv and provides:
  - get_player_image_url(name)  → URL string or PLACEHOLDER_URL
  - PLACEHOLDER_URL             → generic silhouette for missing players

Handles both full names (Virat Kohli) and abbreviated names (V Kohli)
by building a smart lookup that tries multiple matching strategies.
"""

import os
import pandas as pd
from functools import lru_cache

# ── Paths ──────────────────────────────────────────────────────────────────────
_BASE_DIR = os.path.dirname(os.path.dirname(__file__))
_CSV_PATH = os.path.join(_BASE_DIR, "assets", "player_image.csv")

# ── Generic placeholder ────────────────────────────────────────────────────────
PLACEHOLDER_URL = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
    "<circle cx='50' cy='50' r='50' fill='%23E4EBF5'/>"
    "<circle cx='50' cy='38' r='18' fill='%239BAAB8'/>"
    "<ellipse cx='50' cy='85' rx='28' ry='20' fill='%239BAAB8'/>"
    "</svg>"
)

def _fix_wikimedia_url(url: str) -> str:
    """
    Convert Wikimedia Special:FilePath URLs to direct image URLs.
    commons.wikimedia.org/wiki/Special:FilePath/X.jpg
    -> upload.wikimedia.org/wikipedia/commons/thumb/...
    
    Since we can't resolve the redirect, we use the Special:FilePath
    with width parameter which returns the image directly.
    """
    if "Special:FilePath" in url:
        # Add width parameter to force direct image response
        if "?" not in url:
            url = url + "?width=200"
    return url


def _normalize(name: str) -> str:
    """Lowercase and strip for comparison."""
    return name.strip().lower()


def _abbrev_to_last(abbrev_name: str) -> str:
    """
    Convert abbreviated name to last name for matching.
    'V Kohli' -> 'kohli'
    'RG Sharma' -> 'sharma'
    'MS Dhoni' -> 'dhoni'
    """
    parts = abbrev_name.strip().split()
    if len(parts) >= 2:
        return parts[-1].lower()
    return abbrev_name.lower()


def _full_to_abbrev(full_name: str) -> str:
    """
    Convert full name to abbreviated format for reverse matching.
    'Virat Kohli' -> 'V Kohli'
    'Rohit Sharma' -> 'R Sharma' (won't match RG Sharma but helps)
    'Mahendra Singh Dhoni' -> 'MS Dhoni' (handles middle names)
    """
    parts = full_name.strip().split()
    if len(parts) == 1:
        return full_name
    if len(parts) == 2:
        return parts[0][0] + " " + parts[1]
    if len(parts) >= 3:
        # Take first letters of all parts except last, + last name
        initials = "".join(p[0] for p in parts[:-1])
        return initials + " " + parts[-1]
    return full_name


@lru_cache(maxsize=1)
def _load_image_map() -> dict:
    """
    Load CSV once and build multiple lookup indexes:
    1. exact full name  ->  url
    2. last name        ->  url  (for abbreviated name matching)
    3. abbreviated      ->  url  (converted from full name)
    """
    if not os.path.exists(_CSV_PATH):
        return {}
    try:
        df = pd.read_csv(_CSV_PATH)
        df.columns = [c.strip().lower() for c in df.columns]
        name_col = next(c for c in df.columns if "label" in c or "name" in c)
        url_col  = next(c for c in df.columns if "url" in c or "image" in c)

        exact    = {}   # full name -> url
        by_last  = {}   # last name -> url
        by_abbrev = {}  # abbreviated -> url

        for _, row in df.iterrows():
            name = str(row[name_col]).strip()
            url  = str(row[url_col]).strip()
            if not name or not url or not url.startswith("http"):
                continue

            exact[_normalize(name)] = url

            # Last name index
            last = name.strip().split()[-1].lower()
            if last not in by_last:  # first match wins
                by_last[last] = url

            # Abbreviated index
            abbrev = _normalize(_full_to_abbrev(name))
            if abbrev not in by_abbrev:
                by_abbrev[abbrev] = url

        return {
            "exact":    exact,
            "by_last":  by_last,
            "by_abbrev": by_abbrev,
            "raw":      [],   # kept for compatibility
        }
    except Exception as e:
        print(f"Image map load error: {e}")
        return {}


def get_player_image_url(player_name: str) -> str:
    """
    Smart matching with these strategies in order:
    1. Exact full name match         (Virat Kohli -> Virat Kohli)
    2. Exact abbreviated match       (V Kohli -> v kohli in abbrev index)
    3. Last name + first initial     (V Kohli -> find *Kohli with V* first name)
    4. Placeholder (never wrong photo)
    
    NOTE: Generic last name match removed — too many false positives
    (Singh, Sharma, Kumar etc. match wrong players)
    """
    if not player_name:
        return PLACEHOLDER_URL

    maps = _load_image_map()
    if not maps:
        return PLACEHOLDER_URL

    exact     = maps.get("exact", {})
    by_last   = maps.get("by_last", {})
    by_abbrev = maps.get("by_abbrev", {})
    raw_data  = maps.get("raw", [])

    norm = _normalize(player_name)

    # Strategy 1: exact match
    if norm in exact:
        return _fix_wikimedia_url(exact[norm])

    # Strategy 2: abbreviated match (V Kohli -> v kohli)
    if norm in by_abbrev:
        return _fix_wikimedia_url(by_abbrev[norm])

    # Strategy 3: first initial + last name match
    # e.g. "V Kohli" -> look for any full name starting with V and ending with Kohli
    parts = player_name.strip().split()
    if len(parts) >= 2:
        first_initials = parts[0].upper()   # "V" or "MS" or "RG"
        last_name      = parts[-1].lower()  # "kohli" or "dhoni" or "sharma"

        for full_name_norm, url in exact.items():
            full_parts = full_name_norm.split()
            if len(full_parts) < 2:
                continue
            full_last = full_parts[-1].lower()

            # Last name must match exactly
            if full_last != last_name:
                continue

            # First initials must match
            # "V Kohli" -> first_initials = "V"
            # "Virat Kohli" -> full_parts[0][0] = "V" ✓
            # "MS Dhoni" -> first_initials = "MS"
            # "Mahendra Singh Dhoni" -> initials of non-last = "MS" ✓
            full_initials = "".join(p[0].upper() for p in full_parts[:-1])
            if full_initials.startswith(first_initials) or first_initials.startswith(full_initials):
                return _fix_wikimedia_url(url)

    # Strategy 4: show placeholder rather than wrong photo
    return PLACEHOLDER_URL


def get_all_players_with_images() -> list:
    """Return list of player names that have images in the CSV."""
    maps = _load_image_map()
    return list(maps.get("exact", {}).keys())