#!/usr/bin/env python3
"""Opt-in, read-only worker selection for a bound Learning Resources test runbook."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

PARENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PARENT / "manage-instructors/scripts"))
from instructor_workflow import (SharedReads, ROOT, FINDER, FIELDS, collect_pages,
                                 person_query, read_readiness)
from instructor_validation import (InstructorError, ensure_no_existing, fail,
                                   fingerprint, person_view, resolve_exact)


def validate_binding(project, environment, origin, runbook, automatic, selection):
    if automatic is not True or selection != "first-eligible":
        fail("selection_required", "Explicit automatic test mode and first-eligible selection are required.")
    if not environment or not origin or not runbook:
        fail("target_mismatch", "Confirm the environment, origin and active runbook.")
    state = json.loads((project / "state/project-state.json").read_text(encoding="utf-8"))
    control = state.get("runbook_control", {})
    if (control.get("status") != "active" or str(control.get("active_runbook_ref")) != runbook
            or control.get("server_url", "").rstrip("/") != origin.rstrip("/")):
        fail("target_mismatch", "Project is not bound to the selected active runbook and origin.")
    plan = json.loads((project / "artifacts/shared/runbook/current/runbook-plan.json").read_text(encoding="utf-8"))
    if not any(t.get("task_id") == "CUSTOM_MANAGE_INSTRUCTORS" and
               t.get("skill_path") == "pillars/hcm/learning-management/learning-resources/manage-instructors/SKILL.md"
               for t in plan.get("tasks", []) if isinstance(t, dict)):
        fail("catalog_mismatch", "The bound plan must include the Learning Resources instructor task.")
    return {"projectId": state["project_id"], "runbook": runbook,
            "environment": environment, "origin": origin.rstrip("/"),
            "mode": "automatic-test", "selectionRule": selection,
            "planFingerprint": fingerprint(plan)}


def discover(reader, context, *, discovery_source="finder", clock=time.monotonic):
    """Inspect at most 20 returned candidates in 120 seconds; never claim a full roster."""
    if discovery_source not in {"finder", "collection"}:
        fail("input_validation", "Select a declared discovery source.")
    context = {**context, "discoverySource": discovery_source}
    read_readiness(reader, context["environment"], "lookup")
    started = clock()
    def get(resource, query, timeout=60):
        remaining = 120 - (clock() - started)
        if remaining <= 0:
            fail("process_timeout", "Automatic worker discovery reached its time bound; no selection.")
        return reader.get(resource, query, min(timeout, remaining))

    offset, checked, skipped, seen, pages = 0, 0, 0, set(), set()
    while checked < 20:
        size = min(5, 20 - checked)
        query = {"fields": FIELDS, "onlyData": "true", "limit": size, "offset": offset}
        if discovery_source == "finder":
            query["finder"] = FINDER
        body = get("people", query)
        items = body.get("items")
        if (not isinstance(items, list) or type(body.get("hasMore")) is not bool
                or body.get("offset", offset) != offset or len(items) > size):
            fail("partial", "Invalid worker pagination; no automatic selection.")
        digest = fingerprint(items)
        if (items and digest in pages) or (not items and body["hasMore"]):
            fail("partial", "Repeated or empty nonterminal worker page; no selection.")
        pages.add(digest)
        # Validate the complete returned page before considering its first candidate.
        candidates = [person_view(item) for item in items]
        if len({p["PersonId"] for p in candidates}) != len(candidates):
            fail("ambiguous", "Repeated worker identity in one page; no selection.")
        for candidate in candidates:
            checked += 1
            pid = candidate["PersonId"]
            if pid in seen:
                fail("partial", "Worker identities overlap across pages; no selection.")
            seen.add(pid)
            if candidate["AssignmentStatusType"] not in {"ACTIVE", "SUSPENDED", "INACTIVE"}:
                fail("fusion_api", "Worker eligibility is missing or outside the declared finder contract.")
            if candidate["AssignmentStatusType"] != "ACTIVE":
                skipped += 1
                continue
            exact = collect_pages(get, "people", person_query("person_id", pid), key="PersonId")
            person = resolve_exact({"kind": "person_id", "value": pid}, exact["items"], complete=exact["complete"])
            duplicates = collect_pages(get, "instructors", {"q": "personId=" + pid, "onlyData": "true"}, key="instructorId")
            try:
                ensure_no_existing(pid, duplicates["items"], complete=duplicates["complete"])
            except InstructorError as error:
                if error.code != "duplicate":
                    raise
                skipped += 1
                continue
            return {"status": "selected_for_test_proposal", "context": context,
                    "person": person, "checkedCandidates": checked, "skippedCandidates": skipped,
                    "selectionBasis": "first eligible in this bounded server-returned order",
                    "fullRosterScanned": False, "createReady": False, "uploadApproved": False}
        if not body["hasMore"]:
            return {"status": "no_candidates_returned" if checked == 0 else "no_eligible_candidate", "context": context,
                    "checkedCandidates": checked, "skippedCandidates": skipped,
                    "fullRosterScanned": False, "finderResultsExhausted": True,
                    "createReady": False, "uploadApproved": False}
        offset += len(items)
    return {"status": "candidate_limit", "context": context, "checkedCandidates": checked,
            "fullRosterScanned": False, "createReady": False, "uploadApproved": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--expected-environment", required=True)
    parser.add_argument("--expected-origin", required=True)
    parser.add_argument("--runbook", required=True)
    parser.add_argument("--automatic-test-mode", action="store_true")
    parser.add_argument("--selection", choices=["first-eligible"])
    parser.add_argument("--discovery-source", choices=["finder", "collection"], default="finder")
    parser.add_argument("--properties", type=Path, default=ROOT / "core/auth/fusionEnv.properties")
    args = parser.parse_args(argv)
    try:
        context = validate_binding(args.project_root, args.expected_environment, args.expected_origin,
                                   args.runbook, args.automatic_test_mode, args.selection)
        result = discover(SharedReads(args.properties, args.expected_origin), context,
                          discovery_source=args.discovery_source)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "selected_for_test_proposal" else 2
    except InstructorError as error:
        print(json.dumps({"status": "blocked", "failure_class": error.code, "message": str(error), "createReady": False}))
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        print(json.dumps({"status": "blocked", "failure_class": "input_or_artifact",
                          "message": "Invalid binding or incomplete read; no selection.", "createReady": False}))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
