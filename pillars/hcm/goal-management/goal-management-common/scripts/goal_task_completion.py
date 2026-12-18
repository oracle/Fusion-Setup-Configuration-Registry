"""Pure Goal Management postcondition checks; no workflow state or execution.

Inputs are the existing approved task operations and trusted owner evidence.
The caller obtains and persists that evidence through the existing workflow and
Core project services. A result never authorizes a Fusion write or a replay.
"""
from copy import deepcopy


TASK_CODES = {"HRG_MANAGE_GOAL_LIBRARY", "HRG_MANAGE_GOAL_PLANS", "ORA_HRG_MANAGE_REVIEW_PERIODS"}
IDENTITY_FIELDS = ("sequence", "task_code", "offering", "functional_area", "skill_path")
RESULT_STATUSES = {"pending", "submitted", "unknown", "failed", "passed"}


def task_identity(task):
    identity = {field: task.get(field) for field in IDENTITY_FIELDS}
    if (type(identity["sequence"]) is not int or identity["sequence"] < 1
            or any(not isinstance(identity[field], str) or not identity[field].strip()
                   for field in IDENTITY_FIELDS[1:])):
        raise ValueError("Exact Goal Management task identity required")
    if "worker_journey_task_id" in task:
        identity["worker_journey_task_id"] = task["worker_journey_task_id"]
    if "parent_worker_journey_id" in task:
        identity["parent_worker_journey_id"] = task["parent_worker_journey_id"]
    return identity


def _operations(task):
    operations = task.get("operations")
    if not isinstance(operations, list) or not operations:
        raise ValueError("Approved task operations are required for completion")
    result = {}
    for operation in operations:
        if not isinstance(operation, dict):
            raise ValueError("Each approved operation must be an object")
        sequence, activity = operation.get("sequence"), operation.get("activity")
        if (type(sequence) is not int or sequence < 1 or sequence in result
                or not isinstance(activity, str) or not activity.strip()):
            raise ValueError("Unique operation sequence and exact approved activity required")
        result[sequence] = activity
    return result


def _checked_results(task, plan_fingerprint):
    identity = task_identity(task)
    remote_id = str(identity.get("worker_journey_task_id", ""))
    if not remote_id.isdigit() or int(remote_id) <= 0:
        raise ValueError("Core-bound task instance ID required for completion evidence")
    expected = _operations(task)
    proof = task.get("owner_verification")
    if (not isinstance(plan_fingerprint, str) or not plan_fingerprint.strip()
            or not isinstance(proof, dict) or proof.get("task") != identity
            or proof.get("plan_fingerprint") != plan_fingerprint
            or proof.get("status") not in {"pending", "failed", "passed"}
            or not isinstance(proof.get("evidence_ref"), str)
            or not proof["evidence_ref"].strip()):
        raise ValueError("Current exact-task owner evidence required")
    outcomes = proof.get("operation_results")
    if not isinstance(outcomes, list):
        raise ValueError("Verification results for every approved operation required")
    results = {}
    for outcome in outcomes:
        if not isinstance(outcome, dict):
            raise ValueError("Operation verification must be an object")
        sequence = outcome.get("sequence")
        if (type(sequence) is not int or sequence in results or sequence not in expected
                or outcome.get("activity") != expected[sequence]
                or outcome.get("status") not in RESULT_STATUSES
                or not isinstance(outcome.get("evidence_ref"), str)
                or not outcome["evidence_ref"].strip()):
            raise ValueError("Operation evidence differs from approved scope")
        results[sequence] = outcome
    if set(results) != set(expected):
        raise ValueError("Missing verification for approved task operations")
    return proof, results


def assess_completion(task, plan_fingerprint):
    """Check business completion independently of Fusion's observed status.

Legacy COM or a legacy aggregate passed flag cannot establish every requested
association, identity and lifecycle outcome. They need owner reconciliation.
"""
    if task.get("task_code") not in TASK_CODES:
        raise ValueError("Unsupported Goal Management completion owner")
    try:
        proof, results = _checked_results(task, plan_fingerprint)
    except ValueError as error:
        return {"status": "pending", "complete": False, "reason": str(error)}
    outstanding = [sequence for sequence, result in sorted(results.items())
                   if result["status"] != "passed"]
    if outstanding:
        status = "failed" if any(results[s]["status"] == "failed" for s in outstanding) else "pending"
        return {"status": status, "complete": False, "outstanding_operations": outstanding,
                "reason": "Required business outcomes remain unverified"}
    if proof["status"] != "passed":
        return {"status": "pending", "complete": False,
                "reason": "Owner final business verification has not passed"}
    # A project decision reference records the final business review, not a
    # reusable Data Loader approval. Core still owns any Run Book PATCH gate.
    decision = proof.get("completion_decision_ref")
    if not isinstance(decision, str) or not decision.strip():
        return {"status": "ready_for_review", "complete": False,
                "reason": "Verified outcomes await final task completion confirmation"}
    return {"status": "passed", "complete": True, "reason": "All approved outcomes verified and reviewed"}


def validate_pending_operation(task, plan_fingerprint, operation):
    """Domain precondition for continuing work despite an early remote COM.

No sequencing or retry decision is made here. The existing workflow selects
the operation; this check rejects scope drift and any attempt to replay a
submitted, unknown, failed or verified operation as a new pending write.
"""
    proof, results = _checked_results(task, plan_fingerprint)
    if proof['status'] == 'failed' or any(
            item['status'] in {'submitted', 'unknown', 'failed'} for item in results.values()):
        raise ValueError("Reconcile outstanding dispatch or failure before another task write")
    if not isinstance(operation, dict):
        raise ValueError("Exact pending task operation required before a write")
    sequence = operation.get("sequence")
    if type(sequence) is not int or sequence not in results:
        raise ValueError("Operation is outside the approved task")
    result = results[sequence]
    if operation != {"sequence": sequence, "activity": result["activity"]}:
        raise ValueError("Operation is outside the approved task")
    if result["status"] != "pending":
        raise ValueError("Reconcile the existing operation; completion evidence never authorizes replay")
    return deepcopy(result)


def bind_remote_statuses(tasks, remote_items, runbook_id):
    """Match owner-bound task and stage-parent IDs to Core's fresh list.

The workflow must obtain worker_journey_task_id for each exact catalog task
    from Core Run Book. ``runbook_id`` is the root list scope; Fusion task rows
    carry their immediate stage as ParentWorkerJourneyId, so that parent must be
    bound separately. Missing or ambiguous bindings require reconciliation.
"""
    if not isinstance(remote_items, list):
        raise ValueError("Core Run Book task items required")
    root_id = str(runbook_id)
    if not root_id.isdigit() or int(root_id) <= 0:
        raise ValueError("Positive root Run Book list scope required")
    result, seen = [], set()
    for task in tasks:
        task_identity(task)
        ident = str(task.get("worker_journey_task_id", ""))
        parent_ident = str(task.get("parent_worker_journey_id", ""))
        if not ident.isdigit() or int(ident) <= 0 or ident in seen:
            raise ValueError("Unique worker_journey_task_id binding required; reconcile through Core Run Book")
        if not parent_ident.isdigit() or int(parent_ident) <= 0:
            raise ValueError("Stage-level parent_worker_journey_id binding required; reconcile through Core Run Book")
        seen.add(ident)
        matches = [item for item in remote_items if isinstance(item, dict)
                   and str(item.get("WorkerJourneyTaskId")) == ident]
        if (len(matches) != 1 or str(matches[0].get("ParentWorkerJourneyId")) != parent_ident
                or matches[0].get("Name") != task.get("task_name")
                or not isinstance(matches[0].get("Status"), str) or not matches[0]["Status"].strip()):
            raise ValueError("Fresh Run Book task does not match its bound identity")
        result.append({**deepcopy(task), "status": matches[0]["Status"]})
    return result
