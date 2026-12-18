"""Declared bounded shared GETs; observed hints never establish write authority."""
from __future__ import annotations

import re
import time
from urllib.parse import quote, unquote

import cap_batch_update as batch
import cap_read
import cap_workflow as workflow
from cap_profile_inspection import parent_key
import cap_lifecycle_policy as policy
import cap_lifecycle_hints as hints
import cap_lifecycle_usage as usage

FIELDS = policy.BASE_FIELDS + ("learningCatalogProfileId", "providerNamesList", "processingStatus")


def request_read(request):
    policy.require(isinstance(request, dict) and set(request) <= {
        "mode", "number", "expected_id", "expected_name", "expected_state", "operation",
        "environment", "host", "confirmed_host", "destination_number"}, "Unsupported lifecycle request field")
    policy.require(request.get("operation") in policy.STATES and request.get("mode") == "exact",
                   "One explicit lifecycle intent and exact number required")
    read = {k: v for k, v in request.items() if k not in {"operation", "expected_name", "expected_state", "destination_number"}}
    workflow.validate_read_request(read)
    policy.require(isinstance(read.get("number"), str)
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,1999}", read["number"]), "Unsafe CAP number")
    if "expected_name" in request:
        policy.require(isinstance(request["expected_name"], str) and 0 < len(request["expected_name"]) <= 250,
                       "Invalid expected CAP name")
    if "expected_state" in request:
        policy.require(request["expected_state"] in policy.STATES.values(), "Invalid expected CAP state")
    if "destination_number" in request:
        policy.require(request["operation"] == "delete" and isinstance(request["destination_number"], str)
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,1999}", request["destination_number"])
            and request["destination_number"] != request["number"], "Invalid/self lifecycle replacement")
    return read


def graph(branch):
    chains = {
        "lifecycle_prepare": ("CAP-LIFE-INPUT", "CAP-LIFE-OBSERVE", "CAP-LIFE-DESIGN", "CAP-LIFE-READY"),
        "lifecycle_submit": ("CAP-LIFES-INPUT", "CAP-LIFES-EXECUTE", "CAP-LIFES-DONE"),
        "lifecycle_verify": ("CAP-LIFEV-INPUT", "CAP-LIFEV-CHECK", "CAP-LIFEV-DONE"),
    }
    plan = workflow.shared_plan()
    nodes = {n["id"]: n for n in plan["task"]["nodes"]}
    current = nodes["CAP-SELECT"]["transitions"].get(branch)
    for expected in chains[branch]:
        policy.require(current == expected and expected in nodes, "Lifecycle graph is missing/stale", "catalog mismatch")
        current = nodes[expected]["transitions"].get("passed")
    policy.require(nodes[expected]["action_type"] == "terminal", "Lifecycle branch must end at its terminal")


def inspect(request, *, get=None, clock=time.monotonic, now=None, branch="lifecycle_prepare", allow_absent=False):
    now = now or policy.utc()
    read = request_read(request)
    policy.require(branch in {"lifecycle_prepare", "lifecycle_verify"}, "Invalid lifecycle read branch")
    graph(branch)
    workflow.configured_context(read)
    get = get or workflow.shared_get
    started = clock()
    def fetch(path, query):
        remaining = 120 - (clock() - started)
        policy.require(remaining >= 1, "Lifecycle inspection timed out", "process timeout")
        try:
            response = get(read, path, query, remaining)
        except TimeoutError:
            raise policy.LifecycleError("Shared lifecycle read exceeded its deadline", "process timeout") from None
        except Exception:
            raise policy.LifecycleError("Shared lifecycle read failed; no eligibility established", "transport/environment") from None
        policy.require(clock() - started < 120, "Lifecycle inspection timed out", "process timeout")
        return response
    root = cap_read.resource_description(fetch(workflow.ROOT_PATH + "/describe", {}), "learningCatalogProfiles")
    attrs = root.get("attributes")
    policy.require(isinstance(attrs, list) and all(isinstance(v, dict) and isinstance(v.get("name"), str) for v in attrs)
        and len({v["name"] for v in attrs}) == len(attrs), "Malformed lifecycle metadata", "catalog mismatch")
    mapping = {v["name"]: v for v in attrs}
    cap_read.validate_metadata(root, "learningCatalogProfileNumber", ["learningCatalogProfileNumber", "name"])
    policy.require(all(mapping.get(f, {}).get("type") == "string" for f in policy.BASE_FIELDS),
                   "Required lifecycle baseline metadata unavailable", "catalog mismatch")
    fields = [f for f in FIELDS if mapping.get(f, {}).get("type") == "string"
              or f == "learningCatalogProfileId" and mapping.get(f, {}).get("type") == "integer"]
    def resolve(number):
        result = cap_read.collect_exact(lambda q: fetch(workflow.ROOT_PATH, q),
            {"onlyData": "false", "fields": ",".join(fields),
             "q": cap_read.exact_query("learningCatalogProfileNumber", number)},
            selector_field="learningCatalogProfileNumber", value=number, identity_fields=("learningCatalogProfileNumber",))
        if allow_absent and branch == "lifecycle_verify" and result["status"] == "no_accessible_match":
            return {"absent": True}
        policy.require(result["status"] == "matched" and result["match_count"] == 1,
                       "Complete unique accessible lifecycle CAP required")
        row = result["matches"][0]
        values = {f: row[f] for f in fields if f in row}
        policy.baseline(values)
        if "learningCatalogProfileId" in values:
            ident = values["learningCatalogProfileId"]
            policy.require(type(ident) in (int, str) and re.fullmatch(r"[1-9][0-9]*", str(ident)), "Lossless CAP ID required")
            values["learningCatalogProfileId"] = str(ident)
        encoded, effective = parent_key(row, number)
        links = row.get("@context", {}).get("links", [])
        canonical = [v for v in links if isinstance(v, dict) and v.get("rel") in {"canonical", "self"}]
        policy.require(bool(canonical), "Current canonical CAP link required")
        for link in canonical:
            batch.item_path(link.get("href"), read["host"], unquote(encoded))
        item = fetch(workflow.ROOT_PATH + "/" + encoded, {"onlyData": "true", "fields": ",".join(fields)})
        policy.require(isinstance(item, dict) and all(f in item and
            (str(item[f]) == v if f == "learningCatalogProfileId" and type(item[f]) in (int, str) else item[f] == v)
            for f, v in values.items()), "Canonical CAP baseline changed")
        return {"baseline": values, "canonical_key": unquote(encoded), "effective_date": effective}
    observed = resolve(read["number"])
    if observed.get("absent"):
        return {"absent": True, "environment": {"name": read["environment"], "host": read["host"]},
                "observed_at": now.isoformat(), "number_sha256": policy.digest(read["number"])}
    values = observed["baseline"]
    for req, field in (("expected_name", "name"), ("expected_id", "learningCatalogProfileId"), ("expected_state", "status")):
        if req in request:
            policy.require(values.get(field) == request[req], "Expected CAP identity/state changed")
    if request.get("destination_number") and values["status"] != "ORA_DELETED":
        observed["destination"] = resolve(request["destination_number"])
    if branch == "lifecycle_prepare" and (request["operation"] == "deactivate" and values["status"] == "ORA_ACTIVE"
            or request["operation"] == "delete" and values["status"] != "ORA_DELETED"):
        source_path = workflow.ROOT_PATH + "/" + quote(observed["canonical_key"], safe="")
        observed["action_hints"] = hints.observe(fetch, root, parent_path=source_path,
            host=read["host"], baseline=values, observed_at=now.isoformat())
        # Detect an ordinary read-time change. This is not atomic protection
        # against a provider attachment or transition after this observation.
        if observed["action_hints"]["status"] == "observed":
            latest = fetch(source_path, {"onlyData": "true", "fields": ",".join(fields)})
            policy.require(isinstance(latest, dict) and all(f in latest and
                (str(latest[f]) == v if f == "learningCatalogProfileId" and type(latest[f]) in (int, str) else latest[f] == v)
                for f, v in values.items()), "CAP baseline changed during action-hint inspection")
    if branch == "lifecycle_prepare" and request["operation"] == "delete" and values["status"] != "ORA_DELETED":
        observed["usage_observation"] = usage.observe(fetch, root,
            parent_path=workflow.ROOT_PATH + "/" + quote(observed["canonical_key"], safe=""),
            baseline=values, observed_at=now.isoformat())
    observed.update(route=policy.ROUTE, environment={"name": read["environment"], "host": read["host"]},
        observed_at=now.isoformat(), metadata_sha256=policy.digest(root),
        status_metadata=mapping["status"], destination_metadata=mapping.get("destinationProfileId", {}),
        patch_advertised=any(v.get("method") == "PATCH" for v in root.get("item", {}).get("actions", []) if isinstance(v, dict)),
        write_eligible=False, limits=["Caller-visible reads; no tenant-global absence inference",
            "Observed hints do not prove grants, provider absence, atomic protection or target qualification",
            "Used-delete/legacy routes require qualified migration evidence; native unused-delete confirms logical removal only"])
    return observed


def public(observed):
    """Only sanitized facts/hashes leave the private observation."""
    result = {"route": policy.ROUTE, "environment": observed["environment"], "observed_at": observed["observed_at"],
        "baseline_sha256": policy.digest(observed["baseline"]), "metadata_sha256": observed["metadata_sha256"],
        "state": observed["baseline"]["status"], "system_default": observed["baseline"]["isSystemDefault"],
        "destination_baseline_sha256": policy.digest(observed["destination"]["baseline"]) if observed.get("destination") else None,
        "limits": observed["limits"], "write_eligible": False}
    if "action_hints" in observed:
        result["action_hints"] = {k: v for k, v in observed["action_hints"].items()
                                  if k in {"status", "complete", "can_deactivate", "can_delete", "observed_at", "reason", "failure_class",
                                           "metadata_sha256", "response_sha256", "grants_verified", "provider_absence_verified"}}
    if "usage_observation" in observed:
        result["usage_observation"] = observed["usage_observation"]
    return result
