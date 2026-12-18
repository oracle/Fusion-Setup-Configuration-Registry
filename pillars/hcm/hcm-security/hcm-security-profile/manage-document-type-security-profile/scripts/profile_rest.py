#!/usr/bin/env python3
"""Retired direct REST CLI; use core.data-loader FSM import instead.

Only pure formatting of already captured profile data remains available.
"""
from __future__ import annotations

import copy
import html
import json
import re
import sys
from typing import Any

def normalize_document_scope(row: dict) -> dict:
    """Use one representation for the observed global document-type scope."""
    result = copy.deepcopy(row)
    if result.get("LegislationCode") in (None, "") and result.get("CountryName") in (None, "", "All Countries"):
        result["CountryName"] = None
        result["LegislationCode"] = None
    return result


def _markdown_cell(value: Any) -> str:
    text = html.escape(" ".join(str(value).split()), quote=False)
    return re.sub(r"([\\`*_\[\]|])", r"\\\1", text)


def _display_boolean(value: Any) -> str:
    return "Yes" if value is True else "No" if value is False else "Unavailable"


def render_profile_read(definition: dict, environment: str) -> str:
    """Render the allowlisted read response without inferring missing settings."""
    fields = definition["fields"]
    settings = [
        ("Environment", environment),
        ("Profile", fields["Name"]),
        ("Enabled", _display_boolean(fields.get("EnabledFlag"))),
    ]
    if fields.get("ViewAllFlag") is True:
        settings.append(("View All", "Yes"))
    settings.append(("Rule", {"I": "Include", "E": "Exclude"}.get(fields.get("IncludeExclude"), "Unavailable")))
    lines = ["| Setting | Value |", "|---|---|"]
    lines.extend(f"| {label} | {_markdown_cell(value)} |" for label, value in settings)
    selections = definition["selections"]
    lines.extend(["", f"**Document types ({len(selections)})**", ""])
    if selections:
        lines.extend(["| Document type | Country |", "|---|---|"])
        for selection in selections:
            row = normalize_document_scope(selection["fields"])
            country = row.get("CountryName") or ("All Countries" if not row.get("LegislationCode") else "Unavailable")
            values = (row["DocumentType"], country)
            lines.append("| " + " | ".join(_markdown_cell(value) for value in values) + " |")
    else:
        lines.append("No document types selected.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args in (["--help"], ["-h"]):
        print(__doc__)
        return 0
    print(json.dumps({
        "status": "blocked", "submitted": False,
        "failure_class": "catalog_or_metadata_mismatch",
        "message": "Direct REST operations are retired for this skill.",
        "recommended_action": "Use shared FSM package acquisition and local parsing for current reads; use core.data-loader FSM sessions for supported changes."
    }))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
