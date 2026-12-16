"""
Output normalization for poster JSON.

Constraints worth knowing:
- License normalization NEVER fuzzy-matches across version numbers
  ("CC-BY-4.0" and "CC-BY-4.1" stay distinct, even if 4.1 is a typo).
- Subject normalization is cosmetic only — no canonicalization to MeSH,
  LCSH, or other vocabularies.
"""
import re
import unicodedata
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# License normalization
# ---------------------------------------------------------------------------

# The license tables and matching moved to the shared policy in fairly.licenses
# (PyPI fair-ly-accurate), so there is one copy of it.
from fairly.licenses import normalize_rights_entry, normalize_rights_list  # noqa: E402,F401


# ---------------------------------------------------------------------------
# Subject normalization
# ---------------------------------------------------------------------------


def normalize_subject_value(s: str) -> str:
    if not isinstance(s, str):
        return s
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def normalize_subjects(subjects: list) -> list:
    """Cleanup + dedupe (case-insensitive, keep first occurrence's casing)."""
    if not isinstance(subjects, list):
        return subjects
    seen = set()
    out = []
    for item in subjects:
        if isinstance(item, dict):
            val = normalize_subject_value(item.get("subject", ""))
            if not val:
                continue
            key = val.lower()
            if key in seen:
                continue
            seen.add(key)
            new_item = dict(item)
            new_item["subject"] = val
            out.append(new_item)
        elif isinstance(item, str):
            val = normalize_subject_value(item)
            if not val:
                continue
            key = val.lower()
            if key in seen:
                continue
            seen.add(key)
            out.append(val)
        else:
            out.append(item)
    return out
