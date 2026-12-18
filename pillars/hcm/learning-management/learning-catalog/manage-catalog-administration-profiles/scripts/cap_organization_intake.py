"""Normalize organization evidence from an authorized shared read; no network.

This is a proposal adapter, not an organization resolver or proof of tenant-wide
coverage. Only customer-scoped, complete evidence can generate all-group rows.
"""
from __future__ import annotations

import argparse
import json
import sys
import cap_proposal
from cap_change_plan import _target

KINDS = {"country", "department", "business_unit", "legal_employer"}


def propose(evidence, *, environment, confirmed_host, source):
    target = _target(environment, confirmed_host)
    if not isinstance(evidence, dict) or evidence.get("kind") not in KINDS:
        raise ValueError("Select a supported organizational boundary")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("An attributable shared-read source is required")
    if evidence.get("target") != target:
        raise ValueError("Organization evidence does not match the selected target")
    if (evidence.get("scope") != "customer_operating_entities"
            or evidence.get("pagination_completed") is not True
            or evidence.get("errors")
            or not isinstance(evidence.get("scope_evidence"), str)
            or not evidence["scope_evidence"].strip()):
        raise ValueError("A generic LOV or partial list cannot establish operating entities")
    items = evidence.get("items")
    if not isinstance(items, list) or not items or len(items) > 100:
        raise ValueError("No usable entities or more than100; select an explicit subset")
    rows, ids, labels = [], set(), set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Malformed organizational evidence")
        identity, label = item.get("id"), item.get("name")
        if any(not isinstance(value, str) or not value.strip() or
               any(ord(char) < 32 for char in value) for value in (identity, label)):
            raise ValueError("Entities require stable text identities and names")
        if identity in ids or label in labels:
            raise ValueError("Duplicate identities or ambiguous entity names need reconciliation")
        if item.get("active") is not True:
            raise ValueError("Inactive or unverified entities need explicit scope review")
        ids.add(identity)
        labels.add(label)
        rows.append({"content_group": label + " learning",
                     "source": source + " / " + evidence["kind"] + ":" + identity})
    result = cap_proposal.draft(rows)
    result["next_step"] = ("Review these organization-based content groups and supply who manages "
                           "each group, who may view it, and any shared-content requirement.")
    result["reply_example"] = "Keep these groups; each local team manages its own content, visible to all catalog managers."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        payload = json.load(sys.stdin)
        result = propose(payload["evidence"], environment=payload["environment"],
                         confirmed_host=payload["confirmed_host"], source=payload["source"])
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, TypeError, KeyError):
        print(json.dumps({"status": "needs_organization_evidence", "write_eligible": False,
                          "next_step": "Use a complete customer-scoped shared lookup or provide the intended groups."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
