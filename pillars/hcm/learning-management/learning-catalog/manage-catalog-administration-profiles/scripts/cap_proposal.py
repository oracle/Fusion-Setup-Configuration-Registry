"""Pure CAP proposal/revision model. It is NOT a Fusion payload or load approval."""
from __future__ import annotations

from copy import deepcopy
import argparse
import hashlib
import json
import sys
import uuid
import cap_visibility
import cap_contributors

ROW_FIELDS = {"content_group", "name", "description", "visibility", "ownership",
              "contributors", "central_override", "intent", "broad_general", "source"}
INTENTS = {"create", "reuse", "update", "activate", "deactivate", "delete",
           "contributors", "content-defaults", "certificates", "reconcile"}
LIMITS = {"name": 250, "description": 4000}


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def normalize_row(supplied, row_id=None):
    if not isinstance(supplied, dict) or set(supplied) - ROW_FIELDS:
        raise ValueError("Unknown proposal field; this is not a REST payload")
    if not isinstance(supplied.get("source"), str) or not supplied["source"].strip():
        raise ValueError("A chat/file/page/sheet/row provenance reference is required")
    if not isinstance(supplied.get("content_group"), str) or not supplied["content_group"].strip():
        raise ValueError("Ask for ownership/content boundaries before inventing groups")
    row = {key: deepcopy(supplied.get(key)) for key in ROW_FIELDS}
    for field in ("content_group", "name", "description", "ownership", "central_override"):
        value = row[field]
        if value is not None and (not isinstance(value, str) or not value.strip() or "\x00" in value):
            raise ValueError("Proposal text must be nonempty text or unknown")
        if value is not None and len(value) > LIMITS.get(field, 4000):
            raise ValueError("Proposal field exceeds its limit; do not truncate")
    if row["visibility"] is not None:
        row["visibility"] = cap_visibility.normalize(row["visibility"])
    if row["intent"] is None:
        row["intent"] = "create"
    if row["intent"] not in INTENTS:
        raise ValueError("Unknown proposed operation")
    visibility_defaulted = row['visibility'] is None and row['intent'] == 'create'
    if visibility_defaulted:
        row['visibility'] = 'ORA_EVERYONE'
    if row["broad_general"] is None:
        row["broad_general"] = False
    if type(row["broad_general"]) is not bool:
        raise ValueError("Broad general ownership must be explicitly true or false")
    contributors = row["contributors"]
    if contributors is not None:
        allowed = {"method", "input_ref", "sha256", "requested_count"}
        if not isinstance(contributors, dict) or set(contributors) - allowed:
            raise ValueError("Use sanitized contributor reference/counts, not a roster or asserted grants")
        if contributors.get("method") not in {"individual", "personNumber", "email", "mixed", "none"}:
            raise ValueError("Unknown contributor intake method")
        if contributors["method"] != "none" and (not isinstance(contributors.get("input_ref"), str) or not contributors["input_ref"].strip()):
            raise ValueError("A protected contributor-input reference is required")
        count = contributors.get("requested_count")
        if count is not None and (type(count) is not int or count < 0):
            raise ValueError("Requested count must be a nonnegative integer or unknown")
        if contributors["method"] == "none" and count not in (None, 0):
            raise ValueError("No contributors conflicts with a nonzero requested count")
        if "sha256" in contributors:
            value = contributors["sha256"]
            if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
                raise ValueError("Invalid protected input hash")
    provenance = {key: {"kind": "user-specified" if row[key] is not None else "unknown",
                        "source": supplied["source"]} for key in ROW_FIELDS - {"source"}}
    if supplied.get("visibility") is not None:
        provenance["visibility"]["input"] = supplied["visibility"]
    if visibility_defaulted:
        provenance['visibility']['kind'] = 'assistant-proposed'
    if row["name"] is None:
        row["name"] = row["content_group"] + " Catalog"
        if len(row["name"]) > LIMITS["name"]:
            raise ValueError("Generated name exceeds250 characters; request a shorter name")
        provenance["name"]["kind"] = "assistant-proposed"
    if "intent" not in supplied or supplied["intent"] is None:
        provenance["intent"]["kind"] = "assistant-proposed"
    if "broad_general" not in supplied or supplied["broad_general"] is None:
        provenance["broad_general"]["kind"] = "assistant-proposed"
    if row["description"] is None:
        row["description"] = "Catalog administration for " + row["content_group"] + "."
        if len(row["description"]) > LIMITS["description"]:
            raise ValueError("Generated description needs a shorter reviewed content-group label")
        provenance["description"]["kind"] = "assistant-proposed"
    row.update(row_id=row_id or "cap-row-" + str(uuid.uuid4()), provenance=provenance)
    # Ownership and contributors are business context, not mandatory root-create
    # inputs. Unspecified update values remain unchanged, never defaulted.
    row["missing_fields"] = []
    row["resolved_contributor_count"] = None
    row["baseline_status"] = "not_checked"
    return row


def draft(rows, *, proposal_id=None):
    if not isinstance(rows, list) or not rows or len(rows) > 100:
        raise ValueError("Provide one to 100 known content groups; do not invent structure")
    normalized = [normalize_row(row) for row in rows]
    names = [row["name"] for row in normalized if row["name"] is not None]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate exact proposal names need explicit reconciliation")
    return {"schema_version": "1.0", "proposal_id": proposal_id or "cap-proposal-" + str(uuid.uuid4()),
            "revision": 1, "rows": normalized, "previous_sha256": None, "changes": [],
            "approval": None, "write_eligible": False, "status": "draft",
            "next_step": "Review the proposed values and disclosed defaults. Contributors are optional for profile-only creation.",
            "reply_example": "Keep these profiles; leave contributors empty for now."}


def revise(proposal, changes):
    """Return a new version, preserving the old object and stable untouched rows."""
    if not isinstance(changes, list) or not changes:
        raise ValueError("A nonempty explicit proposal change set is required")
    result = deepcopy(proposal)
    result["revision"] += 1
    result["previous_sha256"] = digest(proposal)
    result["approval"] = None
    result["write_eligible"] = False
    result["status"] = "draft"
    result["changes"] = []
    for change in changes:
        if not isinstance(change, dict) or set(change) - {"action", "row_id", "values"}:
            raise ValueError("Invalid proposal revision")
        action, row_id = change.get("action"), change.get("row_id")
        if action == "add":
            if row_id is not None:
                raise ValueError("New row identities are generated locally")
            row = normalize_row(change.get("values"))
            result["rows"].append(row)
            result["changes"].append({"action": "add_proposal_row", "row_id": row["row_id"], "after": deepcopy(row)})
            continue
        matches = [row for row in result["rows"] if row["row_id"] == row_id]
        if len(matches) != 1 or action not in {"edit", "remove"}:
            raise ValueError("Select exactly one existing proposal row and an edit/remove action")
        old = matches[0]
        index = result["rows"].index(old)
        if action == "remove":
            if "values" in change:
                raise ValueError("Removal takes no values and never deletes a Fusion CAP")
            result["rows"].pop(index)
            result["changes"].append({"action": "remove_proposal_row", "row_id": row_id, "before": old})
        else:
            values = change.get("values")
            if not isinstance(values, dict) or not values or "source" not in values:
                raise ValueError("Edits require changed values and their provenance")
            new = normalize_row({**{key: old[key] for key in ROW_FIELDS}, **values}, row_id)
            for key in ROW_FIELDS - set(values) - {"source"}:
                new["provenance"][key] = deepcopy(old["provenance"][key])
            if "contributors" not in values:
                new["resolved_contributor_count"] = old.get("resolved_contributor_count")
                if "contributor_validation" in old:
                    new["contributor_validation"] = deepcopy(old["contributor_validation"])
            result["rows"][index] = new
            result["changes"].append({"action": "edit_proposal_row", "row_id": row_id,
                                      "before": old, "after": deepcopy(new)})
    names = [row["name"] for row in result["rows"] if row["name"] is not None]
    if len(names) != len(set(names)) or len(result["rows"]) > 100:
        raise ValueError("Revision duplicates a name or exceeds the local row budget")
    return result


def baseline_candidates(row, baseline):
    """Compare accessible root evidence only; no business-scope or membership guess."""
    if not isinstance(baseline, dict) or baseline.get("pagination_completed") is not True:
        return {"status": "baseline_not_verified", "candidates": [], "absence_proven": False}
    items = baseline.get("items")
    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
        raise ValueError("Invalid baseline collection")
    candidates = []
    for item in items:
        if not ((row["name"] is not None and item.get("name") == row["name"]) or
                (row["broad_general"] and item.get("isSystemDefault") == "Y")):
            continue
        differences = [key for key in ("name", "description", "visibility")
                       if row[key] is not None and item.get(key) != row[key]]
        status = item.get("status")
        candidates.append({"profile_number": item.get("learningCatalogProfileNumber"),
                           "system_default": item.get("isSystemDefault"),
                           "root_differences": differences,
                           "recommendation": "review_reuse" if status == "ORA_ACTIVE" else
                                             "review_activation" if status == "ORA_INACTIVE" else "ineligible_or_unknown",
                           "verification_needed": ["ownership/content scope", "effective contributors and access"],
                           "delete_allowed": False, "write_eligible": False})
    return {"status": "selection_required" if len(candidates) > 1 else
                      "review_candidate" if candidates else "no_accessible_candidate",
            "candidates": candidates, "absence_proven": False,
            "limitation": "Accessible root snapshot only; current business/access suitability is not established."}


def attach_contributors(proposal, row_id, parsed, resolutions, *, source, input_ref):
    """Revise with count-only evidence; raw roster/resolutions stay ephemeral.

    Resolutions must come from the separately verified people capability. This
    helper checks accounting, not authentication, privilege or live membership.
    """
    matches = [row for row in proposal["rows"] if row["row_id"] == row_id]
    if len(matches) != 1:
        raise ValueError("Select one proposal row for this contributor list")
    summary = cap_contributors.summarize(parsed)
    if summary.get("status") != "syntax_valid":
        raise ValueError("Correct invalid/empty contributor input before attaching it")
    counts = cap_contributors.resolution_counts(parsed, resolutions)
    revised = revise(proposal, [{"action": "edit", "row_id": row_id, "values": {
        "contributors": {"method": parsed["kind"], "input_ref": input_ref,
                         "sha256": summary["source_sha256"],
                         "requested_count": summary["unique_identifiers"]},
        "source": source}}])
    row = next(row for row in revised["rows"] if row["row_id"] == row_id)
    row["resolved_contributor_count"] = counts["resolved_unique_people"]
    row["contributor_validation"] = {"intake": summary, "resolution": counts}
    revised["changes"][0]["after"] = deepcopy(row)
    revised["next_step"] = ("Review the contributor counts and revised proposal."
                            if counts["complete"] else
                            "Resolve the unmatched, ambiguous or unverified contributor entries.")
    revised["reply_example"] = "Keep this proposal, or tell me which profile or contributor list to change."
    return revised


def default_recommendation(row, baseline, *, prefer_new=False):
    """Review advice only. Visibility alone never implies broad management."""
    if type(prefer_new) is not bool:
        raise ValueError("The new-profile preference must be explicit")
    if prefer_new:
        return {"action": "review_new_profile", "reason": "User chose a separate profile.",
                "write_eligible": False}
    if not row["broad_general"] or row["visibility"] != "ORA_EVERYONE":
        return {"action": "preserve_ownership", "reason": "Broad viewing and management are not both established.",
                "write_eligible": False}
    reviewed = baseline_candidates(row, baseline)
    if reviewed["status"] == "baseline_not_verified":
        return {"action": "verify_default", "reason": "The accessible baseline is incomplete.",
                "write_eligible": False}
    defaults = [item for item in reviewed["candidates"] if item["system_default"] == "Y"]
    if len(defaults) != 1:
        return {"action": "verify_default", "reason": "No unique accessible system default was established.",
                "write_eligible": False}
    item = defaults[0]
    action = {"review_reuse": "propose_default_reuse",
              "review_activation": "propose_default_activation"}.get(item["recommendation"], "verify_default")
    return {"action": action, "profile_number": item["profile_number"],
            "verification_needed": item["verification_needed"], "write_eligible": False}


def response(proposal, baseline=None, *, prefer_new_rows=(), security_request=None, now=None):
    """Customer-facing projection, separate from engineering diagnostics."""
    if (not isinstance(prefer_new_rows, (list, tuple)) or
            any(value not in {row["row_id"] for row in proposal["rows"]} for value in prefer_new_rows)):
        raise ValueError("Select existing proposal rows for an explicit new-profile choice")
    rows = presentation_rows(proposal)
    needs_resolution = False
    for source, shown in zip(proposal["rows"], rows):
        if source["broad_general"]:
            shown["who_manages"] = source["ownership"] or "All catalog managers"
            shown["missing_fields"] = [field for field in shown["missing_fields"]
                                       if field not in {"contributors", "ownership"}]
        validation = source.get("contributor_validation")
        if validation:
            intake, resolution = validation["intake"], validation["resolution"]
            shown["contributor_summary"] = {
                "submitted": intake["raw_rows"], "duplicate_entries": intake["duplicate_rows"],
                "alias_duplicates": resolution["alias_duplicate_identifiers"],
                "unmatched": resolution["unresolved_identifiers"],
                "ambiguous": resolution["ambiguous_identifiers"],
                "not_checked": resolution["unverified_identifiers"]}
            needs_resolution = needs_resolution or not resolution["complete"]
    for index, shown in enumerate(rows, 1):
        shown["row"] = index
        for internal in ("row_id", "visibility_code", "visibility_input", "contributor_validation"):
            shown.pop(internal, None)
    if baseline is not None:
        for source, shown in zip(proposal["rows"], rows):
            review = baseline_candidates(source, baseline)
            shown["existing_new"] = review["status"]
            shown["default_recommendation"] = default_recommendation(source, baseline, prefer_new=source["row_id"] in prefer_new_rows)
    result = {"proposal_id": proposal["proposal_id"], "revision": proposal["revision"],
            "profiles": rows, "security_choices": [
                {"choice": "cap_only", "meaning": "Configure CAPs without assigning security roles."},
                {"choice": "cap_and_security", "meaning": "Also request missing access through the supported security workflow.",
                 "status": "handoff_required", "reason": "Assess missing access, then use Common Bulk User Role Provisioning with its own validation and exact import approval."}],
            "next_step": ("Resolve the unmatched, ambiguous or unchecked entries for contributor setup, or defer that stage and continue root-only creation with the reviewed visibility."
                          if needs_resolution else
                          "Review the default-profile recommendation and visibility; a finite contributor roster is not required for all catalog managers."
                          if proposal["rows"] and all(row["broad_general"] for row in proposal["rows"]) else
                          "Review the proposed names, descriptions and visibility. No contributors will be added unless requested. "
                          "Prepare the exact load once technical readiness passes; retain existing authorization for an unchanged action."),
            "reply_example": "Keep these profiles; change row 1 visibility to Everyone.",
            "write_eligible": False}
    if security_request is not None:
        import cap_security_plan
        if (not isinstance(security_request, dict)
                or security_request.get("proposal_id") != proposal["proposal_id"]
                or security_request.get("revision") != proposal["revision"]):
            raise ValueError("Security assessment must match the current proposal revision")
        plan = cap_security_plan.assess(security_request, now=now)
        scopes = {row["row_id"] for row in proposal["rows"]}
        if set(plan["scope_refs"]) != scopes or any(set(row["scope_refs"]) - scopes for row in plan["accounts"]):
            raise ValueError("Security assessment contains unrelated proposal scopes")
        result["security_plan"] = plan
        result["security_choices"][1]["assessment_status"] = plan["status"]
        result["security_choices"][1]["counts"] = plan["counts"]
    return result


def presentation_rows(proposal):
    """Business-facing projection; counts explicitly say requested, not verified."""
    return [{"row_id": row["row_id"], "content_group": row["content_group"],
             "name": row["name"], "description": row["description"],
             "who_manages": row["ownership"] or "Not specified; membership does not grant functional privileges",
             "who_views": cap_visibility.LABELS.get(row["visibility"], "Unchanged"),
             "visibility_defaulted": row['intent'] == 'create' and row['provenance']['visibility']['kind'] == 'assistant-proposed',
             "visibility_code": row["visibility"],
             "visibility_input": row["provenance"]["visibility"].get("input", row["visibility"]),
             "access_note": cap_visibility.ACCESS_NOTE,
             "contributor_count": {"requested": (row["contributors"] or {}).get("requested_count"),
                                   "resolved": row["resolved_contributor_count"], "effective": None},
             "existing_new": "Not verified; baseline not checked",
             "proposed_action": row["intent"], "central_override": row["central_override"] or "Not specified",
             "duty_role_needed": "Learning Catalog Management Duty",
             "central_override_duty": ("Learning Catalog All Items Management Duty"
                                       if row["central_override"] else None),
             "contributor_validation": row.get("contributor_validation"),
             "warnings": ([cap_visibility.contributor_free_warning(row["visibility"])]
                          if row["intent"] == "create" else []),
             "missing_fields": row["missing_fields"]} for row in proposal["rows"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("draft", "revise", "present", "respond", "contributors"))
    args = parser.parse_args()
    try:
        payload = json.load(sys.stdin)
        if args.action == "draft":
            result = draft(payload["rows"])
        elif args.action == "revise":
            result = revise(payload["proposal"], payload["changes"])
        elif args.action == "respond":
            result = response(payload["proposal"], payload.get("baseline"), prefer_new_rows=payload.get("prefer_new_rows", []))
        elif args.action == "contributors":
            if not isinstance(payload.get("text"), str):
                raise ValueError("Contributor text must be a readable string")
            parsed = cap_contributors.parse_text(payload["text"].encode("utf-8"), payload["kind"])
            result = attach_contributors(payload["proposal"], payload["row_id"],
                                         parsed, payload["resolutions"],
                                         source=payload["source"], input_ref=payload["input_ref"])
        else:
            result = presentation_rows(payload["proposal"])
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (KeyError, TypeError, ValueError):
        # Never echo contributor/source contents or untrusted exception text.
        print(json.dumps({"status": "invalid_input", "write_eligible": False,
                          "next_step": "Check the local proposal contract and supply missing content-group/provenance fields.",
                          "reply_example": "Our named content groups are Engineering and shared learning."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
