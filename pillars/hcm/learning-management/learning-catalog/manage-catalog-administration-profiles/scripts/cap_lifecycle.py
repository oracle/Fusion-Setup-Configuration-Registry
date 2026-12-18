"""CAP lifecycle: private preview, exact approval, shared execution and readback.

No private HTTP/auth client. One CAP per attempt. Native status changes use
current eligibility and readback; deletion requires qualified owner evidence.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import timedelta
import json
import os
import cap_platform as platform_support
from pathlib import Path
import subprocess
import sys
import stat
import time
import tempfile
import uuid
from urllib.parse import unquote, quote

import cap_batch_update as base
import cap_create_handoff as common
import cap_security_handoff as private
import cap_workflow as workflow
from cap_profile_inspection import parent_key
import cap_lifecycle_policy as policy
import cap_lifecycle_inspection as inspection
import cap_lifecycle_completion as completion

CONTRACT = Path(__file__).resolve().parents[1] / "references/lifecycle-contract.json"


def fingerprint():
    contract = json.loads(CONTRACT.read_text())
    policy.require(contract.get("schema_version") == 1 and contract.get("route") == policy.ROUTE
        and contract.get("candidate_status_codes") == policy.STATES, "Lifecycle contract inventory is missing/stale")
    return policy.digest({"implementation": common.source_fingerprint(), "contract": contract})


def project_binding(project, state_hash):
    return policy.digest({"project_root": str(project), "state_sha256": state_hash})


@contextmanager
def profile_guard(lock):
    """Serialize journal creation/release across processes; no network lock."""
    fd = platform_support.open_file(lock.with_suffix(".guard"), os.O_RDWR | os.O_CREAT, private=True)
    try:
        info = os.fstat(fd)
        policy.require(stat.S_ISREG(info.st_mode) and platform_support.owned(lock.with_suffix(".guard"), private=True, info=info),
                       "Unsafe lifecycle journal guard", "artifact persistence")
        try:
            platform_support.lock_descriptor(fd)
        except BlockingIOError:
            raise policy.LifecycleError("Another lifecycle journal operation is running; resume reads later", "approval blocker") from None
        yield
    finally:
        os.close(fd)


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load(path):
    def pairs(values):
        result = {}
        for key, value in values:
            policy.require(key not in result, "Duplicate JSON field")
            result[key] = value
        return result
    return json.loads(private.read_private(path), object_pairs_hook=pairs,
                      parse_constant=lambda _: policy.require(False, "Nonfinite JSON is unsupported"))


def body(request, observed, evidence):
    number = request["number"]
    key, effective = parent_key({"@context": {"key": observed["canonical_key"]}}, number)
    policy.require(unquote(key) == observed["canonical_key"] and effective == observed["effective_date"], "Frozen canonical key/date changed")
    values = {"status": policy.STATES[request["operation"]]}
    if request["operation"] == "delete" and evidence is None:
        return values
    if request["operation"] == "delete" and evidence["usage"]["replacement_required"]:
        ident = observed["destination"]["baseline"].get("learningCatalogProfileId")
        policy.require(isinstance(ident, str) and ident.isdecimal() and int(ident) > 0, "Exact destination CAP ID unavailable")
        values["destinationProfileId"] = int(ident) if observed["destination_metadata"]["type"] == "integer" else ident
    return {"parts": [{"id": "details", "path": "/learningCatalogProfiles/" + observed["canonical_key"],
        "operation": "update", "effectiveOf": "RangeMode=UPDATE", "payload": values}]}


def prepare(request, evidence, *, project_root, private_output, get=None, now=None):
    now = now or policy.utc()
    read = inspection.request_read(request)
    project, state_hash = base.project_context(project_root, read)
    observed = inspection.inspect(request, get=get, now=now)
    decision = policy.assess(request, observed, evidence, now=now)
    if decision["status"] != "eligible":
        return {**decision, "observation": inspection.public(observed)}
    output = private.private_path(private_output, directory=True)
    paths = (output / "payload.json", output / "preview.json")
    policy.require(not any(p.exists() for p in paths), "Use an empty private lifecycle preparation directory")
    payload = body(request, observed, evidence)
    preview = {"schema_version": 1, "route": policy.ROUTE, "request": request, "observation": observed,
        "evidence": evidence, "decision": decision, "payload": payload, "payload_sha256": policy.digest(payload),
        "project_state_sha256": state_hash, "project_binding_sha256": project_binding(project, state_hash),
        "source_fingerprint": fingerprint(),
        "created_at": now.isoformat(), "expires_at": (now + timedelta(minutes=5)).isoformat(),
        "approval_instance": uuid.uuid4().hex, "approval": None, "write_eligible": False}
    retained = {"preview": preview, "preview_sha256": policy.digest(preview)}
    policy.require(len(encoded(payload)) <= private.MAX_SOURCE and len(encoded(retained)) <= private.MAX_SOURCE,
                   "Private lifecycle artifacts exceed the bounded source size")
    private.save_new(paths[0], encoded(payload))
    owned = paths[0].lstat()
    try:
        private.save_new(paths[1], encoded(retained))
    except BaseException:
        current = paths[0].lstat()
        if (current.st_dev, current.st_ino) == (owned.st_dev, owned.st_ino):
            paths[0].unlink()
        raise
    return {"status": "awaiting_exact_payload_approval", "route": policy.ROUTE,
        "preview_sha256": retained["preview_sha256"], "payload_sha256": preview["payload_sha256"],
        "operation": request["operation"], "before": decision["before"], "after": decision["after"],
        "write_eligible": False, "private_preview_saved": True,
        "next_action": "Review exact target, source/destination, private payload and impact; approve this preview immediately before submission"}


def retained(preview_path, project_root, *, approved_digest=None, for_submit=False, now=None):
    now = now or policy.utc()
    path = private.private_path(preview_path)
    result = load(path)
    p = result["preview"]
    policy.require(policy.digest(p) == result.get("preview_sha256") and p.get("route") == policy.ROUTE
        and type(p.get("schema_version")) is int and p["schema_version"] == 1
        and p.get("approval") is None and p.get("write_eligible") is False, "Lifecycle preview integrity/route invalid")
    read = inspection.request_read(p["request"])
    project, state_hash = base.project_context(project_root, read)
    policy.require(project_binding(project, p["project_state_sha256"]) == p["project_binding_sha256"],
                   "Original project binding changed")
    if for_submit:
        policy.require(state_hash == p["project_state_sha256"] and fingerprint() == p["source_fingerprint"],
                       "Implementation/project binding changed; prepare a new lifecycle preview")
    inspection.graph("lifecycle_submit" if for_submit else "lifecycle_verify")
    created, expires = policy.stamp(p["created_at"]), policy.stamp(p["expires_at"])
    policy.require(timedelta(0) < expires-created <= timedelta(minutes=5), "Invalid lifecycle preview lifetime")
    decision = policy.assess(p["request"], p["observation"], p["evidence"], now=created)
    policy.require(decision == p["decision"] and decision["status"] == "eligible", "Frozen lifecycle qualification changed")
    payload_path = path.parent / "payload.json"
    policy.require(private.read_private(payload_path) == encoded(body(p["request"], p["observation"], p["evidence"]))
        and load(payload_path) == p["payload"] and policy.digest(p["payload"]) == p["payload_sha256"], "Exact lifecycle payload changed")
    policy.require(isinstance(p["approval_instance"], str) and len(p["approval_instance"]) == 32
        and all(c in "0123456789abcdef" for c in p["approval_instance"]), "Invalid lifecycle approval instance")
    if for_submit:
        policy.require(policy.sha(approved_digest) and approved_digest == result["preview_sha256"], "Exact lifecycle approval digest required", "approval blocker")
        policy.require(created <= now < expires, "Lifecycle approval expired; reprepare and reapprove", "approval blocker")
    return project, path, result


def run_paths(project, p):
    folder = base.safe_path(project / "state/runs/cap-lifecycle", project)
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    target = policy.digest({"environment": p["observation"]["environment"], "number": p["request"]["number"], "route": policy.ROUTE})
    return folder / (target + ".lock.json"), folder / (p["approval_instance"] + ".attempt.json"), folder / (p["approval_instance"] + ".result.json")


def shared_post(p):
    """Call unchanged core CLI; no auth, HTTP, alternate key or retry here."""
    read = inspection.request_read(p["request"])
    workflow.configured_context(read)
    if p["decision"].get("qualification_mode") == "native_unused_delete":
        # Core owns OAuth and HTTP. --output exposes exact status without a core change.
        with tempfile.TemporaryDirectory(prefix="cap-delete-response-") as directory:
            output = Path(directory) / "response.json"
            command = [sys.executable, str(workflow.REPO / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"),
                read["host"] + workflow.ROOT_PATH + "/" + quote(p["observation"]["canonical_key"], safe=""),
                "--method", "PATCH", "--body", json.dumps(p["payload"]), "--output", str(output),
                "--timeout", "45", "--callback-timeout", "60", "--header", "Content-Type=application/json",
                "--header", "Effective-Of=RangeMode=UPDATE", "--header", "REST-Framework-Version=9"]
            response = subprocess.run(command, cwd=workflow.REPO, capture_output=True, text=True, timeout=90, check=False)
            policy.require(response.returncode == 0 and response.stdout.splitlines()[0:1] == ["HTTP 204"]
                and output.is_file() and output.read_bytes() == b"", "Delete response unconfirmed; never replay", "Fusion API")
            return {"delete_http_status": 204}
    command = [sys.executable, str(workflow.REPO / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"),
        read["host"] + base.BATCH_ROOT, "--method", "POST", "--raw", "--body",
        json.dumps(p["payload"], separators=(",", ":")), "--timeout", "45", "--callback-timeout", "60",
        "--header", "Content-Type=" + base.MEDIA_TYPE, "--header", "REST-Framework-Version=9"]
    try:
        result = subprocess.run(command, cwd=workflow.REPO, capture_output=True, text=True, timeout=90, check=False)
        policy.require(result.returncode == 0, "Shared lifecycle request failed or is uncertain", "transport/environment")
        return json.loads(result.stdout)
    except (subprocess.TimeoutExpired, ValueError):
        raise policy.LifecycleError("Shared lifecycle response is uncertain; do not replay", "transport/environment") from None


def response_summary(response, p):
    if p["decision"].get("qualification_mode") == "native_unused_delete":
        policy.require(response == {"delete_http_status": 204}, "Delete acknowledgement unconfirmed", "Fusion API")
        return {"status": "response_confirmed", "delete_http_status": 204, "readback_verified": False,
                "processing_complete": False, "migration_complete": False, "retry_allowed": False}
    policy.require(isinstance(response, dict) and set(response) == {"parts"}
        and isinstance(response["parts"], list) and len(response["parts"]) == 1, "Malformed lifecycle batch response", "Fusion API")
    actual, wanted = response["parts"][0], p["payload"]["parts"][0]
    policy.require(isinstance(actual, dict) and actual.get("id") == wanted["id"] and actual.get("operation") == "update"
        and not any(k in actual for k in ("error", "errors", "o:errorDetails")), "Lifecycle part failed or mismatched", "Fusion API")
    if "status" in actual:
        policy.require(type(actual["status"]) is int and 200 <= actual["status"] < 300, "Lifecycle part did not succeed", "Fusion API")
    base.item_path(actual.get("path"), p["request"]["host"], p["observation"]["canonical_key"])
    values = actual.get("payload")
    policy.require(isinstance(values, dict) and values.get("learningCatalogProfileNumber") == p["request"]["number"]
        and all(values.get(k) == v for k, v in wanted["payload"].items()), "Lifecycle response identity/state unconfirmed", "Fusion API")
    return {"status": "response_confirmed", "readback_verified": False, "processing_complete": False,
            "migration_complete": False, "retry_allowed": False}


def submit(*, preview_path, project_root, approved_preview_sha256, approve=False, post=None, get=None, now=None):
    policy.require(approve is True, "Explicit immediate approval of this exact lifecycle payload is required", "approval blocker")
    supplied_now = now
    now = now or policy.utc()
    project, path, envelope = retained(preview_path, project_root, approved_digest=approved_preview_sha256, for_submit=True, now=now)
    p = envelope["preview"]
    lock, attempt, receipt = run_paths(project, p)
    with profile_guard(lock):
        policy.require(not attempt.exists() and not lock.exists(),
                       "Existing lifecycle attempt must be reconciled; never replay", "approval blocker")
        # Reuse the declared preparation reader; a fresh read is not atomic protection.
        current = inspection.inspect(p["request"], get=get, now=now)
        for field in ("environment", "baseline", "canonical_key", "effective_date", "metadata_sha256", "destination"):
            policy.require(current.get(field) == p["observation"].get(field),
                           "CAP or metadata changed since approval; prepare and approve a new preview", "approval blocker")
        if p["decision"].get("qualification_mode") == "native_unused_delete":
            previous, latest = p["observation"]["usage_observation"], current["usage_observation"]
            policy.require(all(previous[k] == latest[k] for k in ("where_used_count", "metadata_sha256", "baseline_sha256")),
                           "CAP usage changed since approval; prepare a new preview", "approval blocker")
        checked_at = supplied_now if supplied_now is not None else policy.utc()
        decision = policy.assess(p["request"], current, p["evidence"], now=checked_at)
        policy.require(decision["status"] == "eligible",
                       "Lifecycle qualification expired or eligibility changed; reprepare with fresh evidence", "approval blocker")
        # Configuration, project/source binding and expiry can change during reads.
        retained(preview_path, project_root, approved_digest=approved_preview_sha256,
                 for_submit=True, now=checked_at)
        return attempt_submission(p, envelope, lock, attempt, receipt, post, checked_at)


def attempt_submission(p, envelope, lock, attempt, receipt, post, now):
    policy.require(not attempt.exists(), "This lifecycle approval already has an attempt; reconcile, never replay")
    policy.require(not lock.exists(), "Unresolved lifecycle attempt holds this CAP; resolve original evidence before a new proposal", "approval blocker")
    marker = {"status": "attempt_started", "preview_sha256": envelope["preview_sha256"],
              "payload_sha256": p["payload_sha256"], "attempted_at": now.isoformat(), "retry_allowed": False,
              "environment": p["observation"]["environment"], "operation": p["request"]["operation"],
              "task_code": workflow.CODE, "task_name": workflow.TASK}
    # A profile lock survives uncertainty and cannot be bypassed with a new nonce.
    base.save_new(lock, marker)
    try:
        base.save_new(attempt, marker)
    except BaseException:
        # No transport call occurred; retain the lock and report persistence failure.
        raise policy.LifecycleError("Lifecycle attempt persistence failed before execution; lock retained", "artifact persistence") from None
    try:
        result = response_summary((post or shared_post)(p), p)
    except BaseException:
        uncertain = {**marker, "status": "uncertain"}
        try:
            base.save_new(receipt, uncertain)
        except (OSError, ValueError):
            pass
        raise policy.LifecycleError("Lifecycle attempt failed or is uncertain; retain original artifacts and resume readback, never replay", "Fusion API") from None
    result = {**marker, **result}
    try:
        base.save_new(receipt, result)
    except (OSError, ValueError):
        result["warning"] = "Lifecycle response confirmed but receipt persistence failed; lock retained, do not resubmit"
    return {**result, "route": policy.ROUTE, "operation": p["request"]["operation"], "write_eligible": False}


def verify(*, preview_path, project_root, reports=None, get=None, now=None, deadline=None, clock=time.monotonic):
    now = now or policy.utc()
    project, path, envelope = retained(preview_path, project_root, now=now)
    p = envelope["preview"]
    lock, attempt, receipt_path = run_paths(project, p)
    receipt = common._json(receipt_path) if receipt_path.exists() else common._json(attempt) if attempt.exists() else None
    if receipt is not None:
        policy.require(receipt.get("preview_sha256") == envelope["preview_sha256"], "Lifecycle receipt does not match preview")
    request = {k: v for k, v in p["request"].items() if k not in {"expected_state", "destination_number"}}
    current = None
    read_failed = False
    try:
        current = inspection.inspect(request, get=get, now=now, branch="lifecycle_verify",
            allow_absent=p["decision"].get("qualification_mode") == "native_unused_delete")
    except (ValueError, KeyError, TypeError, OSError):
        # For deletion a qualified positive product/job report can confirm a hidden
        # source. Absence alone never turns this failure into deletion success.
        read_failed = True
    if deadline is not None and clock() >= deadline:
        return {"status": "timed_out", "failure_class": "process timeout", "route": policy.ROUTE,
            "operation": p["request"]["operation"], "environment": p["observation"]["environment"],
            "preview_sha256": envelope["preview_sha256"], "write_eligible": False, "retry_allowed": False,
            "next_action": "Late readback was not used; resume this original attempt with declared reads"}
    result = completion.assess(envelope, receipt, current, reports, now=now)
    result["readback_unavailable"] = read_failed
    if result["status"] == "verified" or result.get("safe_for_new_proposal"):
        with profile_guard(lock):
            if lock.exists():
                marker = common._json(lock)
                policy.require(marker.get("preview_sha256") == envelope["preview_sha256"], "Another lifecycle instance holds this profile lock")
                # Journal resolution precedes lock release; other processes share this guard.
                verified_path = base.safe_path(attempt.with_suffix(".resolution.json"), project)
                if not verified_path.exists():
                    base.save_new(verified_path, result)
                else:
                    policy.require(common._json(verified_path)["preview_sha256"] == envelope["preview_sha256"], "Resolution receipt changed")
                lock.unlink()
    return result


def monitor(*, preview_path, project_root, reports=None, get=None, max_samples=10, timeout_seconds=300,
            interval_seconds=30, clock=time.monotonic, sleep=time.sleep, now=None):
    """Bounded selected readback only; no ESS/action calls or mutation retries."""
    policy.require(type(max_samples) is int and 1 <= max_samples <= 20
        and type(timeout_seconds) in (int, float) and 0 < timeout_seconds <= 300
        and type(interval_seconds) in (int, float) and 15 <= interval_seconds <= 60, "Invalid lifecycle monitoring bounds")
    started = clock()
    samples = 0
    last = None
    def bounded_get(read, path, query, timeout):
        remaining = timeout_seconds - (clock() - started)
        policy.require(remaining >= 1, "Lifecycle monitoring deadline reached", "process timeout")
        result = (get or workflow.shared_get)(read, path, query, min(timeout, remaining))
        policy.require(clock() - started < timeout_seconds, "Lifecycle monitoring deadline reached", "process timeout")
        return result
    while samples < max_samples and clock() - started < timeout_seconds:
        last = verify(preview_path=preview_path, project_root=project_root, get=bounded_get,
                      reports=reports() if callable(reports) else reports, now=now,
                      deadline=started + timeout_seconds, clock=clock)
        samples += 1
        if last["status"] != "pending":
            return {**last, "sample_count": samples, "elapsed_seconds": round(clock() - started, 3)}
        remaining = timeout_seconds - (clock() - started)
        if samples >= max_samples or remaining <= interval_seconds:
            break
        sleep(interval_seconds)
    return {"status": "timed_out", "failure_class": "process timeout", "route": policy.ROUTE,
        "sample_count": samples, "elapsed_seconds": round(clock() - started, 3), "last_outcome": last,
        "write_eligible": False, "retry_allowed": False,
        "next_action": "Resume the original preview/attempt with supported status evidence; no new mutation"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "prepare", "submit", "verify", "resume", "monitor"))
    parser.add_argument("--request-file", type=Path)
    parser.add_argument("--evidence-file", type=Path)
    parser.add_argument("--reports-file", type=Path)
    parser.add_argument("--private-output", type=Path)
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--approved-preview-sha256")
    parser.add_argument("--approve", action="store_true")
    parser.add_argument("--execute-read", action="store_true")
    parser.add_argument("--max-samples", type=int, default=10)
    parser.add_argument("--timeout-seconds", type=float, default=300)
    parser.add_argument("--interval-seconds", type=float, default=30)
    args = parser.parse_args(argv)
    try:
        if args.action != "submit":
            policy.require(args.execute_read, "Routed lifecycle read authorization required", "approval blocker")
        if args.action in {"inspect", "prepare"}:
            request = load(args.request_file)
            evidence = load(args.evidence_file) if args.evidence_file else None
        if args.action == "inspect":
            observed = inspection.inspect(request)
            if args.private_output is not None:
                output = private.private_path(args.private_output, directory=True)
                private.save_new(output / "inspection.json", encoded(observed))
            result = {"observation": inspection.public(observed), "assessment": policy.assess(request, observed, evidence)}
        elif args.action == "prepare":
            result = prepare(request, evidence, project_root=args.project_root, private_output=args.private_output)
        elif args.action == "submit":
            result = submit(preview_path=args.preview, project_root=args.project_root,
                approved_preview_sha256=args.approved_preview_sha256, approve=args.approve)
        elif args.action == "monitor":
            result = monitor(preview_path=args.preview, project_root=args.project_root,
                reports=(lambda: load(args.reports_file)) if args.reports_file else None,
                max_samples=args.max_samples, timeout_seconds=args.timeout_seconds, interval_seconds=args.interval_seconds)
        else:
            result = verify(preview_path=args.preview, project_root=args.project_root,
                            reports=load(args.reports_file) if args.reports_file else None)
        terminal = "CAP-LIFES-DONE" if args.action == "submit" else "CAP-LIFE-READY" if args.action in {"inspect", "prepare"} else "CAP-LIFEV-DONE"
        result.update(task_code=workflow.CODE, task_name=workflow.TASK, terminal_node=terminal)
        print(json.dumps(result, indent=2, allow_nan=False))
        status = result.get("status", result.get("assessment", {}).get("status"))
        return 0 if status in {"eligible", "no_op", "awaiting_exact_payload_approval", "response_confirmed", "verified"} else 2
    except (ValueError, KeyError, TypeError, AttributeError, OSError, KeyboardInterrupt) as exc:
        print(json.dumps({"status": "stopped" if isinstance(exc, KeyboardInterrupt) else "blocked_or_uncertain" if args.action == "submit" else "blocked",
            "failure_class": "process timeout" if isinstance(exc, KeyboardInterrupt) else getattr(exc, "failure_class", "input validation"),
            "message": str(exc) if isinstance(exc, policy.LifecycleError) else "Lifecycle input, contract or artifact check failed; inspect retained evidence and never replay an uncertain write",
            "task_code": workflow.CODE, "task_name": workflow.TASK,
            "write_eligible": False, "retry_allowed": False}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
