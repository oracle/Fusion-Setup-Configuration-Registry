"""Task-local HDL routing and captured Core session validation; no Fusion writes.

Capability/failure observations are assembled by the owning workflow from Core
Data Loader results, never from consultant documents. Core owns all submission.
"""
import re
from pathlib import Path

from resolve_questionnaire_compatibility import check_provenance, digest, require

CHANNELS = {"AUTO", "HDL", "DATA_LOADER", "DATA LOADER", "HDL DATA LOADER", "REST"}
TASK_CODE = "ORA_HRA_FEEDBACK_TEMPLATES"


def scope_digest(spec):
    scope = {key: spec.get(key) for key in (
        "context", "action", "operation", "template_type", "payload",
        "questionnaire_intent", "requested_questionnaire", "business_values",
        "provider_specification", "attempt_file", "require_atomic_concurrency",
    )}
    scope["current_template"] = spec.get("preflight", {}).get("current_template")
    scope["candidate_identity"] = {key: spec.get("candidate", {}).get(key)
                                   for key in ("id", "code", "name", "template_code", "version", "subscriber_code")}
    return digest(scope)


def channel(spec):
    value = spec.get("requested_channel", "AUTO")
    require(isinstance(value, str) and value.strip(), "INVALID_INPUT", "Classify the requested channel.")
    return value.strip().upper()


def select_route(spec, now=None):
    """Select Core Data Loader or fail closed; direct REST writes are unsupported."""
    requested = channel(spec)
    require(requested in CHANNELS, "UNSUPPORTED_EXECUTION_CHANNEL", "Unsupported execution channel.")
    evidence = spec.get("loader_evidence")
    scope = scope_digest(spec)
    if evidence is not None:
        check_provenance(evidence, spec.get("context"), now)
        require(evidence.get("scope_sha256") == scope and evidence.get("task_code") == TASK_CODE,
                "LOADER_SCOPE_CHANGED", "Refresh HDL Data Loader evidence for this exact scope.")
        require(evidence.get("dispatch_state") == "not_submitted", "RECONCILIATION_REQUIRED",
                "Reconcile the previous HDL Data Loader attempt and establish the unapplied scope before another route.")
    attempt = spec.get("attempt_file")
    require(not (isinstance(attempt, str) and Path(attempt).exists()), "ATTEMPT_ALREADY_EXISTS",
            "Reconcile the existing attempt before another preview or submission.")
    if requested == "REST":
        return {"status": "unsupported_request", "route": None, "write_authorized": False,
                "code": "DIRECT_REST_MUTATION_UNSUPPORTED",
                "message": "Feedback Template writes require HDL Data Loader; REST is read-only.",
                "next_action": "Request HDL Data Loader validation and approval."}
    if evidence is None:
        return {"status": "loader_preflight_required", "route": "core.data-loader",
                "message": "Check HDL Data Loader support for this Feedback Template operation.",
                "scope_sha256": scope, "write_authorized": False}
    state = evidence.get("state")
    require(state in ("available", "unavailable", "failed"), "LOADER_EVIDENCE_INVALID",
            "HDL Data Loader evidence must describe capability or the observed failure.")
    if state == "available":
        return {"route": "data_loader"}
    require(isinstance(evidence.get("reason"), str) and bool(evidence["reason"].strip()),
            "LOADER_EVIDENCE_INVALID", "Record why HDL Data Loader could not proceed.")
    if state == "failed":
        require(evidence.get("failure_class") in (
            "input_validation", "catalog_mismatch", "auth_authz", "transport_environment",
            "fusion_api", "process_timeout", "process_failed", "artifact_persistence", "approval_blocker"),
            "LOADER_EVIDENCE_INVALID", "Classify the observed HDL Data Loader failure.")
    return {"status": "blocked", "route": None, "write_authorized": False,
            "code": "LOADER_UNAVAILABLE", "reason": evidence["reason"],
            "message": "HDL Data Loader could not proceed; no direct REST write fallback is permitted.",
            "scope_sha256": scope, "next_action": "Resolve the recorded loader limitation before a new validation."}


def loader_handoff(spec, business_plan, now=None):
    """Map the already validated business request using exact Core metadata."""
    evidence = spec["loader_evidence"]
    registration = evidence.get("registration", {})
    require(registration.get("object_type") == "ADF_REST" and
            registration.get("resource") == "feedbackTemplates" and
            registration.get("task_code") == TASK_CODE and
            isinstance(registration.get("business_object"), str) and
            re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", registration["business_object"]),
            "LOADER_REGISTRATION_INVALID", "Require the exact registered Feedback Templates object from Core metadata.")
    method = business_plan["request"]["method"]
    require(method in registration.get("operations", []) and
            evidence.get("template_validated") is True and evidence.get("keys_verified") is True and
            evidence.get("relationships_verified") is True and
            evidence.get("value_semantics_verified") is True,
            "LOADER_CAPABILITY_INCOMPLETE", "Core must verify the operation, real UCM template, keys, relationships and value semantics.")
    mapping = registration.get("field_mapping", {})
    payload = business_plan["request"]["payload"]
    require(isinstance(mapping, dict) and set(payload) <= set(mapping),
            "LOADER_FIELDS_UNSUPPORTED", "HDL Data Loader must support every requested field.")
    attrs = registration.get("attributes", [])
    selected = [mapping[field] for field in payload]
    require(all(isinstance(attr, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", attr) and attr in attrs for attr in selected) and
            len(set(selected)) == len(selected) and "RestAction" in attrs and "RestAction" not in selected,
            "LOADER_MAPPING_INVALID", "Use unique live-template attributes for every requested field.")
    row = {mapping[field]: value for field, value in payload.items()}
    row["RestAction"] = method
    if method == "PATCH":
        key = registration.get("key_attribute")
        require(key in attrs and key not in row and registration.get("key_source") == "FeedbackReqTmplId",
                "LOADER_KEY_INVALID", "Require a verified existing Feedback Template key mapping.")
        row[key] = str(spec["preflight"]["current_template"]["FeedbackReqTmplId"])
    # Ordinary HDL updates use registered keys and changed fields. Only an
    # explicitly requested atomic update requires a proven concurrency mapping.
    if business_plan["request"]["conditional_headers"]:
        concurrency_attribute = registration.get("concurrency_attribute")
        require(evidence.get("concurrency_verified") is True and
                concurrency_attribute in attrs and concurrency_attribute not in row and
                isinstance(registration.get("concurrency_contract_ref"), str) and bool(registration["concurrency_contract_ref"].strip()) and
                evidence.get("conditional_headers") == business_plan["request"]["conditional_headers"],
                "LOADER_CONCURRENCY_UNSUPPORTED", "HDL Data Loader must preserve the reviewed concurrency condition.")
        row[concurrency_attribute] = business_plan["request"]["conditional_headers"]["If-Match"]
    return {"status": "data_loader_handoff", "route": "core.data-loader",
            "message": "HDL Data Loader validation is ready for Core preparation and approval.",
            "write_authorized": False, "scope_sha256": scope_digest(spec),
            "business_validation_sha256": business_plan["preview_sha256"],
            "business_object": registration["business_object"], "record": row,
            "task_code": TASK_CODE, "task_name": "Feedback Templates",
            "milestones": business_plan["milestones"],
            "activation_impact": business_plan.get("activation_impact"),
            "next_action": "Start Core interactive-session; validate captured records through Task Hook, then preview and obtain approval in that same session."}


def validate_captured_source(handoff, event):
    """Validate Core's in-memory Task Hook event; never reopen a load source.

    Core owns event provenance, frozen schema, preview binding and submission.
    This result is a business finding, not an approval or replayable envelope.
    Blank extra columns are rejected: omission and clearing are not equivalent.
    """
    require(event.get("state") == "awaiting_task_rules", "LOADER_SESSION_INVALID",
            "Use the current pending Core session, not a cancelled or saved preview.")
    records, native = event.get("records", []), event.get("nativeSources", [])
    require(isinstance(records, list) and isinstance(native, list),
            "LOADER_SOURCE_INVALID", "Expected Core captured records and native sources.")
    sections = [section for record in records for section in record.get("sections", [])]
    require(not (sections and native), "LOADER_SOURCE_INVALID", "Mixed source representations are not supported.")
    if native:
        require(len(native) == 1 and len(records) <= 1, "LOADER_SOURCE_INVALID", "Expected one native DAT source.")
        source = native[0]
        name = source.get("member", source.get("source", ""))
        require(Path(name).name == handoff["business_object"] + ".dat" and
                ("member" not in source or name == Path(name).name),
                "LOADER_SOURCE_INVALID", "Use the exact registered root DAT filename.")
        text = source.get("text")
        require(isinstance(text, str), "LOADER_SOURCE_INVALID", "Expected captured UTF-8 DAT text.")
        lines = [line for line in text.lstrip("\ufeff").splitlines()
                 if line.strip() and not (line == "COMMENT" or line.startswith("COMMENT ") or line.startswith("COMMENT|"))]
        require(len(lines) == 2, "LOADER_SOURCE_INVALID", "Expected one METADATA and one MERGE row; comments are allowed.")
        header, row = [line.split("|") for line in lines]
        require(header[:2] == ["METADATA", handoff["business_object"]] and
                row[:2] == ["MERGE", handoff["business_object"]],
                "LOADER_SOURCE_INVALID", "Only the registered object and MERGE directive are allowed.")
        columns, values = header[2:], row[2:]
    else:
        require(len(records) == 1 and len(sections) == 1, "LOADER_SOURCE_INVALID", "Expected one captured source and section.")
        section = sections[0]
        require(section.get("discriminator") == handoff["business_object"] and
                len(section.get("rows", [])) == 1 and
                section.get("directives", ["MERGE"]) == ["MERGE"],
                "LOADER_SOURCE_INVALID", "Expected one registered MERGE record.")
        columns, values = section.get("headers", []), section["rows"][0]
    require(len(columns) == len(values) and len(set(columns)) == len(columns),
            "LOADER_SOURCE_INVALID", "Columns must be unique and match the row width.")
    def scalar(value):
        return str(value).lower() if isinstance(value, bool) else str(value)
    expected = {key: scalar(value) for key, value in handoff["record"].items()}
    actual = {key: scalar(value) for key, value in zip(columns, values)}
    require(actual == expected, "LOADER_SOURCE_CHANGED",
            "Captured data differs from the validated request. Use only mapped writable fields; remove unrequested blank columns and start a fresh session.")
    return {**handoff, "source_business_validation": "passed", "write_authorized": False}
