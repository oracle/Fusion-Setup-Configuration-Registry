#!/usr/bin/env python3
"""Thin instructor read/handoff adapter over unchanged FSCR CLIs (Python 3.11+).

No private HTTP/auth client and no upload entry point. Shared Data Loader owns
preflight, approval, upload, initiation, and status checks.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security


import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from instructor_validation import (BUSINESS_OBJECT, InstructorError, candidate_set,
                                  ensure_no_existing, fail, fingerprint, identifier,
                                  normalize_request, resolve_exact, search_text,
                                  verify_proposal, verify_readback, resolve_supplier, discover_supplier)

from instructor_endpoints import (SKILL, ROOT, REST_CLIENT, PLANNER, BASE, PATHS,
    SET_PROFILE, SET_EFFECTIVE_QUERY, PROFILE_ROUTES, EFFECTIVE_ROUTES, FIELDS, FINDER, resource_sets)
from instructor_configuration import (assess_flexfield_metadata, inspect_prerequisites,
    inspect_set_filter, validate_configuration)
from instructor_capture import inspect_archive, inspect_captured


def readiness():
    result = subprocess.run([sys.executable, str(PLANNER), "--pillar-skill-path", str(SKILL.parent),
                             "--setup-task", "Manage Instructors"], cwd=ROOT,
                            capture_output=True, text=True, timeout=30)
    try:
        value = json.loads(result.stdout)
    except ValueError:
        fail("catalog_mismatch", "Shared rule planner did not return a usable plan.")
    if result.returncode or value.get("status") != "planned":
        fail("catalog_mismatch", "Instructor rule plan is incomplete. Resolve named ora-resource contracts; no readiness override.")
    return value


def read_readiness(reader, expected_environment, operation):
    """Discovery eligibility only; never a Task Hook/create validation result."""
    if operation not in {"lookup", "lookup-supplier", "check-existing", "inspect-vilt", "list-vilt-providers"}:
        fail("unsupported", "Read readiness permits only the declared instructor reference and metadata reads.")
    if not expected_environment or not reader.expected_origin:
        fail("target_mismatch", "Confirm environment and origin before requesting data.")
    props = reader._target()
    if props.get("environment") != expected_environment:
        fail("target_mismatch", "Configured environment differs from the selected read target.")
    if not REST_CLIENT.is_file():
        fail("catalog_mismatch", "The declared shared REST client is unavailable.")
    return {"status": "read_ready", "operation": operation,
            "environment": expected_environment, "origin": reader.expected_origin,
            "method": "GET", "createReady": False}


class SharedReads:
    """Invoke the documented shared GET CLI; do not accept caller-selected URLs."""
    def __init__(self, properties, expected_origin, *, run=subprocess.run):
        self.properties = Path(properties).resolve()
        self.expected_origin = expected_origin.rstrip("/")
        self.run = run
        self.timings = []

    def _target(self):
        # Shared parsing and URL policy; authentication still belongs to its CLI.
        path = str(ROOT / "core/fusion-api/rest-api-client/scripts")
        if path not in sys.path:
            sys.path.insert(0, path)
        import rest_client_common as shared
        props = learning_security.checked_properties(shared.read_properties(self.properties))
        if props.get("restBaseUrl", "").rstrip("/") != self.expected_origin:
            fail("target_mismatch", "Configured Fusion target differs from the selected environment.")
        shared.build_url(props, PATHS["people"], {})
        return props

    def loader_attributes(self):
        """Read the registered Core schema for this exact environment."""
        sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
        import data_loader_metadata as metadata
        self._target()
        config = learning_security.checked_config(metadata.read_config(self.properties, token_cache='auto', open_browser=False))
        schema = metadata.load_business_object_schema(BUSINESS_OBJECT, config, allow_aliases=False,
            sample_attribute_lookup=True, allow_attribute_schema_fallback=True)
        if schema.discriminator != BUSINESS_OBJECT:
            fail('catalog_mismatch', 'Instructor loader object mismatch.')
        return schema.sections_by_discriminator[BUSINESS_OBJECT].attribute_names

    def get(self, resource, query, timeout=60):
        if resource not in PATHS:
            fail("unsupported", "Unknown instructor read route.")
        if resource in PROFILE_ROUTES and query:
            fail("input_validation", "Set discovery requires the exact profile definition GET without query overrides.")
        expected_query = SET_EFFECTIVE_QUERY if resource == "set_effective" else resource_sets.effective_query(EFFECTIVE_ROUTES.get(resource, ""))
        if resource in EFFECTIVE_ROUTES and query != expected_query:
            fail("input_validation", "Effective Set discovery requires the fixed exact-profile finder.")
        self._target()
        command = [sys.executable, str(REST_CLIENT), PATHS[resource], "--method", "GET",
                   "--properties", str(self.properties), "--header", "REST-Framework-Version=9",
                   "--timeout", str(max(1, int(timeout)))]
        for key, value in query.items():
            command.extend(["--query", key + "=" + str(value)])
        try:
            # Separate response bytes from shared authentication/status messages.
            with tempfile.TemporaryDirectory(prefix="fscr-instructor-read-") as directory:
                output = Path(directory) / "response.json"
                started = time.monotonic()
                try:
                    result = self.run([*command, "--output", str(output)], cwd=ROOT,
                                      capture_output=True, text=True, timeout=max(1, timeout))
                finally:
                    self.timings.append({"stage": resource, "elapsedSeconds": round(time.monotonic() - started, 3),
                                         "measurement": "shared_client_wall_time_including_auth"})
                content = output.read_text(encoding="utf-8") if result.returncode == 0 and output.is_file() else ""
        except subprocess.TimeoutExpired:
            fail("process_timeout", "Shared GET exceeded its time bound; no complete result.")
        if result.returncode:
            # Shared stderr may contain personal query values or authentication URLs.
            text = result.stderr or ""
            expected_error = "Error: HTTP 404 calling " + self.expected_origin + PATHS[resource] + ":"
            if resource in PROFILE_ROUTES and re.search(r"(?m)^" + re.escape(expected_error) + r"(?:\s|$)", text):
                return {"evidenceType": "profile_option_lookup", "method": "GET",
                        "profileOptionCode": PROFILE_ROUTES[resource],
                        "path": PATHS[resource], "httpStatus": 404,
                        "target": self.expected_origin, "scope": "SITE",
                        "observedAt": datetime.now(timezone.utc).isoformat()}
            code = "auth_authz" if any(s in text for s in ("401", "403")) else "transport_environment"
            if "CERTIFICATE_VERIFY_FAILED" in text:
                fail("transport_tls", "Shared GET failed certificate verification; TLS verification remains enabled.")
            fail(code, "Shared GET failed. Inspect diagnostics privately; no fallback or empty-result substitution.")
        try:
            value = json.loads(content)
        except ValueError:
            fail("fusion_api", "Shared GET did not return JSON; keep auth diagnostics private.")
        if not isinstance(value, dict):
            fail("fusion_api", "Expected a Fusion object response.")
        return value








def collect_pages(get, resource, query, *, key, page_size=100, max_pages=20,
                  max_seconds=120, clock=time.monotonic):
    """Bounded collection; a limit/error never establishes absence or uniqueness."""
    if not 1 <= page_size <= 100 or not 1 <= max_pages <= 20 or not 0 < max_seconds <= 120:
        fail("input_validation", "Requested pagination bounds exceed instructor execution limits.")
    started, offset, items, pages, seen = clock(), 0, [], 0, set()
    reason = "page_limit"
    while pages < max_pages:
        remaining = max_seconds - (clock() - started)
        if remaining <= 0:
            reason = "time_limit"
            break
        try:
            body = get(resource, {**query, "limit": page_size, "offset": offset}, min(60, remaining))
        except InstructorError as error:
            reason = error.code
            break
        page = body.get("items")
        if not isinstance(page, list) or type(body.get("hasMore")) is not bool:
            reason = "invalid_pagination_response"
            break
        if any(not isinstance(row, dict) or row.get(key) is None for row in page):
            reason = "missing_identity"
            break
        digest = fingerprint(page)
        if page and digest in seen:
            reason = "pagination_loop"
            break
        seen.add(digest)
        if "offset" in body and body["offset"] != offset:
            reason = "unexpected_offset"
            break
        if len(page) > page_size:
            reason = "unexpected_page_size"
            break
        pages += 1
        items.extend(page)
        if body["hasMore"] is False:
            return {"items": items, "complete": True, "pages": pages, "reason": None}
        if not page:
            reason = "empty_nonterminal_page"
            break
        offset += len(page)
    return {"items": items, "complete": False, "pages": pages, "reason": reason}


def person_query(kind, value):
    query = {"finder": FINDER, "fields": FIELDS, "onlyData": "true"}
    if kind == "person_id":
        query["q"] = "PersonId=" + identifier(value)
    elif kind in {"person_number", "full_name", "partial_name"}:
        query["finder"] += ",SearchTerms=" + search_text(value)
    else:
        fail("unverified_contract", "No enabled email lookup contract.")
    return query


def lookup_person(reader, person, context):
    result = collect_pages(reader.get, "people", person_query(person["kind"], person["value"]), key="PersonId")
    if person["kind"] == "partial_name":
        return {"discovery": candidate_set(person["value"], result["items"], complete=result["complete"], context=context),
                "pagination": {k: result[k] for k in ("complete", "pages", "reason")}}
    return resolve_exact(person, result["items"], complete=result["complete"])


def instructor_rows(reader, person_id):
    return collect_pages(reader.get, "instructors",
                         {"q": "personId=" + identifier(person_id), "onlyData": "true"}, key="instructorId")





def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["readiness", "inspect-prerequisites", "inspect-vilt", "list-vilt-providers", "validate-configuration", "validate-request", "lookup", "lookup-supplier", "check-existing", "readback", "check-archive", "check-captured"])
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--input", type=Path, help="Private input JSON; never put real people in project records.")
    inputs.add_argument("--input-stdin", action="store_true", help="Current Core event and proposal for check-captured; never persist session captures.")
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--properties", type=Path, default=ROOT / "core/auth/fusionEnv.properties")
    parser.add_argument("--expected-origin")
    parser.add_argument("--expected-environment")
    args = parser.parse_args(argv)
    started = time.monotonic()
    try:
        if args.command == 'check-captured':
            if not args.input_stdin:
                fail('input_validation', 'check-captured requires --input-stdin; do not save Core captures to disk.')
            value = json.load(sys.stdin)
            result = inspect_captured(value['event'], value['proposal'])
        elif args.input_stdin:
            fail('input_validation', '--input-stdin is supported only for check-captured.')
        elif args.command == "readiness":
            result = readiness()
        elif args.command == "list-vilt-providers":
            reader = SharedReads(args.properties, args.expected_origin or '')
            read_readiness(reader, args.expected_environment, args.command)
            result = collect_pages(reader.get, 'providers', {
                'fields': 'providerType,providerTypeMeaning,categoryType,providerStatus,status',
                'onlyData': 'false'}, key='providerType')
        elif args.command == "inspect-vilt":
            reader = SharedReads(args.properties, args.expected_origin or '')
            read_readiness(reader, args.expected_environment, args.command)
            result = {'status': 'metadata_inspected', 'createReady': False,
                      'providers': reader.get('providers_metadata', {}),
                      'instructors': reader.get('instructor_metadata', {})}
        elif args.command == "inspect-prerequisites":
            if not args.expected_origin or not args.expected_environment:
                fail("target_mismatch", "Confirm environment and origin before metadata inspection.")
            result = inspect_prerequisites(SharedReads(args.properties, args.expected_origin), args.expected_environment)
        else:
            if not args.input:
                fail("input_validation", "This command requires --input.")
            value = json.loads(args.input.read_text())
            if args.command == "validate-configuration":
                if not args.expected_origin or not args.expected_environment:
                    fail("target_mismatch", "Confirm environment and origin before configuration validation.")
                readiness()
                result = validate_configuration(SharedReads(args.properties, args.expected_origin), args.expected_environment, value)
            elif args.command == "validate-request":
                result = {"status": "valid_intake_only", "rows": len(normalize_request(value)["rows"])}
            elif args.command == "check-archive":
                if not args.archive:
                    fail("input_validation", "Archive path is required.")
                result = inspect_archive(args.archive, value)
            else:
                if not args.expected_origin or not args.expected_environment:
                    fail("target_mismatch", "Confirm environment and origin before requesting data.")
                reader = SharedReads(args.properties, args.expected_origin)
                if args.command in {"lookup", "lookup-supplier", "check-existing"}:
                    read_readiness(reader, args.expected_environment, args.command)
                else:
                    readiness()  # Post-create verification retains its existing graph gate.
                if args.command == "lookup-supplier":
                    row = normalize_request(value)["rows"]
                    if len(row) != 1 or "trainingSupplier" not in row[0]:
                        fail("input_validation", "Supply exactly one row with a supplier reference.")
                    found = collect_pages(reader.get, "suppliers", {"onlyData": "true"}, key="trainingSupplierId")
                    result = {**discover_supplier(row[0]["trainingSupplier"], found["items"], complete=found["complete"]),
                              "supplierLookup": {"items": found["items"], "complete": found["complete"],
                              "environment": {"origin": args.expected_origin, "environment": args.expected_environment}}}
                elif args.command == "lookup":
                    row = normalize_request(value)["rows"]
                    if len(row) != 1:
                        fail("input_validation", "Resolve one row at a time.")
                    result = lookup_person(reader, row[0]["person"],
                                           {"origin": args.expected_origin, "environment": args.expected_environment})
                else:
                    rows = instructor_rows(reader, value["personId"])
                    if args.command == "check-existing":
                        ensure_no_existing(value["personId"], rows["items"], complete=rows["complete"])
                        result = {"status": "no_accessible_existing_instructor"}
                    else:
                        result = verify_readback(value["personId"], rows["items"], complete=rows["complete"],
                                                 expected_supplier_id=value.get("trainingSupplierId"),
                                                 expected_set_id=value.get('setId'))
                result["readTimings"] = reader.timings
        result["elapsedSeconds"] = round(time.monotonic() - started, 3)
        print(json.dumps(result, indent=2))
        if result.get("verified") is False or result.get('complete') is False or result.get("pagination", {}).get("complete") is False:
            return 2
        return 0
    except resource_sets.SetAccessBlocked as error:
        print(json.dumps(error.recovery))
        return 2
    except InstructorError as error:
        result = {"status": "blocked", "failure_class": error.code, "message": str(error)}
        if error.existing_instructors is not None:
            result.update(existingInstructors=error.existing_instructors, createAllowed=False)
        print(json.dumps(result))
        return 2
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        print(json.dumps({"status": "blocked", "failure_class": "input_or_artifact", "message": "Invalid input, artifact, or incomplete planner response; inspect privately."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
