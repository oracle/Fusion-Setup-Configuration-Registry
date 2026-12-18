#!/usr/bin/env python3
"""Learning Audience person lookup using the unchanged core Fusion REST CLI."""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security


import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import person_resolution as rules

ROOT = Path(__file__).resolve().parents[5]
REST_CLIENT = ROOT / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
sys.path.insert(0, str(REST_CLIENT.parent))
sys.path.insert(0, str(ROOT / "core/data-loader/scripts"))
import rest_client_common as shared
from rest_sample_data import REST_API_VERSION

PATHS = {name: f"/hcmRestApi/resources/{REST_API_VERSION}/{name}"
         for name in ("workersLov", "userAccounts", "selfDetails")}


class SharedPersonReads:
    def __init__(self, properties, origin, environment, *, run=subprocess.run):
        self.properties = Path(properties).resolve()
        self.origin, self.environment, self.run = origin.rstrip("/"), environment, run

    def check_target(self):
        props = learning_security.checked_properties(shared.read_properties(self.properties))
        if not self.origin or not self.environment or props.get("environment") != self.environment or props.get("restBaseUrl", "").rstrip("/") != self.origin:
            rules.fail("target_mismatch", "Configured environment differs from the selected person lookup target.")
        shared.build_url(props, PATHS["workersLov"], {})

    def get(self, resource, query, timeout):
        if resource not in PATHS:
            rules.fail("unsupported", "Unknown person lookup route.")
        self.check_target()
        command = [sys.executable, str(REST_CLIENT),
                   PATHS[resource], "--method", "GET", "--properties", str(self.properties),
                   "--header", "REST-Framework-Version=9", "--timeout", str(max(1, int(timeout)))]
        for key, value in query.items():
            command += ["--query", f"{key}={value}"]
        try:
            with tempfile.TemporaryDirectory(prefix="fscr-person-read-") as folder:
                output = Path(folder) / "response.json"
                result = self.run([*command, "--output", str(output)], cwd=ROOT,
                                  capture_output=True, text=True, timeout=timeout)
                if result.returncode:
                    category = "auth_authz" if any(code in (result.stderr or "") for code in ("401", "403")) else "transport_environment"
                    rules.fail(category, "Person lookup failed; denied or failed reads are not empty results.")
                try:
                    body = json.loads(output.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    rules.fail("fusion_api", "Person lookup returned no readable JSON response; inspect diagnostics privately.")
        except subprocess.TimeoutExpired:
            rules.fail("process_timeout", "Person lookup exceeded its time bound.")
        if not isinstance(body, dict):
            rules.fail("fusion_api", "Person lookup returned an invalid response.")
        return body


def collect(get, resource, query, *, clock=time.monotonic):
    started, offset, items, seen = clock(), 0, [], set()
    for _ in range(20):
        remaining = 120 - (clock() - started)
        if remaining <= 0:
            rules.fail("partial", "Person lookup reached its time limit; narrow the search.")
        body = get(resource, {**query, "limit": 100, "offset": offset}, min(60, remaining))
        page = body.get("items")
        if not isinstance(page, list) or type(body.get("hasMore")) is not bool or len(page) > 100 or body.get("offset", offset) != offset:
            rules.fail("partial", "Person lookup has invalid pagination; uniqueness is unverified.")
        if any(not isinstance(row, dict) or row.get("PersonId") is None for row in page):
            rules.fail("fusion_api", "Person lookup returned an unverified identity.")
        digest = rules.fingerprint(page)
        if page and digest in seen:
            rules.fail("partial", "Person lookup repeated a page; narrow the search.")
        seen.add(digest)
        items.extend(page)
        if not body["hasMore"]:
            return items
        if not page:
            rules.fail("partial", "Person lookup returned an empty nonterminal page.")
        offset += len(page)
    rules.fail("partial", "Person lookup reached its page limit; narrow the search.")


def lookup(get, person, context):
    if isinstance(person, dict) and set(person) == {"alternatives"}:
        refs = rules.normalize_manager_references(person)["alternatives"]
        attempted = []
        for ref in refs:
            try:
                result = lookup(get, ref, context)
            except rules.PersonResolutionError as error:
                if error.code != "no_match":
                    raise
                attempted.append({"kind": ref["kind"], "status": "no_match"})
                continue
            if result.get("status") == "no_accessible_candidates":
                attempted.append({"kind": ref["kind"], "status": "no_match"})
                continue
            result["lookup_attempts"] = [*attempted, {"kind": ref["kind"], "status": result["status"]}]
            return result
        rules.fail("no_match", "No populated manager identifier matched an accessible person.")
    person = rules.normalize_reference(person)
    kind, value = person["kind"], person["value"]
    if kind == "username":
        resource, query = "userAccounts", rules.username_query(value)
    else:
        if kind == "person_id" and len(value) > 18:
            rules.fail("input_validation", "Person ID exceeds the supported precision.")
        resource, query = "workersLov", rules.worker_query(kind, value)
    items = collect(get, resource, query)
    if kind == "partial_name":
        return rules.candidate_set(value, items, complete=True, context=context)
    try:
        resolved = rules.resolve_exact(person, items, complete=True)
    except rules.PersonResolutionError as error:
        if error.code == "ambiguous" and kind == "full_name":
            exact = [row for row in items if row.get("DisplayName") == value]
            return rules.candidate_set(value, exact, complete=True, context=context)
        raise
    if kind == "email":
        # Work email discovers identity only. Use the same worker identity
        # validation as direct IDs and selected name candidates before returning.
        try:
            fresh = lookup(get, {"kind": "person_id", "value": resolved["PersonId"]}, context)
        except rules.PersonResolutionError as error:
            if error.code == "no_match":
                rules.fail("stale_selection", "Email matched a person whose identity could not be reverified; repeat the lookup.")
            raise
        prior_number, fresh_number = resolved.get("PersonNumber"), fresh["person"].get("PersonNumber")
        if prior_number is not None and fresh_number is not None and prior_number != fresh_number:
            rules.fail("stale_selection", "Person number changed during work-email validation; repeat the lookup.")
        if fresh["person"].get("WorkEmailAddress") != value:
            rules.fail("stale_selection", "Work email changed during identity validation; repeat the lookup.")
        return fresh
    return {"status": "resolved", "person": resolved, "createReady": False}


def select(get, selection, context):
    if not isinstance(selection, dict) or set(selection) != {"candidates", "version", "label"}:
        rules.fail("input_validation", "Selection requires the retained candidate set, version and chosen label.")
    person_id = rules.select_candidate(selection["candidates"], selection["version"],
                                       selection["label"], context)
    result = lookup(get, {"kind": "person_id", "value": person_id}, context)
    if "lookup_attempts" in selection["candidates"]:
        result["lookup_attempts"] = [*selection["candidates"]["lookup_attempts"][:-1],
                                     {"kind": "partial_name", "status": "resolved"}]
    return result


def current_user(get, context):
    """Resolve Fusion's authenticated principal, then verify its worker identity."""
    from datetime import datetime, timezone
    body = get("selfDetails", {"fields": "Username,PersonNumber", "onlyData": "true"}, 60)
    items = body.get("items")
    if (not isinstance(items, list) or len(items) != 1 or body.get("hasMore") is not False
            or body.get("offset", 0) != 0 or not isinstance(items[0], dict)):
        rules.fail("auth_authz", "Require exactly one complete selfDetails identity.")
    username = items[0].get("Username")
    if not isinstance(username, str) or not username.strip():
        rules.fail("auth_authz", "selfDetails returned no authenticated username.")
    number = items[0].get("PersonNumber")
    reference = ({"kind": "person_number", "value": number} if isinstance(number, str) and number.strip()
                 else {"kind": "username", "value": username})
    account = lookup(get, reference, context)
    verified = lookup(get, {"kind": "person_id", "value": account["person"]["PersonId"]}, context)
    if number and verified["person"].get("PersonNumber") != number:
        rules.fail("stale_selection", "Session person number differs from the verified worker identity.")
    return {"target": dict(context), "username": username, "person": verified["person"],
            "validated": True, "source_ref": "selfDetails/" + reference["kind"] + "/workersLov",
            "checked_at": datetime.now(timezone.utc).isoformat()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-stdin", required=True, action="store_true")
    parser.add_argument("--expected-origin", required=True)
    parser.add_argument("--expected-environment", required=True)
    parser.add_argument("--properties", type=Path, default=ROOT / "core/auth/fusionEnv.properties")
    args = parser.parse_args(argv)
    try:
        request = json.load(sys.stdin)
        if not isinstance(request, dict) or set(request) not in ({"person"}, {"selection"}, {"current_user"}):
            rules.fail("input_validation", "Input requires one person reference or one explicit candidate selection.")
        reader = SharedPersonReads(args.properties, args.expected_origin, args.expected_environment)
        reader.check_target()
        context = {"origin": reader.origin, "environment": reader.environment}
        if "current_user" in request:
            if request["current_user"] is not True:
                rules.fail("input_validation", "current_user must be true; identity overrides are not accepted.")
            result = current_user(reader.get, context)
        else:
            result = (lookup(reader.get, request["person"], context) if "person" in request
                      else select(reader.get, request["selection"], context))
        print(json.dumps(result))
        return 0
    except rules.PersonResolutionError as error:
        category = {"target_mismatch": "transport_environment", "partial": "fusion_api"}.get(error.code, error.code)
        if category not in {"auth_authz", "transport_environment", "fusion_api", "process_timeout"}:
            category = "input_validation"
        print(json.dumps({"status": "blocked", "failure_class": category,
                          "code": error.code, "message": str(error)}))
        return 2
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"status": "blocked", "failure_class": "input_validation", "message": "Invalid input or incomplete person response; inspect privately."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
