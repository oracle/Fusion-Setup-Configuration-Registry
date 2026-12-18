"""Resolve JLR header labels from normalized live evidence or packaged seeds.

Read-only, standard library, Python 3.6+. No network, auth, SQL or source-tree
access. The caller owns live discovery, scope/completeness evidence, immutable
field checks, final-state design rules and Data Loader approval.
"""
import json
from datetime import date, datetime
from pathlib import Path
import re
import sys


CATALOG = Path(__file__).resolve().parents[1] / "assets/jlr-lookup-catalog.json"


def normalized(value):
    return " ".join(value.split()).casefold()


def label_key(value, field=None, language="en"):
    """Interpret complete merge-choice phrases; keep other labels exact."""
    text = normalized(value)
    if field != "MergeDuplicateCode" or language not in ("en", "en-US", "US"):
        return text
    choice = re.fullmatch(
        r"(?:(?:merge|merging) )?(no|all|debit or credit)"
        r"(?: (?:matching )?lines?)?", text)
    if choice is None:
        choice = re.fullmatch(
            r"(?:set )?merge matching lines(?: *[:=] *| to )"
            r"(no|all|debit or credit)", text)
    if choice is not None:
        return choice.group(1)
    if re.fullmatch(r"(?:do not|don't) merge(?: matching)? lines?", text):
        return "no"
    return text


def blocked(reason):
    return {"status": "blocked", "reason": reason}


def active(row, today):
    if row["enabled"] not in (True, False):
        raise ValueError("enabled must be a Boolean")
    start = row.get("start_date")
    end = row.get("end_date")
    for value in (start, end):
        if value is not None and (not isinstance(value, str) or len(value) != 10):
            raise ValueError("active dates must be YYYY-MM-DD or null")
    start = datetime.strptime(start, "%Y-%m-%d").date() if start else None
    end = datetime.strptime(end, "%Y-%m-%d").date() if end else None
    return row["enabled"] and (start is None or start <= today) and (end is None or today <= end)


def check_rows(rows):
    if not isinstance(rows, list):
        raise ValueError("lookup rows must be a list")
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("invalid lookup row")
        for key in ("code", "meaning"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError("lookup row needs code and meaning")
        if type(row.get("enabled")) is not bool:
            raise ValueError("lookup row needs explicit Boolean enablement")
        if "start_date" not in row or "end_date" not in row:
            raise ValueError("lookup row needs explicit active-date evidence")
        active(row, date.today())  # Also reject malformed dates on nonmatches.


def select(rows, code, label, field=None, language="en"):
    """Do not hide duplicates/disabled matches before resolving identity."""
    def key(value):
        return label_key(value, field, language)

    by_code = [r for r in rows if r["code"] == code] if code else []
    by_label = [r for r in rows if key(r["meaning"]) == key(label)] if label else []
    if len(by_code) > 1 or len(by_label) > 1:
        return None, "ambiguous_lookup"
    if code and label:
        if by_code and key(by_code[0]["meaning"]) != key(label):
            return None, "code_label_conflict"
        if by_label and by_label[0]["code"] != code:
            return None, "code_label_conflict"
    return (by_code if code else by_label)[0] if (by_code if code else by_label) else None, None


def resolve(request, catalog=None, today=None):
    """Return resolution evidence, not mutation readiness or eligibility proof."""
    today = today or date.today()
    if not isinstance(request, dict):
        return blocked("invalid_request")
    operation = request.get("operation")
    if operation not in ("GET", "POST", "PATCH", "DELETE"):
        return blocked("invalid_operation")
    if operation == "DELETE":
        return {"status": "not_applicable", "reason": "delete_uses_identity_only"}
    field = request.get("field")
    if not isinstance(field, str):
        return blocked("missing_field")
    code, label = request.get("code"), request.get("label")
    for value in (code, label):
        if value is not None and (not isinstance(value, str) or not value.strip()):
            return blocked("invalid_code_or_label")
    if "changed" in request and type(request["changed"]) is not bool:
        return blocked("invalid_changed_marker")
    if operation == "PATCH" and request.get("changed") is False:
        current = request.get("current_code")
        if not isinstance(current, str) or not current or label is not None or code not in (None, current):
            return blocked("preservation_requires_exact_current_code")
        return {"status": "preserved", "code": current, "provenance": "current_record"}
    if code is None and label is None:
        return {"status": "not_applicable", "reason": "omitted_no_lookup_default"}
    if catalog is None:
        with CATALOG.open(encoding="utf-8") as handle:
            catalog = json.load(handle)
    if (catalog.get("schema_version"), catalog.get("view_application_id"),
            catalog.get("set_id"), catalog.get("language")) != (1, 602, 0, "en"):
        return blocked("invalid_packaged_catalog")
    lookup_type = catalog["field_lookup_types"].get(field)
    if not lookup_type:
        return blocked("unsupported_lookup_field")
    # Explicit user policy, independent of target catalog contents.
    if operation == "POST" and field == "NaturalSideCode" and (
            code in ("O", "OFFSET") or normalized(label or "") in ("offset", "offset not in use")):
        return blocked("offset_insert_excluded")
    if operation in ("POST", "PATCH") and field == "BalanceType" and (
            (code is not None and code not in ("A", "E")) or normalized(label or "") == "budget"):
        return blocked("balance_choice_actual_or_encumbrance_only")
    if operation == "PATCH" and field == "BalanceType":
        return blocked("balance_type_insert_only")
    language = request.get("language", "en")
    if not isinstance(language, str):
        return blocked("invalid_language")
    live = request.get("live")
    if not isinstance(live, dict):
        return blocked("live_discovery_required")
    state = live.get("status")
    if state == "failed":
        return blocked("live_lookup_failed")
    if state not in ("available", "unavailable"):
        return blocked("live_discovery_required")
    if live.get("complete") is not True:
        return blocked("incomplete_live_evidence")
    if (live.get("lookup_type"), live.get("view_application_id"), live.get("set_id")) != (lookup_type, 602, 0):
        return blocked("lookup_namespace_mismatch")
    if state == "available":
        rows = live.get("rows")
        check_rows(rows)
        if not rows:
            return blocked("empty_catalog_requires_unavailable_receipt")
        if label and live.get("language") != language:
            return blocked("live_language_mismatch")
        row, error = select(rows, code, label, field, language)
        if error:
            return blocked(error)
        if row is None:
            return blocked("not_found_in_available_catalog")
        provenance = "live_lookup"
    else:
        if live.get("reason") not in ("empty_catalog", "unpublished_catalog") or live.get("rows") != []:
            return blocked("unavailable_receipt_required")
        rows = catalog["lookup_types"][lookup_type]
        check_rows(rows)
        # English seed meanings cannot validate labels in another locale.
        seed_label = label if language in ("en", "en-US", "US") else None
        row, error = select(rows, code, seed_label, field, language)
        if error:
            return blocked(error)
        if row is None and code is None:
            return blocked("unresolved_label" if seed_label else "unsupported_seed_language")
        provenance = "seed_mapped" if row else "caller_supplied_code"
    if row is not None:
        if not active(row, today):
            return blocked("lookup_disabled_or_outside_active_dates")
        code = row["code"]
    if operation == "POST" and field == "NaturalSideCode" and code in ("O", "OFFSET"):
        return blocked("offset_insert_excluded")
    if operation in ("POST", "PATCH") and field == "BalanceType" and code not in ("A", "E"):
        return blocked("balance_choice_actual_or_encumbrance_only")
    deferred = ["mode_eligibility"]
    if provenance != "live_lookup":
        deferred.insert(0, "target_code_validity_and_enablement")
    result = {"status": "resolved", "field": field, "code": code,
              "meaning": row["meaning"] if row else None,
              "lookup_type": lookup_type, "provenance": provenance,
              "backend_enforced": deferred,
              "label_comparison": "verified" if label and row and (
                  provenance == "live_lookup" or language in ("en", "en-US", "US")) else "not_verified"}
    if provenance == "seed_mapped":
        result["catalog_version"] = catalog["catalog_version"]
    if label and row and result["label_comparison"] == "verified":
        choice = label_key(label, field, language)
        if choice != normalized(label):
            result["label_interpretation"] = {
                "supplied_label": label,
                "canonical_option": {"no": "No", "all": "All",
                                     "debit or credit": "Debit or credit"}[choice],
                "rule": "merge_matching_lines_phrase",
            }
    return result


def main():
    try:
        result = resolve(json.load(sys.stdin))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        result = blocked("invalid_request_or_catalog")
    print(json.dumps(result, sort_keys=True))
    return 2 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())
