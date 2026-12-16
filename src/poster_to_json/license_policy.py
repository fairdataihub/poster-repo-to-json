#!/usr/bin/env python3
"""License policy for the posters.science corpus.

The policy itself (allowed / blocked ids, license-string normalization, the
classifier) lives in one place, ``fairly.licenses`` (PyPI ``fair-ly-accurate``),
shared with poster2json and envision-discovery. This module only adds what is
specific to posters: which extracted fields count as derivative content, and
stripping them when the license does not allow redistribution.

`enforce_license` is wired into MetadataMerger.merge so enforcement is a DEFAULT step of
the pipeline, not a separate manual pass. See docs/LICENSE_POLICY.md.
"""
from fairly.licenses import ALLOWED as ALLOWED_LICENSES  # noqa: F401
from fairly.licenses import BLOCKED as BLOCKED_LICENSES  # noqa: F401
from fairly.licenses import classify, normalize as normalize_license  # noqa: F401
from fairly.licenses import license_from_uri as _license_from_uri  # noqa: F401


def classify_license(rights_list) -> str:
    """Classify a rightsList as 'allowed', 'blocked', or 'unknown' (see
    ``fairly.licenses.classify``). Any allowed entry wins (dual licensing); empty is
    'blocked'; nothing recognized is 'unknown', which enforcement treats as blocked."""
    return classify(rights_list)


# Fields added by poster2json extraction (derived from poster content), stripped when the
# license blocks derivative redistribution.
EXTRACTED_CONTENT_FIELDS = ["content", "imageCaptions", "tableCaptions", "researchField", "domain"]


def strip_extracted_content(data: dict) -> dict:
    """Return a copy of a merged JSON with poster2json-derived content removed.

    Keeps repository metadata (identifiers, creators, titles, dates, publisher, rightsList,
    fundingReferences, and the deposit Abstract) but removes extracted content
    (sections/captions/researchField/domain) and the LLM-generated 'Other' description that
    constitute a derivative work. Sets _license_blocked.
    """
    result = dict(data)
    for field in EXTRACTED_CONTENT_FIELDS:
        result.pop(field, None)
    descs = result.get("descriptions")
    if isinstance(descs, list):
        kept = [d for d in descs if isinstance(d, dict) and d.get("descriptionType") == "Abstract"]
        if kept:
            result["descriptions"] = kept
        else:
            result.pop("descriptions", None)
    else:
        result.pop("descriptions", None)
    result["_license_blocked"] = True
    return result


def enforce_license(record: dict) -> bool:
    """Enforce the license policy on a merged record IN PLACE.

    If the license is not allowed (blocked or unknown/unlisted -> default-deny), strip the
    poster-derived content and set _license_blocked. No-op for allowed or already-stripped
    records. Returns True if the record was stripped. This is the default pipeline step
    (wired into MetadataMerger.merge)."""
    if record.get("_license_blocked"):
        return False
    if classify_license(record.get("rightsList")) == "allowed":
        return False
    stripped = strip_extracted_content(record)
    record.clear()
    record.update(stripped)
    return True
