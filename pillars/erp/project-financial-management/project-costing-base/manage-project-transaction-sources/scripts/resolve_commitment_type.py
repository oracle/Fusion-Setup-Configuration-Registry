"""Resolve commitment meanings from acquired lookup pages; no transport or writes.

The caller owns authoritative lookup acquisition, destination, language,
freshness, active-date filtering and the FSM field binding. A successful mapping
does not establish business eligibility or grant import approval.
"""
from __future__ import annotations

LOOKUP_TYPE = "PJC_CMT_LINE_TYPE"


class LookupResolutionError(ValueError):
    pass


def resolve_commitment_type(pages, meaning):
    """Map one explicit business meaning to its current code; never default."""
    if (not isinstance(meaning, str) or not meaning.strip() or
            any(ord(char) < 32 for char in meaning)):
        raise LookupResolutionError("Supply the commitment type's business meaning.")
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
            raise LookupResolutionError("Unexpected commitment lookup type.")
        for field in ("ApplicationCode", "LookupCode", "Meaning"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip() or any(
                    ord(char) < 32 for char in value):
                raise LookupResolutionError("Missing or malformed lookup identity or meaning.")
        key = (row["ApplicationCode"], row["LookupCode"])
        if key in keys:
            raise LookupResolutionError("Duplicate commitment lookup identity.")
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
        "native_field": "CommitmentType",
        "native_value": row["LookupCode"],
    }
