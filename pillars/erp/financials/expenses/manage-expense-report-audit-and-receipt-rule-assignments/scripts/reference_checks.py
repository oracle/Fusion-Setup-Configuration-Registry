"""Offline checks for Core BU responses and UI selector/native-parent evidence."""
import re
import hashlib
from copy import deepcopy
from datetime import datetime


class ReferenceError(ValueError):
    def __init__(self, message, failure_class="reference_unverified"):
        super().__init__(message)
        self.failure_class = failure_class


def _observation_time(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            raise ValueError
        return parsed
    except (AttributeError, TypeError, ValueError) as exc:
        raise ReferenceError("History observation times require an explicit timezone.") from exc


def _reference_package_matches(baseline, family):
    """Allow only qualified shared-package reads; never change import ownership.

    Audit-selection and template/type exports contain the same assignment and
    parent objects. Their actual task identity and hash must remain intact when
    checking a fresh sibling export after a preceding import. The caller must
    still supply a snapshot validated by fsm_snapshot.read_snapshot.
    """
    from assignment_routes import family_contract

    expected = family_contract(family)
    if baseline.get("task_code") == expected["task_code"]:
        return True
    siblings = {"AUDIT_RULE": "EXPENSE_TYPE", "EXPENSE_TYPE": "AUDIT_RULE"}
    if family not in siblings:
        return False
    source = family_contract(siblings[family])
    rows = baseline.get("rows")
    if (baseline.get("task_code") != source["task_code"]
            or not isinstance(rows, dict) or set(rows) != set(source["files"])
            or any(not isinstance(value, list) for value in rows.values())):
        return False
    required = [expected[key] + ".csv" for key in ("parent_object", "assignment_object")]
    return all(source["files"].get(name) == expected["files"].get(name)
               and name in rows for name in required)


def crosscheck_assignment_history(capture, snapshots, *, environment, business_unit,
                                 business_unit_id, request_id, request_started_at,
                                 checked_at, raw_ui_capture):
    """Check current-request UI enumeration against all four native baselines.

    The declared UI workflow owns capture origin, BU access, enumeration and
    normalization. This offline guard cannot authenticate a supplied receipt.
    An export can omit ended assignments, so it is checked as a subset of the
    captured history, never used to manufacture a complete history. No reference
    choice, package, or import is approved by this result.
    """
    from assignment_semantics import AssignmentError, identity, validate_assignment

    families = {"AUDIT_RULE", "AUDIT_LIST", "EXPENSE_TYPE", "RECEIPT"}
    if (not isinstance(capture, dict) or not isinstance(request_id, str) or not request_id
            or not isinstance(environment, str) or not environment
            or not isinstance(business_unit, str) or not business_unit
            or not re.fullmatch(r"[1-9][0-9]*", str(business_unit_id))
            or capture.get("environment") != environment
            or capture.get("business_unit") != business_unit
            or str(capture.get("business_unit_id")) != str(business_unit_id)
            or capture.get("request_id") != request_id):
        raise ReferenceError("History must match the current request, target and exact Business Unit.")
    start, observed, checked = map(_observation_time,
        (request_started_at, capture.get("captured_at"), checked_at))
    if not start <= observed <= checked:
        raise ReferenceError("History was captured outside the current request's observation window.")
    if (not isinstance(raw_ui_capture, bytes) or not raw_ui_capture
            or capture.get("ui_sha256") != hashlib.sha256(raw_ui_capture).hexdigest()):
        raise ReferenceError("History is not bound to the captured UI evidence.")
    entries = capture.get("families")
    if (not isinstance(entries, dict) or set(entries) != families
            or not isinstance(snapshots, dict) or set(snapshots) != families):
        raise ReferenceError("History and native snapshots must cover all four assignment families.")
    retained, hashes = [], {}
    for family in sorted(families):
        entry = entries[family]
        if (not isinstance(entry, dict) or entry.get("complete") is not True
                or entry.get("has_more") is not False or entry.get("filters_active") is not False
                or entry.get("loading") is not False or not isinstance(entry.get("records"), list)
                or type(entry.get("row_count")) is not int
                or entry["row_count"] != len(entry["records"])):
            raise ReferenceError("Every history table requires complete, unfiltered enumeration.")
        indexed = {}
        for row in entry["records"]:
            if (not isinstance(row, dict) or row.get("BuName") != business_unit
                    or row.get("RuleSetType") != family):
                raise ReferenceError("History includes a record outside the selected BU and family.")
            try:
                validate_assignment(row)
                key = identity(row)
            except AssignmentError as exc:
                raise ReferenceError("Captured history contains an invalid assignment.") from exc
            if key in indexed:
                raise ReferenceError("History contains ambiguous assignment identities.", "reference_ambiguous")
            indexed[key] = row
        snapshot = snapshots[family]
        baseline = snapshot.get("baseline") if isinstance(snapshot, dict) else None
        if (not isinstance(baseline, dict) or baseline.get("environment") != environment
                or not _reference_package_matches(baseline, family)
                or baseline.get("template") is not False
                or not re.fullmatch(r"[a-f0-9]{64}", str(baseline.get("sha256", "")))
                or not isinstance(baseline.get("assignments"), list)):
            raise ReferenceError("History requires validated same-target native baseline provenance.")
        native_keys = set()
        for native in baseline["assignments"]:
            if not isinstance(native, dict):
                raise ReferenceError("Native assignment evidence is malformed.")
            if native.get("BuName") != business_unit or native.get("RuleSetType") != family:
                continue
            try:
                key = identity(native)
            except AssignmentError as exc:
                raise ReferenceError("Native assignment evidence is malformed.") from exc
            if key in native_keys:
                raise ReferenceError("Native assignment identities are ambiguous.", "reference_ambiguous")
            native_keys.add(key)
            found = indexed.get(key)
            fields = ("BuName", "RuleSetType", "RuleName", "EffectiveStartDate", "EffectiveEndDate")
            if found is None or any(found.get(k, "") != native.get(k, "") for k in fields):
                raise ReferenceError("Native baseline and captured history disagree; refresh and reconcile.")
        retained.extend(deepcopy(entry["records"]))
        hashes[family] = baseline["sha256"]
    return {"environment": environment, "business_unit": business_unit,
            "business_unit_id": business_unit_id, "request_id": request_id,
            "captured_at": capture["captured_at"], "ui_sha256": capture["ui_sha256"],
            "baseline_sha256": hashes, "assignments": retained,
            "enumeration_and_baseline_consistent": True, "import_ready": False}


def business_unit_identity(pages, *, requested_name, environment, expected_environment):
    """Require complete, same-environment Core response envelopes and exact name.

    Each page contains environment, http_status and the unmodified body. Caller
    must bind endpoint/query provenance separately. This result never certifies
    Expenses eligibility or complete assignment history.
    """
    if not isinstance(requested_name, str) or not requested_name.strip():
        raise ReferenceError("An exact current-request Business Unit name is required.", "input_validation")
    if not environment or environment != expected_environment:
        raise ReferenceError("The selected reference environment does not match.")
    if not isinstance(pages, list) or not pages:
        raise ReferenceError("Core reference responses are required.")
    rows = []
    for number, page in enumerate(pages):
        if not isinstance(page, dict) or page.get("environment") != environment:
            raise ReferenceError("Reference response environment does not match.")
        status = page.get("http_status")
        if status in (401, 403):
            raise ReferenceError("Business Unit reference authorization failed.", "auth/authz")
        if status is None:
            raise ReferenceError("Business Unit reference transport result is unavailable.", "transport_or_environment")
        if type(status) is not int or status != 200:
            raise ReferenceError(f"Business Unit reference service returned HTTP {status}; value validity is unverified.", "fusion_api_error")
        body = page.get("body")
        if not isinstance(body, dict) or not isinstance(body.get("items"), list):
            raise ReferenceError("Business Unit reference response is malformed.")
        items = body["items"]
        if (type(body.get("offset")) is not int or body["offset"] != len(rows)
                or type(body.get("count")) is not int or body["count"] != len(items)
                or type(body.get("hasMore")) is not bool):
            raise ReferenceError("Business Unit reference pagination is malformed.")
        if body["hasMore"] != (number < len(pages) - 1):
            raise ReferenceError("Business Unit reference pages are incomplete or have trailing pages.")
        if body["hasMore"] and not items:
            raise ReferenceError("Business Unit pagination cannot advance from an empty page.")
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("BusinessUnitName"), str):
                raise ReferenceError("Business Unit reference fields are missing.")
        rows.extend(items)
    matches = [item for item in rows if item["BusinessUnitName"] == requested_name]
    if not matches:
        raise ReferenceError("No exact Business Unit match is visible; check the name and reference visibility.")
    if len(matches) != 1:
        raise ReferenceError("Multiple exact Business Unit matches are visible.", "reference_ambiguous")
    match = matches[0]
    identifier = match.get("BusinessUnitId")
    if not ((type(identifier) is int and identifier > 0)
            or (isinstance(identifier, str) and re.fullmatch(r"[1-9][0-9]*", identifier))):
        raise ReferenceError("Business Unit reference ID is missing or malformed.")
    if type(match.get("ActiveFlag")) is not bool:
        raise ReferenceError("Business Unit ActiveFlag must be a Boolean.")
    if not match["ActiveFlag"]:
        raise ReferenceError("The selected Business Unit is inactive.", "input_validation")
    return {key: match[key] for key in ("BusinessUnitId", "BusinessUnitName", "ActiveFlag")}


def crosscheck_rule_choices(capture, snapshots, *, environment, business_unit, raw_ui_capture,
                           allow_empty_families=False):
    """Cross-check workflow-captured selector labels against native rule roots.

    This validates an evidence artifact, not its external origin or freshness.
    The owning workflow must capture every option in the exact BU's four create
    selectors and bind that observation to the UI bytes. Numeric option values
    are UI indexes, never Fusion IDs. This helper neither fetches choices nor
    certifies complete history, import readiness or successful persistence.
    """
    from assignment_routes import family_contract

    if type(allow_empty_families) is not bool:
        raise ReferenceError('Empty-family handling requires an explicit Boolean workflow option.')
    families = {"AUDIT_RULE", "AUDIT_LIST", "EXPENSE_TYPE", "RECEIPT"}
    if (not isinstance(capture, dict) or not environment or not business_unit
            or capture.get("environment") != environment or capture.get("business_unit") != business_unit):
        raise ReferenceError("Rule choices must belong to the selected environment and exact Business Unit.")
    if (not isinstance(raw_ui_capture, bytes) or not raw_ui_capture
            or capture.get("ui_sha256") != hashlib.sha256(raw_ui_capture).hexdigest()):
        raise ReferenceError("Rule choices are not bound to the captured UI evidence.")
    choices = capture.get("families")
    if not isinstance(choices, dict) or set(choices) != families or not isinstance(snapshots, dict) or set(snapshots) != families:
        raise ReferenceError("All four selector families and native snapshots are required.")
    result = {}
    for family in sorted(families):
        spec = family_contract(family)
        entry = choices[family]
        snapshot = snapshots[family]
        if not isinstance(entry, dict) or entry.get("complete") is not True or not isinstance(entry.get("options"), list):
            raise ReferenceError("Every rule selector must be completely enumerated.")
        baseline = snapshot.get("baseline") if isinstance(snapshot, dict) else None
        if (not isinstance(baseline, dict) or baseline.get("environment") != environment
                or not _reference_package_matches(baseline, family) or baseline.get("template") is not False
                or not re.fullmatch(r"[a-f0-9]{64}", str(baseline.get("sha256", "")))):
            raise ReferenceError("Rule snapshot provenance does not match the owning task and target.")
        native_rows = baseline.get("rows")
        if not isinstance(native_rows, dict):
            raise ReferenceError("The validated native snapshot requires named CSV row collections.")
        parents = native_rows.get(spec["parent_object"] + ".csv")
        if not isinstance(parents, list) or any(not isinstance(row, dict) for row in parents):
            raise ReferenceError("The validated native snapshot requires its rule roots.")
        names, seen = [], set()
        for option in entry["options"]:
            if not isinstance(option, dict) or type(option.get("enabled")) is not bool or not isinstance(option.get("name"), str):
                raise ReferenceError("Rule selector choices require exact labels and Boolean availability.")
            name = option["name"]
            if not name:
                continue  # The UI's empty selection is not a business default.
            # Seeded names can contain significant surrounding spaces. Preserve
            # the exact selector label and require its exact native parent;
            # trimming would either reject valid setup or merge distinct keys.
            if not name.strip() or any(ord(c) < 32 for c in name) or name in seen:
                raise ReferenceError("Rule selector labels are malformed or ambiguous.", "reference_ambiguous")
            seen.add(name)
            if not option["enabled"]:
                continue
            matches = [row for row in parents if row.get("Name") == name
                       and (family != "EXPENSE_TYPE" or row.get("BuName") == business_unit)]
            if len(matches) != 1:
                raise ReferenceError(
                    f"{spec['label']}: selectable rule {name!r} has {len(matches)} exact native parent matches for the selected Business Unit; reconcile the export evidence before using this choice.",
                    "reference_ambiguous")
            names.append(name)
        if not names and not allow_empty_families:
            raise ReferenceError("No selectable rules were captured for an assignment family.")
        result[family] = {"names": names, "baseline_sha256": baseline["sha256"]}
    return {"environment": environment, "business_unit": business_unit,
            "families": result, "ui_sha256": capture["ui_sha256"], "import_ready": False}
