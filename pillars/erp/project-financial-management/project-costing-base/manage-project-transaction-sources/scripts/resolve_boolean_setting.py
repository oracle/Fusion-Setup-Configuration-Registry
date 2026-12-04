"""Map explicit business meanings through acquired YES_NO lookup pages.

The caller owns destination, language, active-date finder and freshness binding.
This helper does not fetch data, apply defaults or evaluate business eligibility.
For the two qualified optional unchecked controls, a resolved N serializes as a
blank native cell; the resolved code and business meaning remain in the result.
"""
from __future__ import annotations

SUPPORTED_FIELDS = {
    "PJF_TXN_DOC.csv": frozenset({
        "CostedFlag", "AllowBurdenFlag", "AllowDuplicateRefFlag",
        "AllowEmpOrgOverrideFlag", "CostAccJournalFlag", "AdjustAccJournalFlag",
        "CommitmentFlag", "RevalidateFlag", "ExpBatchApprovalFlag",
        "AllowInactiveSuspAssgnFlag", "PurgeableFlag", "TiebackToSource",
    }),
    "PJF_TXN_DOC_ENTRY.csv": frozenset({
        "AllowAdjustmentsFlag", "AllowReversalFlag", "ModifyInterfaceFlag", "CcProcessFlag",
    }),
}


class BooleanResolutionError(ValueError):
    pass


BLANK_WHEN_UNCHECKED = frozenset({
    ("PJF_TXN_DOC.csv", "CommitmentFlag"),
    ("PJF_TXN_DOC_ENTRY.csv", "ModifyInterfaceFlag"),
})


def resolve_boolean_setting(pages, member, field, meaning):
    """Resolve the current meaning, then apply the field-specific native encoding."""
    if (not isinstance(member, str) or not isinstance(field, str) or
            field not in SUPPORTED_FIELDS.get(member, ())):
        raise BooleanResolutionError("Unsupported native member and Boolean setting field.")
    if not isinstance(meaning, str) or not meaning.strip() or any(
            ord(char) < 32 for char in meaning):
        raise BooleanResolutionError("Supply an explicit business meaning; omission has no default.")
    if not isinstance(pages, list) or not pages:
        raise BooleanResolutionError("A complete destination YES_NO read is required.")
    rows = []
    next_offset = 0
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise BooleanResolutionError("Malformed YES_NO lookup response.")
        items = page["items"]
        if (type(page.get("offset")) is not int or page["offset"] != next_offset or
                type(page.get("count")) is not int or page["count"] != len(items) or
                type(page.get("hasMore")) is not bool or
                page["hasMore"] != (index < len(pages) - 1)):
            raise BooleanResolutionError("YES_NO pages are incomplete or out of sequence.")
        if page["hasMore"] and not items:
            raise BooleanResolutionError("YES_NO pagination made no progress.")
        rows.extend(items)
        next_offset += len(items)
    codes = set()
    matches = []
    for row in rows:
        if not isinstance(row, dict) or row.get("LookupType") != "YES_NO":
            raise BooleanResolutionError("Unexpected Boolean lookup type.")
        for key in ("ApplicationCode", "LookupCode", "Meaning"):
            value = row.get(key)
            if not isinstance(value, str) or not value.strip() or any(
                    ord(char) < 32 for char in value):
                raise BooleanResolutionError("Missing or malformed YES_NO identity or meaning.")
        code = row["LookupCode"]
        if row["ApplicationCode"] != "FND":
            raise BooleanResolutionError("YES_NO requires the declared FND application identity.")
        if code not in {"Y", "N"}:
            raise BooleanResolutionError("Unsupported native Boolean code in YES_NO response.")
        if code in codes:
            raise BooleanResolutionError("Duplicate YES_NO code.")
        codes.add(code)
        if row["Meaning"].strip().casefold() == meaning.strip().casefold():
            matches.append(row)
    if len(matches) != 1:
        raise BooleanResolutionError("Business meaning has no unique current YES_NO match.")
    row = matches[0]
    blank = row["LookupCode"] == "N" and (member, field) in BLANK_WHEN_UNCHECKED
    return {"lookup_type": "YES_NO", "application_code": row["ApplicationCode"],
            "business_meaning": row["Meaning"], "native_member": member,
            "native_field": field, "lookup_code": row["LookupCode"],
            "native_value": "" if blank else row["LookupCode"],
            "serialization": "blank_for_unchecked" if blank else "lookup_code"}
