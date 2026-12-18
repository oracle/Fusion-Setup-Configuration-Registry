#!/usr/bin/env python3
"""Verify the six Absence Redwood prerequisites from captured Site responses offline."""
from __future__ import annotations

import argparse
import json
import sys


ABSENCE_REDWOOD_PROFILES = frozenset({
    "ORA_ANC_AGREEMENTS_VBCS_UI_ENABLED",
    "ORA_ANC_CATEGORIES_VBCS_UI_ENABLED",
    "ORA_ANC_CERTIFICATIONS_VBCS_UI_ENABLED",
    "ORA_ANC_PLANS_VBCS_UI_ENABLED",
    "ORA_ANC_REASONS_VBCS_UI_ENABLED",
    "ORA_ANC_TYPES_VBCS_UI_ENABLED",
})


def verify_site_readiness(profile_code, definition, site_pages):
    """An exact definition and one completely retrieved SITE=Y establish readiness.

    Capability flags describe configurable levels, not the configured feature
    value. They remain separate prerequisites for profile-value mutations.
    """
    def result(outcome, reason, count=None, value=None):
        return {"outcome": outcome, "profileCode": profile_code if isinstance(profile_code, str) else None,
                "siteCount": count, "siteValue": value, "reason": reason}

    if not isinstance(profile_code, str) or not profile_code or profile_code != profile_code.strip():
        return result("unresolved", "An exact nonblank profile code is required.")
    if profile_code not in ABSENCE_REDWOOD_PROFILES:
        return result("unresolved", "Profile code is outside the six Absence Redwood prerequisites.")
    if not isinstance(definition, dict):
        return result("unresolved", "The exact profile definition is missing or malformed.")
    if "items" in definition:
        items = definition["items"]
        if (not isinstance(items, list) or len(items) != 1
                or type(definition.get("count")) is not int or definition["count"] != 1
                or definition.get("hasMore") is not False
                or type(definition.get("offset")) is not int or definition["offset"] != 0):
            return result("unresolved", "Profile definition retrieval must contain exactly one complete match.")
        definition = items[0]
    if not isinstance(definition, dict) or definition.get("ProfileOptionName") != profile_code:
        return result("unresolved", "The returned definition does not match the exact profile code.")
    if not isinstance(site_pages, list) or not site_pages:
        return result("unresolved", "A complete configured Site collection is required.")
    rows, offset = [], 0
    for index, page in enumerate(site_pages):
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            return result("unresolved", "Configured Site collection is malformed.")
        items, count = page["items"], page.get("count")
        if (type(count) is not int or count != len(items)
                or type(page.get("offset")) is not int or page["offset"] != offset
                or type(page.get("hasMore")) is not bool
                or any(not isinstance(row, dict) for row in items)):
            return result("unresolved", "Configured Site pagination is inconsistent or incomplete.")
        if "limit" in page and (type(page["limit"]) is not int or page["limit"] < max(1, count)):
            return result("unresolved", "Configured Site page limit is invalid.")
        if page["hasMore"] != (index < len(site_pages) - 1) or (page["hasMore"] and not count):
            return result("unresolved", "Configured Site pagination has not completed.")
        rows.extend(items)
        offset += count
    if len(rows) > 1 or any(row.get("LevelValue") != "SITE" for row in rows):
        return result("unresolved", "Expected at most one exact SITE item.")
    if not rows:
        return result("not_enabled", "No Site value is configured.", 0)
    if "ProfileOptionValue" not in rows[0] or not isinstance(rows[0]["ProfileOptionValue"], (str, type(None))):
        return result("unresolved", "Configured Site value is missing or malformed.")
    value = rows[0]["ProfileOptionValue"]
    return result("enabled" if value == "Y" else "not_enabled",
                  "Configured Site value is Y." if value == "Y" else "Configured Site value is not Y.", 1, value)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)
    try:
        request = json.load(sys.stdin)
        if not isinstance(request, dict):
            raise ValueError()
        result = verify_site_readiness(request.get("profileCode"), request.get("definition"), request.get("sitePages"))
    except (ValueError, TypeError):
        result = {"outcome": "unresolved", "reason": "Expected a JSON object with profileCode, definition and sitePages."}
    print(json.dumps(result))
    return 0 if result["outcome"] == "enabled" else 1


if __name__ == "__main__":
    raise SystemExit(main())
