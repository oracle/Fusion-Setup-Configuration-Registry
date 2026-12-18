#!/usr/bin/env python3
"""Plan or acquire the selected profile section's supported catalogs via Core GET.

Default behavior is local planning. Execution requires an explicit same-target
environment and existing project. Raw evidence is created only in a private
temporary directory; project audits contain scope, hashes and diagnostics only.
Every execution reacquires requested LOV values. Prior populated or empty
catalog evidence is never a fallback; only the Core authentication token is cached.
"""
from __future__ import annotations

import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from copy import deepcopy
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlsplit
import uuid

import profile_section_lovs as lovs
import profile_section_workbook as workbook

ROOT = Path(__file__).resolve().parents[5]
CORE_CLIENT = ROOT / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
PROPERTIES = ROOT / "core/auth/fusionEnv.properties"
API_ROOTS = {family: f"/{family}/resources/11.13.18.05" for family in ("hcmRestApi", "fscmRestApi")}
MAX_PAGES, MAX_ROWS, MAX_BYTES, MAX_SECONDS = 50, 10000, 8_000_000, 240
PRELOAD_SECONDS, MAX_RUN_SECONDS, MAX_WORKERS = 600, 1800, 8
COMPLETE_EMPTY_CATALOG_REASON = "Verified complete catalog has no available choices; no binding was created for its empty scope."
SECRET_KEY = re.compile(r"^(?:access_?token|refresh_?token|client_?secret|password|authorization|cookie|private_?key)$", re.I)

# Execute the same Core CLI, with only worker token acquisition restricted to
# Core's profile/expiry-validated file cache. Tokens remain inside the child
# process; no token appears in process arguments, environment or diagnostics.
CORE_CACHE_ONLY_BOOTSTRAP = """
import runpy
import sys
from pathlib import Path
entry = sys.argv[1]
sys.path.insert(0, str(Path(entry).parent))
import rest_client_common as core
from fusion_auth import load_file_cached_access_token, token_cache_path
def cached_token_only(props, args, **kwargs):
    token = load_file_cached_access_token(token_cache_path(props, args.token_cache), props)
    if not token:
        raise RuntimeError('CACHE_ONLY_AUTH: valid cached token required before parallel reads')
    args.access_token = token
    return token
core.get_token = cached_token_only
sys.argv = sys.argv[1:]
runpy.run_path(entry, run_name='__main__')
"""


class AcquisitionError(ValueError):
    def __init__(self, message, failure_class="input_validation"):
        super().__init__(message)
        self.failure_class = failure_class


def require(condition, message, failure_class="catalog_mismatch"):
    if not condition:
        raise AcquisitionError(message, failure_class)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def origin(value):
    require(isinstance(value, str), "An explicit HTTPS environment origin is required.", "input_validation")
    parsed = urlsplit(value)
    try:
        port = parsed.port or 443
    except ValueError as exc:
        raise AcquisitionError("Environment port is invalid.") from exc
    require(parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password
            and parsed.path in ("", "/") and not parsed.query and not parsed.fragment,
            "Environment must be an HTTPS origin without credentials, path or query.", "input_validation")
    return "https://" + parsed.hostname.lower() + (f":{port}" if port != 443 else "")


def configured_origin():
    # Read only the public destination property. Core owns all authentication.
    values = []
    for line in PROPERTIES.read_text().splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key.strip() == "restBaseUrl":
            values.append(value.strip())
    require(len(values) == 1, "Configured Fusion environment is missing or ambiguous.", "transport_environment")
    return origin(values[0])


def no_secrets(value):
    if isinstance(value, dict):
        require(not any(SECRET_KEY.fullmatch(str(key)) for key in value), "Unexpected authentication material in catalog evidence.")
        for child in value.values():
            no_secrets(child)
    elif isinstance(value, list):
        for child in value:
            no_secrets(child)
    elif isinstance(value, str):
        require(not workbook.builder.SECRET_TEXT.search(value), "Unexpected authentication material in catalog evidence.")


def write_json(path, value):
    no_secrets(value)
    try:
        with path.open("x", encoding="utf-8") as handle:
            os.chmod(path, 0o600)
            json.dump(value, handle, indent=2)
            handle.write("\n")
    except OSError as exc:
        raise AcquisitionError("Could not persist acquisition evidence without overwrite.", "artifact_persistence") from exc


def endpoint(plan):
    require(plan.get("catalog") in lovs.CATALOGS and plan.get("method") == "GET", "Catalog plan is not allowlisted.")
    catalog, query = plan["catalog"], plan.get("query")
    require(isinstance(query, dict) and isinstance(query.get("limit"), str)
            and re.fullmatch(r"[1-9][0-9]{0,2}", query["limit"]), "Catalog plan page size is invalid.")
    args = {"limit": int(query["limit"]), "offset": 0}
    if catalog == "item_value_sets":
        match = re.fullmatch(r"TemplateId = ([1-9][0-9]*)", str(query.get("q", "")))
        require(match, "Item value-set plan has no exact template scope.")
        args["template_id"] = int(match[1])
    elif catalog == "property_lookups":
        match = re.fullmatch(r"LookupTypeFinder;LookupType=([A-Z][A-Z0-9_]{0,29}),ActiveDate=([0-9]{4}-[0-9]{2}-[0-9]{2})",
                            str(query.get("finder", "")))
        require(match, "Property lookup plan has no exact type and activity date.")
        args.update(lookup_type=match[1], active_date=match[2])
    elif catalog == "states":
        match = re.fullmatch(r"findByWord;PrimaryFlag=Y,GeographyType=STATE,CountryCode=([A-Z0-9]{2})",
                            str(query.get("finder", "")))
        require(match, "State plan has no exact selected country and primary STATE scope.")
        args["country_code"] = match[1]
    require(plan == lovs.build_plan(catalog, **args), "Catalog plan differs from the fixed registry scope.")
    family = plan.get("api_family")
    resource = lovs.CATALOGS[plan["catalog"]]["resource"]
    require(family in API_ROOTS and family == lovs.CATALOGS[plan["catalog"]]["family"]
            and plan.get("resource_path") == "/" + resource, "Catalog endpoint does not match the fixed registry.")
    return API_ROOTS[family] + "/" + resource


def core_get(environment, plan, query, output, timeout, *, cache_only=False):
    require(isinstance(query, dict) and isinstance(query.get("offset"), str)
            and re.fullmatch(r"0|[1-9][0-9]*", query["offset"])
            and query == {**plan["query"], "offset": query["offset"]},
            "Catalog request differs from the fixed plan and paging offset.")
    args = [sys.executable, str(CORE_CLIENT), environment + endpoint(plan), "--method", "GET",
            "--header", "REST-Framework-Version=9", "--token-cache", "auto",
            "--timeout", str(min(25, timeout)), "--output", str(output)]
    for key, value in query.items():
        args.extend(["--query", f"{key}={value}"])
    if cache_only:
        args = [sys.executable, "-c", CORE_CACHE_ONLY_BOOTSTRAP, *args[1:]]
    try:
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        output.unlink(missing_ok=True)
        raise AcquisitionError("Core GET exceeded the remaining bounded wait.", "process_timeout") from exc
    except OSError as exc:
        raise AcquisitionError("Core REST client could not start.", "process_failed") from exc
    if result.returncode:
        # Never echo Core stdout/stderr: failed API bodies may contain sensitive data.
        output.unlink(missing_ok=True)
        status = re.search(r"(?:HTTP(?:\s+Error)?\s*|status(?:_code)?[=: ]+)(\d{3})", result.stderr + result.stdout, re.I)
        code = int(status[1]) if status else None
        failure = "auth_authz" if code in (401, 403) or "CACHE_ONLY_AUTH:" in result.stderr else "fusion_api" if code else "transport_environment"
        raise AcquisitionError("Declared Core REST GET failed; inspect the configured provider and access.", failure)
    require(output.is_file() and not output.is_symlink() and output.stat().st_size <= MAX_BYTES,
            "Core response is missing or exceeds the bounded response size.")
    try:
        payload = json.loads(output.read_text())
        no_secrets(payload)
    except (ValueError, UnicodeError) as exc:
        output.unlink(missing_ok=True)
        if isinstance(exc, AcquisitionError):
            raise
        raise AcquisitionError("Core response is not valid catalog JSON.", "fusion_api") from exc
    return payload


def collect(environment, plan, directory, *, deadline, get=core_get, max_pages=MAX_PAGES):
    """Collect a fixed plan from offset zero, retaining no claim for partial pages."""
    endpoint(plan)
    rows, offset, total, seen = [], 0, None, set()
    for page in range(max_pages):
        remaining = int(deadline - time.monotonic())
        require(remaining > 0, "Catalog acquisition reached its bounded wait.", "process_timeout")
        query = {**plan["query"], "offset": str(offset)}
        payload = get(environment, plan, query, directory / f"page-{page:03}.json", min(60, remaining))
        require(isinstance(payload, dict), "Catalog response must be an object.")
        items = payload.get("items")
        require(isinstance(items, list) and all(isinstance(row, dict) for row in items), "Catalog items are malformed.")
        no_secrets(payload)
        require(type(payload.get("hasMore")) is bool, "Catalog paging state is missing.")
        require(type(payload.get("offset")) is int and payload["offset"] == offset, "Catalog page offset does not match the request.")
        require(type(payload.get("count")) is int and payload["count"] == len(items), "Catalog page count does not match its rows.")
        require(type(payload.get("limit")) is int and 0 < payload["limit"] <= int(query["limit"])
                and len(items) <= payload["limit"], "Catalog page limit is invalid.")
        reported = payload.get("totalResults")
        if reported is not None:
            require(type(reported) is int and reported >= 0, "Catalog totalResults is invalid.")
            require(total is None or total == reported, "Catalog totalResults changed between pages.")
            total = reported
        fingerprint = digest(items)
        require(fingerprint not in seen, "Catalog provider repeated a page.")
        seen.add(fingerprint)
        rows.extend(items)
        require(len(rows) <= MAX_ROWS and (total is None or len(rows) <= total), "Catalog exceeds its declared or supported row bound.")
        if not payload["hasMore"]:
            require(total is None or total == len(rows), "Final catalog totalResults does not match the complete rows.")
            combined = {"items": rows, "hasMore": False, "offset": 0, "count": len(rows), "totalResults": len(rows)}
            return combined, {"pages": page + 1, "rows": len(rows), "pagination_complete": True, "evidence_sha256": digest(combined)}
        require(items, "Catalog returned an empty nonterminal page.")
        offset += len(items)
    raise AcquisitionError("Catalog exceeded the bounded page count.", "process_timeout")


def put_evidence(catalogs, requirement, evidence):
    catalog, args = requirement["catalog"], requirement["plan_args"]
    if catalog == "countries":
        require(len(requirement["bindings"]) == 1, "Country binding is ambiguous.")
        catalogs[catalog] = {**evidence, "binding": requirement["bindings"][0]}
    elif catalog == "property_lookups":
        catalogs.setdefault("lookups", {})[args["lookup_type"]] = evidence
    elif catalog == "item_value_sets":
        catalogs.setdefault(catalog, {})[str(args["template_id"])] = {**evidence, "bindings": requirement["bindings"]}
    elif catalog == "states":
        catalogs.setdefault(catalog, {})[args["country_code"]] = {**evidence, "bindings": requirement["bindings"]}
    else:
        catalogs[catalog] = {**evidence, "bindings": requirement["bindings"]}


def verified_country_catalog(source, acquired):
    countries = [item for item in source["requirements"] if item["catalog"] == "countries"]
    require(len(countries) == 1, "State read skipped: its resolved property scope has no unique Country catalog requirement.")
    country = countries[0]
    evidence = acquired.get(country["plan_key"])
    require(evidence is not None, "State read skipped: its complete Country catalog was not successfully acquired.")
    try:
        catalogs = {}
        put_evidence(catalogs, country, evidence)
        metadata = source["metadata"]
        context = workbook.metadata_context({**metadata, "lov_catalogs": catalogs}, metadata["profile_type"])
    except (ValueError, KeyError, TypeError) as exc:
        raise AcquisitionError("State read skipped: the acquired Country catalog failed its exact property binding contract.",
                               "catalog_mismatch") from exc
    return evidence, context


def verify_state_country_scope(plan_key, sources, acquired):
    """Return eligible sources and failures for one shared country-scoped read."""
    eligible, failures = [], []
    for index, source in enumerate(sources):
        states = [item for item in source["requirements"]
                  if item["catalog"] == "states" and item["plan_key"] == plan_key]
        if not states:
            continue
        try:
            evidence, _ = verified_country_catalog(source, acquired)
            codes = {row.get("TerritoryCode") for row in evidence["collection"]["items"]
                     if isinstance(row.get("TerritoryCode"), str)}
            require(all(item["plan_args"]["country_code"] in codes for item in states),
                    "State read skipped: selected country is absent from the complete Country choices.")
            eligible.append(index)
        except AcquisitionError as exc:
            failures.append({"source_index": index, "catalog": "states", "plan_sha256": plan_key,
                "failure_class": exc.failure_class, "message": str(exc),
                "recommended_action": "Resolve this source's Country choices and selected country before acquiring its State choices."})
    require(eligible or failures, "State read skipped: no resolved property scope requires this plan.")
    return eligible, failures


def expand_state_preload(sources, acquired, plans, active_date):
    """Expand only exact State requirements from validated complete countries."""
    errors = []
    for index, source in enumerate(sources):
        if not source.get("state_dependency"):
            continue
        try:
            evidence, context = verified_country_catalog(source, acquired)
            codes = sorted({row["TerritoryCode"] for row in evidence["collection"]["items"]})
            require(len(codes) <= 500, "State preload exceeds the bounded Country scope.")
        except (ValueError, KeyError, TypeError) as exc:
            errors.append({"source_index": index, "catalog": "states", "failure_class": "catalog_mismatch",
                "message": str(exc) if isinstance(exc, AcquisitionError) else "State preload Country scope is malformed.",
                "recommended_action": "Resolve this source's complete Country catalog before preloading its State choices."})
            continue
        expanded = False
        for code in codes:
            try:
                scope = workbook.catalog_requirements(context, active_date=active_date, country_code=code)
                matches = [item for item in scope["requirements"] if item["catalog"] == "states"]
                require(len(matches) == 1 and matches[0]["plan_args"] == {"country_code": code},
                        "State preload requires one exact country-scoped property requirement.")
                requirement = matches[0]
                plan = lovs.build_plan("states", **requirement["plan_args"])
                endpoint(plan)
                requirement["plan_key"] = digest(plan)
                source["requirements"].append(requirement)
                plans[requirement["plan_key"]] = plan
                expanded = True
            except (ValueError, KeyError, TypeError):
                errors.append({"source_index": index, "catalog": "states", "country_code": code,
                    "failure_class": "catalog_mismatch", "message": "Country has no valid exact State acquisition scope.",
                    "recommended_action": "Reconcile the verified Country code and State property contract; no country is inferred."})
        if expanded:
            source["unresolved"] = [item for item in source["unresolved"]
                                    if (item.get("field_name"), item.get("column_name")) != ("STATE_PROVINCE_CODE", "STATE_PROVINCE_CODE")]
    return errors


def prepare(metadata_paths, active_date, environment=None, *, country_code=None, preload_states=False):
    require(not preload_states or country_code is None, "Choose --preload-states or --country-code, not both.", "input_validation")
    require(isinstance(active_date, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", active_date),
            "An explicit YYYY-MM-DD activity date is required.", "input_validation")
    try:
        date.fromisoformat(active_date)
    except ValueError as exc:
        raise AcquisitionError("Activity date is not a valid calendar date.") from exc
    sources, plans = [], {}
    selected = origin(environment) if environment else None
    for path in metadata_paths:
        path = Path(path).resolve(strict=True)
        require(path.is_file() and path.stat().st_size <= MAX_BYTES, "Metadata source is invalid or too large.", "input_validation")
        raw = path.read_bytes()
        metadata = json.loads(raw)
        no_secrets(metadata)
        require(isinstance(metadata, dict), "Metadata source must be an object.", "input_validation")
        # Prior-generation values, including complete-empty country scopes,
        # are evidence of an earlier response, never inputs to a fresh read.
        metadata = {key: value for key, value in metadata.items() if key not in {"lov_catalogs", "state_dropdown_mode"}}
        source_origin = origin(metadata.get("environment"))
        selected = selected or source_origin
        require(selected == source_origin, "Metadata and selected environment do not match.", "input_validation")
        metadata["environment"] = source_origin
        context = workbook.metadata_context(metadata, metadata.get("profile_type"))
        scope = workbook.catalog_requirements(context, active_date=active_date, country_code=country_code)
        if preload_states:
            scope["requirements"] = [item for item in scope["requirements"] if item["catalog"] != "states"]
        for requirement in scope["requirements"]:
            plan = lovs.build_plan(requirement["catalog"], **requirement["plan_args"])
            endpoint(plan)
            requirement["plan_key"] = digest(plan)
            plans[requirement["plan_key"]] = plan
        sources.append({"metadata": metadata, "source": str(path), "source_sha256": hashlib.sha256(raw).hexdigest(), **scope})
    require(sources, "At least one metadata source is required.", "input_validation")
    require(not preload_states or any(source.get("state_dependency") for source in sources),
            "State preload requires an exact applicable Country and State property pair.", "input_validation")
    return selected, sources, plans


def acquire(metadata_paths, active_date, *, environment=None, project=None, country_code=None, preload_states=False,
            workers=5, run_timeout=None, execute=False, get=core_get, progress=None):
    require(type(workers) is int and 1 <= workers <= MAX_WORKERS, "workers must be an integer from 1 through 8.", "input_validation")
    run_timeout = (PRELOAD_SECONDS if preload_states else MAX_SECONDS) if run_timeout is None else run_timeout
    require(type(run_timeout) is int and 1 <= run_timeout <= MAX_RUN_SECONDS,
            "run_timeout must be an integer from 1 through 1800 seconds.", "input_validation")
    selected, sources, plans = prepare(metadata_paths, active_date, environment, country_code=country_code, preload_states=preload_states)
    report = {"status": "planned", "stage": "catalog_plan", "environment": selected,
              "recorded_at": now(), "methods": ["GET"], "configuration_writes": False,
              "network_requests_performed": 0, "plans": list(plans.values()), "reads": [], "outputs": [], "errors": [], "catalog_issues": [],
              "accepted_empty_scopes": [],
              "sources": [{"source": row["source"], "sha256": row["source_sha256"]} for row in sources],
              "unresolved": [{"source_index": i, **item} for i, row in enumerate(sources) for item in row["unresolved"]]}
    if preload_states:
        report["state_preload"] = {"mode": "all_verified_countries", "workers": workers, "run_timeout_seconds": run_timeout,
            "country_expansion": "deferred_until_complete_country_catalog_is_validated",
            "worker_authentication": "Core cache only; no worker login or recovery", "scopes_planned": 0}
    if not execute:
        return report
    require(environment is not None, "Execution requires --environment.", "input_validation")
    require(selected == configured_origin(), "Selected environment does not match configured restBaseUrl.", "input_validation")
    require(project is not None, "Execution requires an existing --project.", "input_validation")
    project = Path(project).resolve(strict=True)
    require(project.is_dir() and project.parent == (ROOT / "project").resolve() and project.name != "_template",
            "Project must be an existing implementation workspace under project/.", "input_validation")
    runs = project / "state/runs"
    require(runs.resolve().is_relative_to(project), "Project audit path must remain inside the selected workspace.", "input_validation")
    runs.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-profile-section-lovs-" + uuid.uuid4().hex[:8]
    audit_path = runs / (run_id + ".json")
    require(not audit_path.exists(), "Audit output already exists.", "artifact_persistence")
    directory = Path(tempfile.mkdtemp(prefix="profile-section-lovs-"))
    os.chmod(directory, 0o700)
    require(not directory.resolve().is_relative_to(ROOT), "Raw evidence must remain outside the repository.", "input_validation")
    report.update(status="started", stage="catalog_acquisition", raw_directory=str(directory), audit=str(audit_path))
    write_json(audit_path, report)
    acquired, started, blocked_states, bound_state_keys = {}, time.monotonic(), set(), set()
    deadline = started + run_timeout
    report["request_count_semantics"] = "Core GET invocations; Core may perform its own single authentication recovery."

    count_lock = threading.Lock()
    state_active, state_max_active = 0, 0

    def counted_get(*args, parallel=False):
        with count_lock:
            report["network_requests_performed"] += 1
        if parallel and get is core_get:
            return core_get(*args, cache_only=True)
        return get(*args)

    def read_plan(key, plan, *, parallel=False):
        nonlocal state_active, state_max_active
        read_started = time.monotonic()
        if parallel:
            with count_lock:
                state_active += 1
                state_max_active = max(state_max_active, state_active)
        destination = directory / key[:16]
        identity = {"catalog": plan["catalog"], "plan_sha256": key}
        if plan["catalog"] == "states":
            identity["country_code"] = plan["query"]["finder"].rsplit("=", 1)[1]
        try:
            destination.mkdir(mode=0o700)
            collection, receipt = collect(selected, plan, destination, deadline=deadline,
                get=lambda *args: counted_get(*args, parallel=parallel))
            evidence = {"environment": selected, "acquired_at": now(), "plan": plan, "collection": collection}
            write_json(destination / "collection.json", evidence)
            return evidence, {**identity, "status": "retrieved", **receipt,
                              "elapsed_seconds": round(time.monotonic() - read_started, 3)}, None
        except Exception as exc:
            return None, None, {**identity,
                "failure_class": getattr(exc, "failure_class", "artifact_persistence" if isinstance(exc, OSError) else "process_failed"),
                "message": str(exc) if isinstance(exc, AcquisitionError) else "Catalog evidence could not be persisted.",
                "elapsed_seconds": round(time.monotonic() - read_started, 3),
                "recommended_action": "Resolve the declared provider, paging or persistence failure; preserve independent successful reads."}
        finally:
            if parallel:
                with count_lock:
                    state_active -= 1

    def retain_result(key, result):
        evidence, receipt, error = result
        if error:
            report["errors"].append(error)
        else:
            acquired[key] = evidence
            report["reads"].append(receipt)

    # All ordinary Core calls finish before cache-only workers start. Country
    # GETs both establish the dependency and serialize any required Core auth.
    initial = sorted(plans.items(), key=lambda item: item[1]["catalog"] != "countries")
    for key, plan in initial:
        if plan["catalog"] != "states":
            retain_result(key, read_plan(key, plan))
    if preload_states:
        expansion_errors = expand_state_preload(sources, acquired, plans, active_date)
        report["errors"].extend(expansion_errors)
        report["plans"] = list(plans.values())
        report["unresolved"] = [{"source_index": i, **item} for i, row in enumerate(sources) for item in row["unresolved"]]
    state_plans = {key: plan for key, plan in plans.items() if plan["catalog"] == "states"}
    eligible_plans = {}
    for key, plan in state_plans.items():
        eligible, failures = verify_state_country_scope(key, sources, acquired)
        report["errors"].extend(failures)
        blocked_states.update((item["source_index"], key) for item in failures)
        if eligible:
            eligible_plans[key] = plan
    if preload_states:
        report["state_preload"].update(country_expansion="completed_with_errors" if expansion_errors else "validated",
                                       scopes_planned=len(state_plans))
        completed, last_progress = 0, 0.0

        def emit_progress(force=False):
            nonlocal last_progress
            current = time.monotonic()
            if progress and (force or current - last_progress >= 5):
                last_progress = current
                progress({"stage": "state_preload", "completed_scopes": completed,
                    "planned_scopes": len(eligible_plans), "network_requests_performed": report["network_requests_performed"],
                    "elapsed_seconds": round(current - started, 1)})

        emit_progress(True)
        with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="state-catalog") as pool:
            pending = {pool.submit(read_plan, key, plan, parallel=True): key for key, plan in eligible_plans.items()}
            while pending:
                done, _ = wait(pending, timeout=5, return_when=FIRST_COMPLETED)
                for future in done:
                    key = pending.pop(future)
                    retain_result(key, future.result())
                    completed += 1
                emit_progress()
        emit_progress(True)
        report["state_preload"].update(observed_max_workers=state_max_active,
            scopes_retrieved=sum(key in acquired for key in state_plans),
            complete_empty_scopes=sum(key in acquired and not acquired[key]["collection"]["items"] for key in state_plans),
            acquisition_failed_scopes=sum(key not in acquired for key in state_plans),
            state_rows=sum(len(acquired[key]["collection"]["items"]) for key in state_plans if key in acquired))
    else:
        for key, plan in eligible_plans.items():
            retain_result(key, read_plan(key, plan))
    for index, source in enumerate(sources):
        metadata = deepcopy(source["metadata"])
        catalogs = {"states": {}} if source.get("state_dependency") else {}
        for requirement in source["requirements"]:
            if (index, requirement["plan_key"]) in blocked_states:
                continue
            evidence = acquired.get(requirement["plan_key"])
            if evidence is None:
                continue
            isolated_state = preload_states and requirement["catalog"] == "states"
            # Validate each State scope independently before attaching it to
            # the aggregate. One malformed country cannot discard its peers.
            trial = deepcopy({key: value for key, value in catalogs.items() if key != "states"}) if isolated_state else deepcopy(catalogs)
            if isolated_state:
                trial["states"] = {}
            try:
                put_evidence(trial, requirement, evidence)
                workbook.metadata_context({**metadata, "lov_catalogs": trial}, metadata["profile_type"])
                if isolated_state:
                    catalogs["states"].update(trial["states"])
                    bound_state_keys.add(requirement["plan_key"])
                else:
                    catalogs = trial
            except (ValueError, KeyError, TypeError):
                report["errors"].append({"source_index": index, "catalog": requirement["catalog"],
                    **({"country_code": requirement["plan_args"]["country_code"], "plan_sha256": requirement["plan_key"]}
                       if requirement["catalog"] == "states" else {}),
                    "failure_class": "catalog_mismatch", "message": "Acquired catalog failed the exact property binding contract.",
                    "recommended_action": "Reconcile target catalog and property metadata; successful independent catalog evidence is retained."})
        # Presence marks acquisition mode even when no choices could be bound.
        # The workbook keeps unresolved defaults guarded instead of using legacy mode.
        metadata["lov_catalogs"] = catalogs
        # Dependent dropdowns need actual Country choices. A missing/failed
        # Country scope must not invalidate independent successful catalogs.
        if (preload_states and source.get("state_dependency") and "countries" in catalogs
                and catalogs["countries"]["collection"]["items"]):
            metadata["state_dropdown_mode"] = "dependent"
        target = directory / f"metadata-{index + 1}.json"
        try:
            final_context = workbook.metadata_context(metadata, metadata["profile_type"])
            empty_states = [code for code, evidence in catalogs.get("states", {}).items()
                            if evidence["collection"]["items"] == []]
            report["accepted_empty_scopes"].extend({"source_index": index, "catalog": "states", "country_code": code,
                "status": "complete_empty", "rows": 0} for code in empty_states)
            report["catalog_issues"].extend({"source_index": index, **issue}
                for issue in final_context.get("catalog_issues", [])
                if not (empty_states and issue.get("catalog") == "states"
                        and issue.get("reason") == COMPLETE_EMPTY_CATALOG_REASON))
            write_json(target, metadata)
            report["outputs"].append({"source_index": index, "metadata": str(target),
                                      "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
        except AcquisitionError as exc:
            report["errors"].append({"source_index": index, "failure_class": exc.failure_class,
                "message": str(exc), "recommended_action": "Resolve local artifact persistence and rerun acquisition."})
        except (ValueError, KeyError, TypeError):
            report["errors"].append({"source_index": index, "failure_class": "catalog_mismatch",
                "message": "Final enriched metadata failed its binding contract.",
                "recommended_action": "Reconcile property metadata and validated catalogs before creating a workbook."})
    if preload_states:
        report["state_preload"].update(scopes_bound=len(bound_state_keys),
            bound_empty_scopes=sum(not acquired[key]["collection"]["items"] for key in bound_state_keys),
            failed_or_unbound_scopes=len(set(state_plans) - bound_state_keys))
    report.update(status="partial_failure" if report["errors"] or report["unresolved"] or report["catalog_issues"] else "completed",
                  stage="catalog_acquisition_complete", elapsed_seconds=round(time.monotonic() - started, 3))
    # Atomic replacement of this run's own started audit; never overwrite another run.
    temporary = runs / (run_id + ".complete.json")
    write_json(temporary, report)
    temporary.replace(audit_path)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-json", action="append", required=True, type=Path)
    parser.add_argument("--active-date", required=True)
    state_scope = parser.add_mutually_exclusive_group()
    state_scope.add_argument("--country-code", help="Selected uppercase country code for State choices; otherwise use only an actual Country default")
    state_scope.add_argument("--preload-states", action="store_true", help="Preload State choices for every validated Country; no Country default is selected")
    parser.add_argument("--workers", type=int, default=5, help="Parallel State preload workers, 1-8 (default 5)")
    parser.add_argument("--run-timeout", type=int, help="Total acquisition bound in seconds, maximum 1800; defaults to 600 for preload, otherwise 240")
    parser.add_argument("--environment", help="Explicit configured HTTPS origin; required with --execute")
    parser.add_argument("--project", type=Path, help="Existing project workspace; required with --execute")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--execute", action="store_true")
    mode.add_argument("--dry-run", action="store_true", help="Plan only; this is the default")
    args = parser.parse_args(argv)
    try:
        result = acquire(args.metadata_json, args.active_date, environment=args.environment, project=args.project,
                         country_code=args.country_code, preload_states=args.preload_states, workers=args.workers,
                         run_timeout=args.run_timeout, execute=args.execute,
                         progress=lambda value: print(json.dumps(value), file=sys.stderr, flush=True))
    except Exception as exc:
        result = {"status": "blocked", "stage": "preflight", "failure_class": getattr(exc, "failure_class", "input_validation"),
                  "message": str(exc) if isinstance(exc, AcquisitionError) else "Metadata or acquisition preflight failed; no response details are printed.",
                  "recommended_action": "Check exact metadata, environment, project and local dependency requirements."}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("planned", "completed") else 2


if __name__ == "__main__":
    raise SystemExit(main())
