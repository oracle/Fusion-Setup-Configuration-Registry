"""ORA_PERSON only: shared GET discovery, private preview, approved add/remove.

Python 3.11+. No private HTTP client, file-source or root mutations.
CLI outputs counts/status only; candidate and approval details stay private.
"""
from __future__ import annotations

import argparse
from datetime import timedelta
import json
import os
import cap_platform as platform_support
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import unquote, quote

import cap_batch_update as base
import cap_create_handoff as common
import cap_read
import cap_metadata_summary
import cap_workflow as workflow
from cap_profile_inspection import child_identity, child_names, parent_key

ROUTE = "cap-direct-person-v1"
PEOPLE = "/hcmRestApi/resources/11.13.18.05/workersLov"
FIELDS = ("criteriaId", "sourceType", "sourceId")
ROOT_FIELDS = ("learningCatalogProfileNumber", "name", "description", "status", "visibility", "isSystemDefault")
require = base.require


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{1,30}", value)
            and int(value) > 0, "A canonical positive person identifier is required")
    return value


def ready(request):
    require(isinstance(request, dict) and set(request) <= {
        "mode", "number", "host", "confirmed_host", "environment", "headers", "person", "operation", "criteria_id"},
        "Only direct-person input and a confirmed CAP target are supported")
    operation = request.get('operation', 'add_person')
    require(operation in {'add_person', 'remove_person'}, 'Unsupported contributor operation')
    if operation == 'remove_person':
        key = request.get('criteria_id')
        require(isinstance(key, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,200}', key),
                'Exact safe criterion identity required')
    else:
        require('criteria_id' not in request, 'Addition must not supply a criterion identity')
    read = {k: v for k, v in request.items() if k not in {'person', 'operation', 'criteria_id'}}
    workflow.validate_read_request(read)
    require(read.get("mode") == "exact" and "number" in read, "Select a stable CAP number")
    nodes = {n["id"]: n for n in workflow.shared_plan()["task"]["nodes"]}
    current = nodes["CAP-SELECT"]["transitions"].get("person_remove" if operation == 'remove_person' else "person_add")
    for node in ("CAP-PERSON-INPUT", "CAP-PERSON-OBSERVE", "CAP-PERSON-DESIGN", "CAP-PERSON-READY"):
        require(current == node and node in nodes, "Direct-person compiled route is missing")
        current = nodes[node]["transitions"].get("passed")
    require(nodes["CAP-PERSON-READY"]["action_type"] == "terminal", "Preparation must stop for approval")
    workflow.configured_context(read)
    person = request.get("person")
    require(isinstance(person, dict) and set(person) == {"kind", "value"}, "One explicit person selector required")
    require(person["kind"] in {"person_id", "person_number", "full_name", "partial_name"},
            "Email/file selectors are deferred")
    value = person["value"]
    require(isinstance(value, str) and value.strip() == value and 0 < len(value) <= 250
            and not any(c in value for c in ";,=\r\n\x00") and all(ord(c) >= 32 for c in value),
            "Unsafe or empty person search; use a stable identifier")
    if person["kind"] == "person_id":
        identifier(value)
    require(operation != 'remove_person' or person['kind'] == 'person_id',
            'Removal requires the exact baseline person ID, not a name search')
    return read


def bounded_get(read, get=None):
    start = time.monotonic()
    def fetch(path, query):
        remaining = 180 - (time.monotonic() - start)
        require(remaining > 1, "Contributor inspection deadline reached")
        result = (get or workflow.shared_get)(read, path, query, min(remaining, 45))
        require(time.monotonic() - start < 180, "Contributor inspection deadline exceeded")
        return result
    return fetch


def pages(fetch, path, fields, key, extra=None):
    # The listing collector owns bounds, identity/loop checks and honest partials.
    def page(query, remaining):
        result = fetch(path, {**query, **(extra or {})})
        if isinstance(result, dict) and isinstance(result.get("items"), list):
            result = {**result, "items": [dict(r) if isinstance(r, dict) else r for r in result["items"]]}
            for row in result["items"]:
                if isinstance(row, dict) and type(row.get(key)) is int:
                    row[key] = str(row[key])
        return result
    result = cap_read.collect_listing(page, {"onlyData": "true", "fields": ",".join(fields)},
        identity_fields=(key,), fields=list(fields))
    if not result["pagination_completed"]:
        # Collector codes are fixed local diagnostics, never person/API content.
        code = result.get("errors", [{}])[0].get("code", "unknown")
        raise base.BatchError("Incomplete collection (" + code + "); absence/uniqueness is not established",
                              "transport/environment" if code.startswith("fetch_") else "catalog_mismatch")
    return result["items"]


def inspect_lookup_contract(request, *, get=None):
    """Metadata-only specialization of the declared person observation step.

    Never searches people, prepares a payload or enables an email selector.
    """
    read = ready(request)
    fetch = bounded_get(read, get)
    description = cap_read.resource_description(fetch(PEOPLE + '/describe', {}), 'workersLov')
    return {'status': 'metadata_observed', 'environment': read['environment'],
            'host': read['host'], 'metadata': cap_metadata_summary.summarize(description),
            'writeEligible': False, 'emailResolutionEnabled': False}


def people(request, fetch):
    person = request["person"]
    finder = ("findByWord;AssignmentType=E C N,PrimaryAssignmentOnly=true,"
              "AssignmentStatusType=ACTIVE SUSPENDED,DataSecurityPrivilege=PublicPerson,"
              "FilterAttributes=DisplayName AssignmentName PersonNumber,EffectiveDate="
              + base.now_utc().date().isoformat())
    extra = {"finder": finder + (",SearchTerms=" + person["value"] if person["kind"] != "person_id" else "")}
    if person["kind"] == "person_id":
        extra["q"] = "PersonId=" + identifier(person["value"])
    rows = pages(fetch, PEOPLE, ("PersonId", "DisplayName", "PersonNumber"), "PersonId", extra)
    for row in rows:
        identifier(row.get("PersonId"))
    if person["kind"] == "partial_name":
        return rows
    field = {"person_id": "PersonId", "person_number": "PersonNumber", "full_name": "DisplayName"}[person["kind"]]
    return [r for r in rows if r.get(field) == person["value"]]


def inspect(request, *, get=None):
    read = ready(request)
    fetch = bounded_get(read, get)
    removing = request.get('operation') == 'remove_person'
    candidates = [{'PersonId': request['person']['value']}] if removing else people(request, fetch)
    if request["person"]["kind"] == "partial_name" or len(candidates) != 1:
        return {"status": "selection_required" if candidates else "no_accessible_match",
                "candidates": candidates, "writeEligible": False}
    root = cap_read.resource_description(fetch(workflow.ROOT_PATH + "/describe", {}), "learningCatalogProfiles")
    cap_read.validate_metadata(root, "learningCatalogProfileNumber", ["learningCatalogProfileNumber", "name"])
    require("contributorCriteria" in child_names(root), "Contributor resource not advertised")
    found = cap_read.collect_exact(lambda q: fetch(workflow.ROOT_PATH, q),
        {"onlyData": "false", "fields": ",".join(ROOT_FIELDS),
         "q": cap_read.exact_query("learningCatalogProfileNumber", read["number"])},
        selector_field="learningCatalogProfileNumber", value=read["number"],
        identity_fields=("learningCatalogProfileNumber",))
    require(found["status"] == "matched", "Unique accessible CAP required")
    row = found["matches"][0]
    require(all(f in row for f in ROOT_FIELDS), "Incomplete root preservation baseline")
    require(row.get("isSystemDefault") == "N" and row.get("status") == "ORA_ACTIVE",
            "This delivery supports only active non-default CAPs")
    key, effective = parent_key(row, read["number"])
    links = [l for l in row.get("@context", {}).get("links", []) if isinstance(l, dict) and l.get("rel") in {"self", "canonical"}]
    require(links, "Canonical parent link is required")
    for link in links:
        base.item_path(link.get("href"), read["host"], unquote(key))
    path = workflow.ROOT_PATH + "/" + key + "/child/contributorCriteria"
    desc = cap_read.resource_description(fetch(path + "/describe", {}), "contributorCriteria")
    child_identity(desc, "contributorCriteria")
    require(any(a.get("method") == ('DELETE' if removing else 'POST')
                for a in desc.get('item' if removing else 'collection', {}).get('actions', [])),
            'Requested contributor method not advertised')
    attrs = {a["name"]: a for a in desc["attributes"]}
    for field in (() if removing else ("sourceType", "sourceId")):
        a = attrs.get(field, {})
        require(a.get("type") == "string" and a.get("updatable") is True
                and a.get("allowChanges") in {"always", "inCreate"}, "Contributor create field not writable")
    required = [a for a in attrs.values() if a.get("required") is True
                and a.get("updatable") is True and a.get("allowChanges") in {"always", "inCreate"}]
    require(removing or all(a["name"] in {"sourceType", "sourceId"} or a.get("defaultValue") is not None for a in required),
            "Additional mandatory contributor input is unresolved")
    rows = pages(fetch, path, FIELDS, "criteriaId")
    pid = candidates[0]["PersonId"]
    matches = [r for r in rows if r.get("sourceType") == "ORA_PERSON" and r.get("sourceId") == pid]
    require(len(matches) <= 1, "Duplicate individual criteria require reconciliation")
    if removing:
        keyed = [r for r in rows if r.get('criteriaId') == request['criteria_id']]
        require(not keyed or (len(keyed) == 1 and keyed == matches), 'Criterion/person identity mismatch')
        require(not matches or matches[0]['criteriaId'] == request['criteria_id'], 'Person has a different criterion; reselect')
    return {"status": ("ready_for_preparation" if matches else "no_op") if removing else ("no_op" if matches else "ready_for_preparation"), "request": request,
            "person": candidates[0], "canonicalKey": unquote(key), "effectiveDate": effective,
            "baseline": {f: row[f] for f in ROOT_FIELDS}, "criteria": rows,
            "observedAt": base.now_utc().isoformat(), "writeEligible": False}


def private_path(path):
    p = Path(path).absolute()
    require(not any(x.is_symlink() for x in (p, *p.parents)), "Private paths must not use symlinks")
    require(not common._inside(p, workflow.REPO), "Person artifacts must remain outside the repository/project")
    return p


def private_file(path):
    p = private_path(path)
    require(p.is_file() and platform_support.owned(p, private=True),
            "Private file must be owner-only")
    require(platform_support.owned(p.parent, private=True),
            "Private artifact directory must be owner-only")
    return p


def binding(project, read):
    project, state_hash = base.project_context(project, read)
    guard = common._shared_module("cap_person_runbook_guard", "core/runbook/scripts/runbook_guard.py")
    current = guard.require_project_runbook(project)
    require(current["serverUrl"] == guard.server_identity(read["host"]), "Project Run Book target mismatch")
    return project, base.digest({"state": state_hash, "binding": current})


def body(observed):
    pid = identifier(observed["person"]["PersonId"])
    key, _ = parent_key({"@context": {"key": observed["canonicalKey"]}}, observed["request"]["number"])
    if observed['request'].get('operation') == 'remove_person':
        criterion = observed['request']['criteria_id']
        require(any(r.get('criteriaId') == criterion and r.get('sourceType') == 'ORA_PERSON'
                    and r.get('sourceId') == pid for r in observed['criteria']), 'Exact removal baseline required')
        return {'parts': [{'id':'person', 'path':'/learningCatalogProfiles/' + unquote(key)
                + '/child/contributorCriteria/' + quote(criterion, safe=''), 'operation':'delete', 'payload':{}}]}
    return {"parts": [{"id": "person", "path": "/learningCatalogProfiles/" + unquote(key) + "/child/contributorCriteria",
                       "operation": "create", "payload": {"sourceType": "ORA_PERSON", "sourceId": pid}}]}


def prepare(request, *, project_root, output_dir, privileges, get=None):
    read = ready(request)
    _, binding_hash = binding(project_root, read)
    environment = {"name": read["environment"], "host": read["host"]}
    operation = request.get('operation', 'add_person')
    base.privilege_check(privileges, environment, operation)
    require(operation == 'remove_person' or privileges.get("personSelectionAssessed") is True, "Assess acting-user person-selection access")
    observed = inspect(request, get=get)
    if observed["status"] != "ready_for_preparation":
        return observed
    output = private_path(output_dir)
    require(not output.exists(), "Use a new private preparation directory")
    platform_support.mkdir_private(output)
    now = base.now_utc()
    preview = {"route": ROUTE, "operation": operation, "environment": environment,
        "observed": observed, "payload": body(observed), "privileges": privileges,
        "bindingHash": binding_hash, "sourceFingerprint": common.source_fingerprint(),
        "createdAt": now.isoformat(), "expiresAt": (now + timedelta(minutes=30)).isoformat(),
        "writeEligible": False, "approval": None}
    base.save_new(output / "payload.json", preview["payload"])
    base.save_new(output / "preview.json", {"preview": preview, "sha256": base.digest(preview)})
    return {"status": "awaiting_exact_payload_approval", "previewSha256": base.digest(preview),
            "payloadSha256": base.digest(preview["payload"]), "writeEligible": False}


def retained(path, project_root, approved_digest=None):
    path = private_file(path)
    saved = common._json(path)
    p = saved["preview"]
    require(base.digest(p) == saved["sha256"], "Preview integrity mismatch")
    require(p.get("route") == ROUTE and p.get("operation") in {'add_person','remove_person'}
            and p.get("approval") is None and p.get("writeEligible") is False, "Wrong approval route")
    read = ready(p["observed"]["request"])
    require(p['operation'] == p['observed']['request'].get('operation','add_person'), 'Operation changed')
    project, binding_hash = binding(project_root, read)
    require(p["environment"] == {"name": read["environment"], "host": read["host"]}
            and p["bindingHash"] == binding_hash, "Target or project binding changed")
    require(p["payload"] == body(p["observed"]) == common._json(private_file(path.parent / "payload.json")),
            "Person payload changed")
    if approved_digest is not None:
        require(approved_digest == saved["sha256"], "Approval does not match exact preview")
        require(p["sourceFingerprint"] == common.source_fingerprint(), "Implementation changed; reprepare")
        created, expires = base.timestamp(p["createdAt"]), base.timestamp(p["expiresAt"])
        require(created <= base.now_utc() < expires and timedelta(0) < expires-created <= timedelta(minutes=30),
                "Preview expired or invalid")
        require(created-timedelta(minutes=3) <= base.timestamp(p["observed"]["observedAt"]) <= created,
                "Stale observation")
        base.privilege_check(p["privileges"], p["environment"], p['operation'])
        require(p['operation'] == 'remove_person' or p["privileges"].get("personSelectionAssessed") is True, "Missing person-selection assessment")
    return project, path, p


def shared_post(preview, payload_path):
    read = ready(preview["observed"]["request"])
    command = [sys.executable, str(workflow.REPO / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"),
        read["host"] + base.BATCH_ROOT, "--method", "POST", "--raw", "--body-file", str(private_file(payload_path)),
        "--timeout", "45", "--callback-timeout", "60"]
    for k, v in {"Content-Type": base.MEDIA_TYPE, "REST-Framework-Version": "9", **read.get("headers", {})}.items():
        command.extend(["--header", k + "=" + v])
    result = subprocess.run(command, cwd=workflow.REPO, capture_output=True, text=True, timeout=90, check=False)
    require(result.returncode == 0, "Shared request rejected or uncertain; reconcile before retry")
    return json.loads(result.stdout)


def response_summary(response, p):
    require(isinstance(response, dict) and isinstance(response.get("parts"), list) and len(response["parts"]) == 1,
            "Unexpected contributor response envelope")
    part = response["parts"][0]
    if p['operation'] == 'remove_person':
        expected = p['payload']['parts'][0]
        require(part.get('id') == expected['id'] and part.get('operation') == 'delete'
                and part.get('path') == expected['path']
                and not any(k in part for k in ('error','errors','o:errorDetails')),
                'Removal response identity/error mismatch')
        require(type(part.get('status')) is int and 200 <= part['status'] < 300,
                'Explicit successful removal part status required; otherwise reconcile')
        return {'status':'removal_accepted_readback_pending','criterionId':p['observed']['request']['criteria_id'],
                'membershipVerified':False,'processingComplete':False,'retryAllowed':False}
    require(part.get("id") == "person" and part.get("operation") == "create"
            and not any(k in part for k in ("error", "errors", "o:errorDetails")), "Contributor part failed")
    if "status" in part:
        require(type(part["status"]) is int and 200 <= part["status"] < 300, "Contributor part rejected")
    path = part.get("path", "")
    suffix = "/child/contributorCriteria"
    require(isinstance(path, str) and path.endswith(suffix), "Unexpected child response path")
    base.item_path(path[:-len(suffix)], p["environment"]["host"], p["observed"]["canonicalKey"])
    row = part.get("payload", {})
    require(row.get("sourceType") == "ORA_PERSON" and row.get("sourceId") == p["observed"]["person"]["PersonId"],
            "Returned person does not match approval")
    require(isinstance(row.get("criteriaId"), str) and row["criteriaId"], "Missing generated criterion identity")
    return {"status": "criterion_saved_readback_pending", "criterionId": row["criteriaId"],
            "membershipVerified": False, "processingComplete": False, "retryAllowed": False}


def submit(*, preview_path, project_root, approved_preview_sha256, approve=False, post=None, get=None):
    require(approve is True, "Exact immediate contributor approval required")
    project, path, p = retained(preview_path, project_root, approved_preview_sha256)
    current = inspect(p["observed"]["request"], get=get)
    require(current["status"] == "ready_for_preparation" and current["person"] == p["observed"]["person"]
            and current["baseline"] == p["observed"]["baseline"]
            and current["canonicalKey"] == p["observed"]["canonicalKey"]
            and sorted(current["criteria"], key=lambda r: r["criteriaId"]) == sorted(p["observed"]["criteria"], key=lambda r: r["criteriaId"]),
            "Baseline or membership changed after approval; do not submit")
    key = base.digest({"target": p["environment"], "payload": p["payload"], "route": ROUTE})
    folder = base.safe_path(project / "state/runs/cap-direct-person", project)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    base.save_new(folder / (key + ".attempt.json"), {"status": "attempt_started", "previewSha256": approved_preview_sha256,
        "payloadSha256": base.digest(p["payload"]), "retryAllowed": False, "recordedAt": base.now_utc().isoformat()})
    try:
        result = response_summary((post or shared_post)(p, path.parent / "payload.json"), p)
        base.save_new(path.parent / "submission.json", result)
    except BaseException:
        # Even a receipt failure after acceptance must never trigger replay.
        raise base.BatchError("Contributor attempt failed or is uncertain; durable marker retained. Read back before any new action.") from None
    public = {k: v for k, v in result.items() if k != "criterionId"}
    try:
        base.save_new(folder / (key + ".result.json"), public)
    except OSError:
        public["warning"] = "Criterion response saved privately; project receipt failed. Do not resubmit."
    return public


def verify(*, preview_path, project_root, get=None):
    _, path, p = retained(preview_path, project_root)
    request = {**p["observed"]["request"], "person": {"kind": "person_id", "value": p["observed"]["person"]["PersonId"]}}
    current = inspect(request, get=get)
    if p['operation'] == 'remove_person':
        removed = p['observed']['request']['criteria_id']
        remaining = [r for r in p['observed']['criteria'] if r['criteriaId'] != removed]
        preserved = current['baseline'] == p['observed']['baseline'] and all(r in current['criteria'] for r in remaining)
        absent = current['status'] == 'no_op'
        return {'status':'criterion_absent_membership_unverified' if absent and preserved else 'pending_or_changed',
                'criterionRemovalObserved':absent,'baselinePreserved':preserved,
                'membershipVerified':False,'processingComplete':False,'personaAccessVerified':False,
                'writeEligible':False,'retryAllowed':False,
                'limitations':['Account-visible criterion absence is not proof of revoked access or completed processing',
                               'Other contributor sources and override access may remain']}
    require(current["status"] == "no_op", "Individual criterion not uniquely confirmed")
    row = next(r for r in current["criteria"] if r.get("sourceType") == "ORA_PERSON" and r.get("sourceId") == request["person"]["value"])
    receipt_path = path.parent / "submission.json"
    receipt = common._json(private_file(receipt_path)) if receipt_path.exists() else None
    require(receipt is None or row["criteriaId"] == receipt["criterionId"], "Readback criterion differs from submission")
    require(current["baseline"] == p["observed"]["baseline"], "Unrelated root fields changed; investigate concurrent changes")
    require(all(r in current["criteria"] for r in p["observed"]["criteria"]), "Existing criteria changed")
    from cap_completion import verification_link
    return {"status": "criterion_verified_membership_unverified", "criterionVerified": True,
            "verification_link": verification_link(request.get("host")),
            "submissionReceiptAvailable": receipt is not None, "rootPreserved": True,
            "baselineFieldsCompared": list(ROOT_FIELDS),
            "membershipVerified": False, "processingComplete": False, "retryAllowed": False,
            "limitations": ["Account-visible current state, not execution attribution without receipt",
                           "Effective membership and persona access need their own verified public contract"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("inspect", "prepare", "submit", "verify"))
    parser.add_argument("--request-file", type=Path)
    parser.add_argument("--private-output", type=Path)
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--privileges", type=Path)
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--approved-preview-sha256")
    parser.add_argument("--approve", action="store_true")
    parser.add_argument("--execute-read", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.operation in {"inspect", "prepare", "verify"}:
            require(args.execute_read, "Routed read authorization required")
        if args.operation in {"inspect", "prepare"}:
            request = common._json(private_file(args.request_file))
        if args.operation == "inspect":
            result = inspect(request)
            output = private_path(args.private_output)
            require(output.parent.is_dir() and output.parent.stat().st_mode & 0o077 == 0, "Use an owner-only output directory")
            base.save_new(output, result)
            result = {"status": result["status"], "candidateCount": len(result.get("candidates", [])), "writeEligible": False}
        elif args.operation == "prepare":
            result = prepare(request, project_root=args.project_root, output_dir=args.private_output,
                             privileges=common._json(args.privileges))
            result = {k: v for k, v in result.items() if k in {"status", "previewSha256", "payloadSha256", "writeEligible"}}
        elif args.operation == "submit":
            result = submit(preview_path=args.preview, project_root=args.project_root,
                            approved_preview_sha256=args.approved_preview_sha256, approve=args.approve)
        else:
            result = verify(preview_path=args.preview, project_root=args.project_root)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, TypeError, KeyError, OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "blocked_or_uncertain" if args.operation == "submit" else "blocked",
            "message": str(exc) if isinstance(exc, base.BatchError) else "Direct-person workflow stopped. Check private input/readiness and retained receipts; never retry an uncertain write.",
            "failure_class": exc.failure_class if isinstance(exc, base.BatchError) else "artifact_persistence" if isinstance(exc, OSError) else "input_validation",
            "writeEligible": False, "retryAllowed": False}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
