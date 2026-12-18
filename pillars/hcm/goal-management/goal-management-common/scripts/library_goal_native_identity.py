"""Local native Library Goal stage planning; never submits or approves a load.

The owner persists returned records before dispatch and uses Core's normal
captured-source validation/approval for every stage. Observations must come from
fresh, complete exact-record reads, bound to the successful create request.
"""
from copy import deepcopy
import hashlib
import json
from goal_management_operation_contracts import validate_provider_metadata


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def prepare(environment, goal_type, rows, update_contract):
    """Bind omitted-ID creation to an explicit, resumable native follow-up."""
    if goal_type not in {"PERFORMANCE", "DEVELOPMENT"} or not environment or not rows:
        raise ValueError("Native identity plan requires environment, type and rows")
    names = [row.get("GoalName") for row in rows]
    if any(not isinstance(n, str) or not n.strip() for n in names) or len(set(names)) != len(names):
        raise ValueError("Native identity plan requires unique exact names")
    if any(row.get("StatusCode", "I") != "I" for row in rows):
        raise ValueError("Native identity finalization requires inactive creation")
    if any("GoalExternalId" in row and (not isinstance(row["GoalExternalId"], str)
           or not row["GoalExternalId"].strip()) for row in rows):
        raise ValueError("Supplied external IDs must be nonblank strings")
    owner = goal_type.lower() + '-library-goals/goal-library'
    candidate = dict(update_contract, fieldMappings={'identity': {
        name: dict(section='ContentItem', attribute=name)
        for name in ('ContentItemId', 'ItemText12')}})
    validate_provider_metadata(dict(object=owner, operation='update',
        requirements={'identity': ['ContentItemId', 'ItemText12']},
        candidates={'native_hdl': candidate}), 'native_hdl',
        update_contract.get('objectType'), update_contract.get('providerSchemaEvidence'))
    if (update_contract.get("businessObject") != "ContentItem"
            or update_contract.get("key") != "ContentItemId"
            or update_contract.get("externalIdField") != "ItemText12"
            or update_contract.get("updateSupported") is not True
            or type(update_contract.get("maxLength")) is not int
            or update_contract["maxLength"] < 1):
        raise ValueError("Verified native identity update capability is required")
    binding = {"environment": environment, "type_code": goal_type,
               "rows": deepcopy(rows), "update_contract": deepcopy(update_contract)}
    return {"contract": "native-library-goal-identity/v1", "binding": binding,
            "fingerprint": fingerprint(binding), "stage": "create_prepared",
            "dispatches": {}, "observed_ids": {}, "observations": []}


def adopt_successful_create(environment, goal_type, rows, update_contract, *,
                            load_evidence, observations, evidence_ref,
                            successful_create_ids, required_active,
                            external_id_max_length):
    """Adopt a confirmed completed create when its stage record was lost.

    This is a recovery entry only. It cannot authorize or replay creation. The
    caller must obtain Core loader status and fresh exact owner reads; reconcile
    checks every approved business value before returning any repair rows.
    """
    if (not isinstance(rows, list) or not rows
            or not isinstance(successful_create_ids, list)
            or not isinstance(observations, list)
            or not isinstance(load_evidence, dict)
            or load_evidence.get("source") != "core.data-loader"
            or load_evidence.get("environment") != environment
            or load_evidence.get("status") != "Succeeded"
            or type(load_evidence.get("loaded_count")) is not int
            or load_evidence["loaded_count"] != len(rows)
            or type(load_evidence.get("failed_count")) is not int
            or load_evidence["failed_count"] != 0
            or not str(load_evidence.get("request_id", "")).isdigit()
            or not isinstance(load_evidence.get("content_id"), str)
            or not load_evidence["content_id"].startswith("UCMFA")
            or not load_evidence["content_id"][5:].isdigit()
            or not isinstance(load_evidence.get("data_set_name"), str)
            or not load_evidence["data_set_name"].strip()
            or len(successful_create_ids) != len(rows)
            or not evidence_ref):
        raise ValueError("Complete successful Core create and fresh owner evidence required")
    if any("GoalExternalId" in row for row in rows):
        raise ValueError("Adoption applies only to omitted External IDs")
    record = prepare(environment, goal_type, rows, update_contract)
    request_id = str(load_evidence["request_id"])
    record["dispatches"]["create"] = {
        "preview_ref": "adopted-completed-request:" + request_id,
        "request_id": request_id,
    }
    record["stage"] = "create_submitted_or_unknown"
    record["adoption"] = {
        "source": "core.data-loader", "request_id": request_id,
        "load_evidence_ref": load_evidence.get("evidence_ref"),
        "owner_evidence_ref": evidence_ref,
        "create_replay_allowed": False,
    }
    if not record["adoption"]["load_evidence_ref"]:
        raise ValueError("Persisted Core status evidence reference required")
    result = reconcile(record, observations, environment=environment,
                       evidence_ref=evidence_ref,
                       successful_create_ids=successful_create_ids,
                       required_active=required_active,
                       external_id_max_length=external_id_max_length)
    if result["stage"] not in {"repair_prepared", "verified_complete"}:
        raise ValueError("Adoption requires a complete verified create scope")
    return result


def validate(record):
    if (record.get("contract") != "native-library-goal-identity/v1"
            or record.get("fingerprint") != fingerprint(record.get("binding"))):
        raise ValueError("Native identity plan binding changed")


def mark_dispatch(record, operation, preview_ref):
    """Persist BEFORE dispatch; uncertain outcomes must reconcile, never replay."""
    validate(record)
    expected = {"create": "create_prepared", "repair": "repair_prepared",
                "activate": "activation_prepared"}
    if operation not in expected or record["stage"] != expected[operation] or not preview_ref:
        raise ValueError("Stage is not ready for this dispatch")
    previous = record["dispatches"].get(operation)
    recovery = record.get("repair_recovery") if operation == "repair" else None
    if previous is not None and not (recovery and recovery.get("state") == "prepared"
                                    and recovery.get("attempt") == previous):
        raise ValueError("Existing dispatch must be reconciled; no automatic retry")
    used_previews = {entry["dispatch"]["preview_ref"]
                     for entry in record.get("dispatch_history", [])}
    if previous is not None:
        used_previews.add(previous["preview_ref"])
    if previous is not None and preview_ref in used_previews:
        raise ValueError("Recovery requires a fresh Core preview and approval")
    result = deepcopy(record)
    if previous is not None:
        result.setdefault("dispatch_history", []).append(
            {"operation": operation, "dispatch": deepcopy(previous),
             "recovery": deepcopy(recovery)})
        result["repair_recovery"]["state"] = "consumed"
    result["dispatches"][operation] = {"preview_ref": preview_ref, "request_id": None}
    result["stage"] = operation + "_submitted_or_unknown"
    return result


def record_repair_terminal(record, event, *, environment, preview_ref,
                           source_names, session_terminated, evidence_ref):
    """Classify a trusted Core terminal event for one native ContentItem DAT.

    The host binds these values to the same captured-source session, never user
    data. Core's single-archive upload exception exits before initiateDataLoad.
    UCM acceptance is deliberately unknown; this makes no storage-side claim.
    """
    validate(record)
    dispatch = record["dispatches"].get("repair")
    if (record["stage"] not in {"repair_submitted_or_unknown", "repair_reconciliation_required"}
            or not dispatch or dispatch.get("request_id") is not None
            or dispatch.get("preview_ref") != preview_ref
            or environment != record["binding"]["environment"]
            or source_names != ["ContentItem.dat"] or session_terminated is not True
            or not isinstance(evidence_ref, str) or not evidence_ref.strip()):
        raise ValueError("Exact terminated single-native repair session evidence required")
    if (not isinstance(event, dict) or event.get("state") != "failure"
            or event.get("stage") != "ucm-upload"
            or event.get("confirmedUploads") != []
            or event.get("submissionStarted") is not True):
        raise ValueError("Core terminal event does not establish initiation was not reached")
    result = deepcopy(record)
    result["repair_outcome"] = {
        "contract": "core-single-contentitem-upload-failure/v1",
        "environment": environment, "operation": "repair", "preview_ref": preview_ref,
        "outcome": "initiation_not_reached", "upload_acceptance": "unknown",
        "evidence_ref": evidence_ref,
        "terminal": {key: deepcopy(event[key]) for key in
                     ("state", "stage", "confirmedUploads", "submissionStarted")},
    }
    return result


def prepare_repair_recovery(record, evidence, observations, *, requested_by_user,
                            environment, evidence_ref, successful_create_ids,
                            required_active, external_id_max_length):
    """Plan a new repair after a bound terminal upload failure before initiation.

    Trusted owner code supplies evidence from declared Core diagnostics, never
    document input. This grants no write approval and performs no authentication.
    An HTTP status, absent request ID, or unchanged goals alone is insufficient.
    """
    validate(record)
    observations = list(observations)
    previous = record["dispatches"].get("repair")
    if (requested_by_user is not True or record["stage"] != "repair_reconciliation_required"
            or not previous or previous.get("request_id") is not None):
        raise ValueError("Explicit recovery request and unbound failed repair required")
    if not isinstance(evidence, dict) or evidence != record.get("repair_outcome"):
        raise ValueError("Recorded exact-session terminal evidence required")
    checked = record_repair_terminal(record, evidence.get("terminal"),
                                    environment=environment, preview_ref=previous["preview_ref"],
                                    source_names=["ContentItem.dat"], session_terminated=True,
                                    evidence_ref=evidence.get("evidence_ref"))
    if evidence != checked["repair_outcome"]:
        raise ValueError("Recovery evidence differs from the bound terminal result")
    result = reconcile(record, observations, environment=environment,
                       evidence_ref=evidence_ref, successful_create_ids=successful_create_ids,
                       required_active=required_active,
                       external_id_max_length=external_id_max_length)
    if result["stage"] != "repair_reconciliation_required":
        raise ValueError("Reconcile completion or changed scope instead of retrying repair")
    # Reconcile already verified exact successful-create IDs and business values.
    result["next_rows"] = [
        {"ContentItemId": str(goal["GoalId"]), "ContextName": "GOAL",
         "ItemText12": str(goal["GoalId"])} for goal in observations
        if goal.get("GoalExternalId") is None or
        isinstance(goal.get("GoalExternalId"), str) and not goal["GoalExternalId"].strip()]
    result["repair_recovery"] = {"state": "prepared", "attempt": deepcopy(previous),
                                 "evidence": deepcopy(evidence)}
    result["stage"] = "repair_prepared"
    return result


def bind_request(record, operation, request_id):
    validate(record)
    if operation not in record["dispatches"] or not str(request_id).isdigit():
        raise ValueError("Known dispatch and positive request ID required")
    if int(request_id) <= 0:
        raise ValueError("Invalid request ID")
    result = deepcopy(record)
    previous = result["dispatches"][operation]["request_id"]
    if previous is not None and previous != str(request_id):
        raise ValueError("Request identity cannot change")
    result["dispatches"][operation]["request_id"] = str(request_id)
    return result


def reconcile(record, observations, *, environment, evidence_ref, successful_create_ids,
              required_active, external_id_max_length):
    """Return the next exact native rows after fresh owner business verification.

successful_create_ids comes from reconciled loader results, never a name match
alone. Partial successes are retained but block task completion and bulk replay.
No returned rows authorize a write; rebuild/validate against current metadata at
Core approval time. Mismatched nonblank IDs are never overwritten.
"""
    validate(record)
    binding = record["binding"]
    if (environment != binding["environment"] or not evidence_ref
            or not record["dispatches"].get("create", {}).get("request_id")
            or type(external_id_max_length) is not int or external_id_max_length < 1):
        raise ValueError("Bound create request and fresh environment/read evidence required")
    result = deepcopy(record)
    expected = {row["GoalName"]: row for row in binding["rows"]}
    seen, ids, repairs, activations = set(), set(), [], []
    for goal in observations:
        name, ident = goal.get("GoalName"), str(goal.get("GoalId", ""))
        if (name not in expected or name in seen or not ident.isdigit() or int(ident) <= 0
                or ident in ids or ident not in {str(i) for i in successful_create_ids}
                or goal.get("TypeCode") != binding["type_code"]
                or goal.get("business_verification") != "passed"
                or goal.get("StatusCode") not in {"I", "A"}):
            raise ValueError("Exact successful-create scope and business verification required")
        previous = result["observed_ids"].get(name)
        if previous is not None and previous != ident:
            raise ValueError("Observed goal identity changed")
        result["observed_ids"][name] = ident
        seen.add(name)
        ids.add(ident)
        if goal["StatusCode"] == "A" and "activate" not in record["dispatches"]:
            raise ValueError("Unexpected active goal before the separate activation stage")
        # Verify approved values independently of the caller's completion label.
        # Identity is the sole pending exception during finalization; it is
        # checked below and can never be waived by a passed business label.
        from library_goal_create_payload import verify_created_goal
        business = {key: value for key, value in expected[name].items()
                    if key not in {"SourceSystemOwner", "SourceSystemId", "ContextName", "DateFrom", "DateTo"}}
        business.setdefault("TypeCode", binding["type_code"])
        business.setdefault("Visible", "ALL")
        business.setdefault("PriorityCode", "MEDIUM")
        business["StatusCode"] = goal["StatusCode"]
        for field in ("StartDate", "TargetCompletionDate"):
            if isinstance(business.get(field), str):
                business[field] = business[field].replace("/", "-")
        mismatches = [error for error in verify_created_goal(business, goal)
                      if error["field"] != "GoalExternalId"]
        if mismatches:
            raise ValueError("Created business values differ: " + ", ".join(e["field"] for e in mismatches))
        supplied = expected[name].get("GoalExternalId")
        wanted = supplied if supplied is not None else ident
        actual = goal.get("GoalExternalId")
        if actual is None or isinstance(actual, str) and not actual.strip():
            if supplied is not None or goal["StatusCode"] != "I":
                raise ValueError("Only omitted IDs on inactive creates can be finalized")
            if len(ident) > min(binding["update_contract"]["maxLength"], external_id_max_length):
                raise ValueError("Generated identity exceeds current native field length")
            repairs.append({"ContentItemId": ident, "ContextName": "GOAL", "ItemText12": ident})
        elif str(actual) != str(wanted):
            raise ValueError("Nonblank external ID differs; preserve it and reconcile")
        elif goal["StatusCode"] == "I" and required_active:
            activations.append({"ContentItemId": ident, "ContextName": "GOAL", "ItemText1": "A"})
    result["observations"].append({"evidence_ref": evidence_ref, "ids": sorted(ids)})
    result["next_rows"] = []
    if seen != set(expected):
        result["stage"] = "partial_create_reconciliation_required"
    elif repairs:
        result["stage"] = "repair_reconciliation_required" if "repair" in result["dispatches"] else "repair_prepared"
        if result["stage"] == "repair_prepared":
            result["next_rows"] = repairs
    elif activations:
        result["stage"] = "activation_reconciliation_required" if "activate" in result["dispatches"] else "activation_prepared"
        if result["stage"] == "activation_prepared":
            result["next_rows"] = activations
    else:
        result["stage"] = "verified_complete"
    return result
