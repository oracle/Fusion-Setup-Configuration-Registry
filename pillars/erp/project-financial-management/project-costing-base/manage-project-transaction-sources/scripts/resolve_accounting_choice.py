"""Resolve business meanings from acquired lookup pages; no transport or writes.

The caller owns the declared Core GET, destination, locale, freshness and finder
binding. These checks cannot establish that a response came from Fusion.
"""
from __future__ import annotations

LOOKUP_TYPE = "PJF_ACCT_IN_SRC_SYS"


class LookupResolutionError(ValueError):
    pass


def resolve_accounting_choice(pages, meaning):
    """Return one current Meaning -> LookupCode mapping, without static fallback."""
    if not isinstance(meaning, str) or not meaning.strip():
        raise LookupResolutionError("Supply the accounting choice's business meaning.")
    if not isinstance(pages, list) or not pages:
        raise LookupResolutionError("A complete destination lookup read is required.")
    rows = []
    next_offset = 0
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise LookupResolutionError("Malformed lookup response.")
        items = page["items"]
        if (type(page.get("offset")) is not int or page["offset"] != next_offset or
                type(page.get("count")) is not int or page["count"] != len(items) or
                type(page.get("hasMore")) is not bool or
                page["hasMore"] != (index < len(pages) - 1)):
            raise LookupResolutionError("Lookup pages are incomplete or out of sequence.")
        if page["hasMore"] and not items:
            raise LookupResolutionError("Lookup pagination made no progress.")
        rows.extend(items)
        next_offset += len(items)
    keys = set()
    applications = set()
    matches = []
    for row in rows:
        if not isinstance(row, dict) or row.get("LookupType") != LOOKUP_TYPE:
            raise LookupResolutionError("Unexpected accounting lookup type.")
        for field in ("ApplicationCode", "LookupCode", "Meaning"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip() or any(
                    ord(char) < 32 for char in value):
                raise LookupResolutionError("Missing or malformed lookup identity or meaning.")
        key = (row["ApplicationCode"], row["LookupCode"])
        if key in keys:
            raise LookupResolutionError("Duplicate accounting lookup identity.")
        keys.add(key)
        applications.add(row["ApplicationCode"])
        if row["Meaning"].strip().casefold() == meaning.strip().casefold():
            matches.append(row)
    if len(applications) > 1:
        raise LookupResolutionError("Lookup application identity is ambiguous.")
    if len(matches) != 1:
        raise LookupResolutionError("Business meaning has no unique current lookup match.")
    row = matches[0]
    return {
        "lookup_type": LOOKUP_TYPE,
        "application_code": row["ApplicationCode"],
        "business_meaning": row["Meaning"],
        "native_field": "ImportCostAccFlag",
        "native_value": row["LookupCode"],
    }
