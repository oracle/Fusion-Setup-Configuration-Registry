"""Pure CAP lifecycle policy. Qualified assertions are not live grant proofs."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import re

ROUTE = "cap-lifecycle-shared-rest-v1"
STATES = {"activate": "ORA_ACTIVE", "deactivate": "ORA_INACTIVE", "delete": "ORA_DELETED"}
BASE_FIELDS = ("learningCatalogProfileNumber", "name", "description", "status", "visibility", "isSystemDefault")
PRESERVED = ("learningCatalogProfileNumber", "name", "description", "visibility", "isSystemDefault")


class LifecycleError(ValueError):
    def __init__(self, message, failure_class="input validation"):
        super().__init__(message)
        self.failure_class = failure_class


def require(condition, message, failure_class="input validation"):
    if not condition:
        raise LifecycleError(message, failure_class)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def utc():
    return datetime.now(timezone.utc)


def stamp(value):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        require(result.tzinfo is not None, "Evidence requires a timezone")
        return result
    except (ValueError, TypeError, AttributeError):
        raise LifecycleError("Invalid evidence timestamp") from None


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def fresh(value, now, seconds=60):
    return timedelta(0) <= now - stamp(value) <= timedelta(seconds=seconds)


def baseline(value):
    require(isinstance(value, dict) and all(f in value for f in BASE_FIELDS), "Complete CAP baseline required")
    require(all(isinstance(value[f], str) for f in BASE_FIELDS if f != "description")
            and (value["description"] is None or isinstance(value["description"], str)), "Malformed CAP baseline")
    require(value["isSystemDefault"] in {"Y", "N"}, "System-default flag is unknown")
    require(value["status"] in STATES.values(), "Profile status is unknown")


def verified(value):
    return isinstance(value, dict) and value.get("verified") is True


def assess(request, observed, evidence=None, *, now=None):
    """No-op or blocked/eligible proposal; never authorizes HTTP or mutation."""
    now = now or utc()
    operation = request["operation"]
    require(operation in STATES, "Unsupported lifecycle operation")
    value = observed["baseline"]
    baseline(value)
    require(value["learningCatalogProfileNumber"] == request["number"], "CAP identity changed")
    if "expected_state" in request:
        require(value["status"] == request["expected_state"], "Expected profile state changed")
    result = {"route": ROUTE, "operation": operation, "status": "blocked", "before": value["status"],
              "after": STATES[operation], "blockers": [], "write_eligible": False,
              "evidence_attribution": "Caller-qualified evidence; Fusion enforces the current authenticated account"}
    def block(message):
        result["blockers"].append(message)
    if operation == "delete" and value["isSystemDefault"] == "Y":
        block("System-default CAP cannot be deleted")
        return result
    if value["status"] == STATES[operation]:
        result.update(status="no_op", processing_complete=False, migration_complete=False)
        return result
    if value["status"] == "ORA_DELETED":
        block("Deleted CAP restoration is unsupported")
        return result
    if operation in {"deactivate", "delete"}:
        hint_field = "can_deactivate" if operation == "deactivate" else "can_delete"
        hint_token = "CAN_DEACTIVATE" if operation == "deactivate" else "CAN_DELETE"
        provider_names = value.get("providerNamesList")
        if provider_names is not None and (not isinstance(provider_names, str) or provider_names.strip()):
            block("Current provider information conflicts with " + operation + " eligibility")
        native = observed.get("action_hints")
        if not (isinstance(native, dict) and native.get("status") == "observed"
                and native.get("complete") is True and native.get(hint_field) is True
                and native.get("baseline_sha256") == digest(value)
                and sha(native.get("metadata_sha256")) and sha(native.get("response_sha256"))
                and fresh(native.get("observed_at"), now)):
            block("Fresh complete native " + hint_token + " observation is missing or denied")
    # Source/HAR-backed status route. No synthetic owner/grant assertions.
    # Explicit legacy owner evidence still selects its stricter contract below.
    if operation in {"activate", "deactivate"} and evidence is None:
        metadata = observed["status_metadata"]
        if not (metadata.get("type") == "string" and metadata.get("updatable") is True
                and metadata.get("allowChanges") == "always" and observed.get("patch_advertised") is True):
            block("Current root metadata does not qualify status updates")
        if not fresh(observed["observed_at"], now):
            block("Lifecycle observation is stale or future-dated")
        result.update(qualification_mode="native_status_change",
            evidence_attribution="Native eligibility and current metadata; Fusion enforces write authorization",
            completion_scope="Confirmed status update and independent preserved-settings readback only",
            concurrency_limitation="Fresh preflight detects observed drift; no atomic provider-association guarantee is claimed")
        if not result["blockers"]:
            result.update(status="eligible", completion={"processing_required": False,
                "business_effects_required": False})
        return result
    if operation == "delete" and evidence is None:
        metric = observed.get("usage_observation", {})
        metadata = observed["status_metadata"]
        if not (metadata.get("type") == "string" and metadata.get("updatable") is True
                and metadata.get("allowChanges") == "always" and observed.get("patch_advertised") is True
                and fresh(observed["observed_at"], now)):
            block("Fresh writable status metadata is required")
        if not (metric.get("complete") is True and type(metric.get("where_used_count")) is int
                and metric["where_used_count"] == 0 and metric.get("baseline_sha256") == digest(value)
                and sha(metric.get("metadata_sha256")) and sha(metric.get("response_sha256"))
                and fresh(metric.get("observed_at"), now)):
            block("Fresh zero native usage is required; used CAPs need qualified replacement/migration")
        if request.get("destination_number"):
            block("Native unused deletion cannot include a replacement")
        result.update(qualification_mode="native_unused_delete",
            completion_scope="Logical deletion acknowledged and source no longer accessible or observed deleted; no physical deletion or migration claim",
            evidence_attribution="Native CAN_DELETE and zero usage; Fusion enforces authorization",
            concurrency_limitation="Fresh preflight; no atomic provider or all-content race guarantee claimed")
        if not result["blockers"]:
            result.update(status="eligible", completion={"processing_required": False, "business_effects_required": False})
        return result
    if not isinstance(evidence, dict):
        block("Qualified target-bound lifecycle owner evidence is required; observed hints alone are insufficient")
        result["qualification_request"] = {
            "environment": observed["environment"], "operation": operation,
            "baseline_sha256": digest(value), "metadata_sha256": observed["metadata_sha256"],
            "required_sections": ["status_codes", "transition", "privileges", "provider", "eligibility",
                                  "concurrency", "completion"]
                + (["hints"] if operation == "deactivate" else [])
                + (["usage"] + (["destination"] if request.get("destination_number") else []) if operation == "delete" else []),
            "evidence_max_age_seconds": 60,
            "producer_status": "No qualified automatic owner-evidence producer is declared",
            "next_action": "Qualify and declare the product owner evidence workflow before preparation; do not convert this request into verified assertions",
        }
        return result
    allowed = {"schema_version", "environment", "operation", "observed_at", "source", "baseline_sha256",
               "metadata_sha256", "status_codes", "transition", "privileges", "provider", "eligibility",
               "concurrency", "completion", "hints", "usage", "destination"}
    require(set(evidence) <= allowed, "Unsupported lifecycle evidence fields")
    for name in ("status_codes", "transition", "privileges", "provider", "eligibility", "concurrency", "completion", "hints", "usage", "destination"):
        if name in evidence:
            require(isinstance(evidence[name], dict), "Malformed lifecycle qualification section")
    require(type(evidence.get("schema_version")) is int and evidence["schema_version"] == 1,
            "Unsupported lifecycle evidence schema")
    require(evidence.get("environment") == observed["environment"] and evidence.get("operation") == operation
            and evidence.get("baseline_sha256") == digest(value)
            and evidence.get("metadata_sha256") == observed["metadata_sha256"], "Lifecycle evidence binding changed")
    require(isinstance(evidence.get("source"), str) and evidence["source"].strip(), "Attributed evidence source required")
    if not fresh(evidence.get("observed_at"), now) or not fresh(observed["observed_at"], now):
        block("Lifecycle observation/evidence is stale or future-dated")
    metadata = observed["status_metadata"]
    if not (metadata.get("type") == "string" and metadata.get("updatable") is True
            and metadata.get("allowChanges") == "always" and observed.get("patch_advertised") is True):
        block("Current root metadata does not qualify status updates")
    codes = evidence.get("status_codes", {})
    if not verified(codes) or not isinstance(codes.get("codes"), list) or not all(isinstance(c, str) for c in codes["codes"]) or not {value["status"], STATES[operation]} <= set(codes["codes"]):
        block("Qualified status codes are missing")
    transition = evidence.get("transition", {})
    if not (verified(transition) and transition.get("from") == value["status"] and transition.get("to") == STATES[operation]):
        block("Current transition is not qualified")
    for name in ("privileges", "eligibility"):
        part = evidence.get(name)
        if not (verified(part) and part.get("allowed") is True and part.get("complete") is True):
            block("Current " + name + " evidence is missing, incomplete or denied")
    provider = evidence.get("provider", {})
    if not (verified(provider) and provider.get("complete") is True and provider.get("restricted") is False):
        block("Provider-use eligibility is missing or restricted")
    if operation == "deactivate":
        hints = evidence.get("hints", {})
        if not (verified(hints) and hints.get("complete") is True and hints.get("can_deactivate") is True):
            block("Complete current CAN_DEACTIVATE evidence is required")
    required = {"transition", "provider", "system_default"}
    if operation == "delete":
        required.add("usage")
    concurrency = evidence.get("concurrency", {})
    if not (verified(concurrency) and concurrency.get("mode") == "atomic_server_validation"
            and isinstance(concurrency.get("checks"), list) and all(isinstance(s, str) for s in concurrency["checks"])
            and required <= set(concurrency["checks"])):
        block("Atomic server protection is unqualified; no guessed batch If-Match is supported")
    completion = evidence.get("completion", {})
    if not (verified(completion) and type(completion.get("processing_required")) is bool
            and type(completion.get("business_effects_required")) is bool):
        block("Operation completion contract is unqualified")
    if operation == "delete":
        usage = evidence.get("usage", {})
        groups = usage.get("groups")
        valid_groups = isinstance(groups, dict) and bool(groups) and len(groups) <= 20
        if valid_groups:
            valid_groups = all(isinstance(k, str) and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", k)
                and isinstance(v, dict) and set(v) == {"count", "identity_sha256"}
                and type(v["count"]) is int and 0 <= v["count"] <= 1000000 and sha(v["identity_sha256"])
                for k, v in groups.items())
        if not (verified(usage) and usage.get("complete") is True and usage.get("scope") == "all_affected_associations"
                and valid_groups and type(usage.get("replacement_required")) is bool):
            block("Complete all-affected-association usage contract is required")
        elif any(v["count"] for v in groups.values()) and not usage["replacement_required"]:
            block("Used-profile deletion without a qualified replacement is unsupported")
        elif usage["replacement_required"]:
            destination = observed.get("destination")
            qualification = evidence.get("destination", {})
            if not (isinstance(destination, dict) and request.get("destination_number")
                    and destination["baseline"]["learningCatalogProfileNumber"] != value["learningCatalogProfileNumber"]
                    and destination["baseline"]["status"] == "ORA_ACTIVE"
                    and verified(qualification) and qualification.get("allowed") is True
                    and qualification.get("baseline_sha256") == digest(destination["baseline"])
                    and "destination" in concurrency.get("checks", [])):
                block("An eligible active nonself replacement with atomic protection is required")
            field = observed.get("destination_metadata", {})
            if not (field.get("updatable") is True and field.get("allowChanges") == "always"
                    and field.get("type") in {"string", "integer"}):
                block("Writable lossless destination field is unqualified")
        elif request.get("destination_number"):
            block("Destination was supplied but this contract does not require replacement")
        if completion.get("delete_confirmation_supported") is not True:
            block("Positive logical-deletion observer is unqualified")
        if valid_groups and any(v["count"] for v in groups.values()) and completion.get("migration_supported") is not True:
            block("Complete migration observer is unqualified")
    if not result["blockers"]:
        result["status"] = "eligible"
        result["completion"] = completion
    return result
