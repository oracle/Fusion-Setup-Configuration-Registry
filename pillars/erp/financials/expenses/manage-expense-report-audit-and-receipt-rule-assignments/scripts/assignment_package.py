"""Prepare review-only native assignment candidates; no writes or live calls.

Candidate bytes are not permission to import. The owning workflow still needs
fresh target references/history, create-audit qualification, shared validation,
an active Run Book and the Data Loader preview and subsequent approval.
"""
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import zipfile

from assignment_routes import family_contract
from assignment_semantics import AssignmentError, identity, reconcile_assignments
from fsm_snapshot import read_snapshot


def _native(value):
    return date.fromisoformat(value).strftime("%Y/%m/%d") if value else ""


def prepare_candidate(template_path, baseline_path, changes, history, *,
                      environment, family, complete_history=False):
    """Return ZIP bytes plus a preservation manifest for exactly one family.

    History is complete normalized BU/type history from the declared workflow;
    a filtered FSM export cannot replace it. This function validates consistency,
    not the provenance/freshness of that history or external rule eligibility.
    Edits require a native row to preserve. An ended row omitted by the export
    cannot be reconstructed from a UI label and dates alone.
    """
    if not isinstance(changes, list) or not changes:
        raise AssignmentError("Provide a nonempty assignment change list.")
    if not isinstance(history, list):
        raise AssignmentError("Provide complete normalized assignment history.")
    spec = family_contract(family)
    for change in changes:
        if (not isinstance(change, dict) or not isinstance(change.get("assignment"), dict)
                or change["assignment"].get("RuleSetType") != family):
            raise AssignmentError("One candidate may change only its declared assignment family.")
    bus = {change["assignment"].get("BuName") for change in changes}
    if any(not isinstance(bu, str) or not bu.strip() for bu in bus):
        raise AssignmentError("Every assignment requires an exact Business Unit.")
    if any(not isinstance(row, dict) or row.get("RuleSetType") != family or row.get("BuName") not in bus
           for row in history):
        raise AssignmentError("History must cover only the candidate's requested BU/type scope.")
    source = read_snapshot(template_path, baseline_path, environment=environment, family=family,
                           include_baseline_bytes=True)
    baseline = source["baseline"]
    original = source["baseline_bytes"]
    normalized_native = [row for row in baseline["assignments"]
                         if row["RuleSetType"] == family and row["BuName"] in bus]
    for row in normalized_native:
        matches = [item for item in history if identity(item) == identity(row)]
        if len(matches) != 1 or any(matches[0].get(k, "") != value for k, value in row.items()):
            raise AssignmentError("Native baseline and complete history disagree; refresh and reconcile evidence.")
    proposed = reconcile_assignments(changes, history, complete_inventory=complete_history)
    proposed_by_key = {identity(row): row for row in proposed}
    child = spec["assignment_object"] + ".csv"
    headers = spec["files"][child]["headers"]
    rows = [dict(row) for row in baseline["rows"][child]]
    parents = baseline["rows"][spec["parent_object"] + ".csv"]
    changed_count, created_count = 0, 0
    for change in changes:
        requested = change["assignment"]
        key = identity(requested)
        value = proposed_by_key[key]
        matches = [i for i, row in enumerate(rows)
                   if (row["BuName"], row["RuleSetType"], row["EffectiveStartDate"].replace("/", "-")) == key]
        parent_matches = [row for row in parents if row["Name"] == value["RuleName"]
                          and (family != "EXPENSE_TYPE" or row["BuName"] == value["BuName"])]
        if len(parent_matches) != 1:
            raise AssignmentError("Assignment rule must match one exact native parent, including its BU key.")
        if change["operation"] == "Edit":
            if len(matches) != 1:
                raise AssignmentError("Edit requires one retained native row; do not reconstruct an omitted historical row.")
            row = rows[matches[0]]
            if row[spec["rule_field"]] != value["RuleName"]:
                raise AssignmentError("Native row and assignment history identify different rules.")
            new_end = _native(value.get("EffectiveEndDate", ""))
            changed_count += row["EffectiveEndDate"] != new_end
            row["EffectiveEndDate"] = new_end
        else:
            if matches:
                raise AssignmentError("Create collides with an existing native assignment.")
            row = dict.fromkeys(headers, "")
            row.update(BuName=value["BuName"], RuleSetType=family,
                       EffectiveStartDate=_native(value["EffectiveStartDate"]),
                       EffectiveEndDate=_native(value.get("EffectiveEndDate", "")))
            row[spec["rule_field"]] = value["RuleName"]
            for header in headers:
                if header.startswith(spec["parent_object"] + "."):
                    field = header.rsplit(".", 1)[1]
                    if field not in parent_matches[0]:
                        raise AssignmentError("Native parent key cannot be fully resolved.")
                    row[header] = parent_matches[0][field]
            rows.append(row)
            created_count += 1
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=headers, extrasaction="raise")
    writer.writeheader()
    writer.writerows(rows)
    replacement = buffer.getvalue().encode("utf-8")
    output = io.BytesIO()
    preserved = {}
    with zipfile.ZipFile(io.BytesIO(original)) as before, zipfile.ZipFile(output, "w") as after:
        for member in before.infolist():
            content = before.read(member.filename)
            if member.filename == child:
                content = replacement
            else:
                preserved[member.filename] = hashlib.sha256(content).hexdigest()
            after.writestr(member, content)
    candidate = output.getvalue()
    qualification = json.loads((Path(__file__).resolve().parents[1]
        / "references/live-qualification.json").read_text(encoding="utf-8"))
    qualified_create = (baseline["release"] in qualification["qualified_releases"]
                        and family in qualification["families"])
    return candidate, {"environment": environment, "task_code": spec["task_code"], "family": family,
        "baseline_sha256": baseline["sha256"], "template_sha256": source["template"]["sha256"],
        "candidate_sha256": hashlib.sha256(candidate).hexdigest(), "changed_member": child,
        "preserved_member_sha256": preserved, "created_rows": created_count, "edited_rows": changed_count,
        "import_ready": False,
        "live_import_qualification_required": not qualified_create,
        "qualified_create_audit_release": baseline["release"] if qualified_create else None,
        "new_row_audit_defaulting_required": created_count > 0 and not qualified_create,
        "qualification_gaps": ([
            "New rows leave template audit cells blank; deployed create-audit behavior must be qualified before import approval."
        ] if created_count and not qualified_create else []) + ([
            "Native import acceptance on this release requires separate qualification before approval."
        ] if not qualified_create else []) + [
            "External reference eligibility, history provenance and freshness require workflow review.",
            "Shared validation and governed Data Loader preview/approval and live verification remain required."]}
