"""Pure ABO contract for commerce settings verified without a CPQ import.

The coordinator and Adaptive Search companion share this validator. This is
business provenance, never a Data Loader receipt or permission to submit.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
import re
from typing import Any, Mapping
from urllib.parse import quote

from cpq_settings_write_plan import (
    CPQ_COMMERCE_SETTINGS_PATH, CPQ_FUSION_ABO_DELTA_ACTION_LIBRARY_FUNCTION_PATH,
    FUSION_ABO_DELTA_ACTION_LIBRARY_FUNCTION_VALUE, CpqSettingsWritePlanError,
    _validate_process_selection,
)
from fusion_abo_prerequisites import FUSION_ABO_PREREQUISITE_FEATURE_CODES

PREEXISTING_SETTINGS = "preexisting_settings"


class CpqSettingsReadinessError(ValueError):
    """Existing commerce setup could not be proved for this exact workflow."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CpqSettingsReadinessError(message)


def _mapping(value: Any) -> Mapping[str, Any]:
    _require(isinstance(value, Mapping), "CPQ readiness evidence must contain complete objects.")
    return value


def _readbacks(process: str) -> list[dict[str, Any]]:
    return [
        {"id": name, "method": "GET", "http_status": 200, "endpoint_path": path}
        for name, path in (
            ("verify_fusion_abo_enabled", CPQ_COMMERCE_SETTINGS_PATH),
            ("verify_abo_delta_action_library_function", CPQ_FUSION_ABO_DELTA_ACTION_LIBRARY_FUNCTION_PATH),
            ("verify_standard_process", "/rest/v19/commerceProcesses/" + quote(process, safe="")),
        )
    ]


def validate_preexisting_cpq_verification(
    evidence: Mapping[str, Any], *, project_id: str, workflow_id: str,
    target: Mapping[str, Any], process: str,
) -> dict[str, Any]:
    """Validate the complete allowlisted proof and return stable approval scope."""
    proof = _mapping(evidence)
    _require(set(proof) == {
        "evidence_version", "verification_mode", "status", "project_id", "workflow_id", "target",
        "validated_process_variable_name", "process_selection", "process_validation", "settings", "feature_states",
        "readbacks", "verified_at",
    }, "Existing-settings proof has missing or unsupported fields; a load receipt is not this proof.")
    _require(proof.get("evidence_version") == "1.0"
             and proof.get("verification_mode") == PREEXISTING_SETTINGS
             and proof.get("status") == "completed", "Unsupported existing-settings proof.")
    _require(isinstance(project_id, str) and bool(project_id.strip())
             and isinstance(workflow_id, str) and re.fullmatch(r"[a-f0-9]{64}", workflow_id) is not None,
             "Existing-settings proof requires an exact project and workflow identity.")
    _require(proof.get("project_id") == project_id and proof.get("workflow_id") == workflow_id
             and proof.get("target") == target, "Existing-settings proof belongs to a different workflow or target.")
    _require(set(target) == {"environment", "fusion_host", "cpq_host"}
             and all(isinstance(value, str) and bool(value.strip()) for value in target.values())
             and target["fusion_host"] == target["cpq_host"], "Existing-settings target is incomplete or inconsistent.")
    _require(isinstance(process, str) and 0 < len(process) <= 255
             and process == process.strip() and not any(c in process for c in "\x00\r\n/\\")
             and proof.get("validated_process_variable_name") == process, "Existing-settings process does not match.")
    try:
        selection = _validate_process_selection(proof.get("process_selection"), process)
    except CpqSettingsWritePlanError as exc:
        raise CpqSettingsReadinessError(str(exc)) from exc
    _require(proof["process_selection"] == selection, "Existing-settings process selection is not canonical.")
    validation = _mapping(proof.get("process_validation"))
    _require(set(validation) == {"exists", "is_standard_process", "process_type"}
             and validation.get("exists") is True and validation.get("is_standard_process") is True
             and type(validation.get("process_type")) is int and validation["process_type"] == 0,
             "Existing-settings proof must verify a Standard Process with numeric processType 0.")
    _require(proof.get("settings") == {
        "enable_standard_abo": "No", "enable_fusion_abo": "Yes",
        "fusion_abo_process_variable_name": process,
        "abo_delta_action_library_function": FUSION_ABO_DELTA_ACTION_LIBRARY_FUNCTION_VALUE,
    }, "All three commerce settings and Standard ABO No must be verified.")
    states = _mapping(proof.get("feature_states"))
    _require(set(states) == set(FUSION_ABO_PREREQUISITE_FEATURE_CODES)
             and all(value is True for value in states.values()), "All four Fusion prerequisites must be verified true.")
    _require(proof.get("readbacks") == _readbacks(process), "Exact successful commerce, function and Standard Process GET evidence is required.")
    try:
        verified_at = datetime.fromisoformat(proof["verified_at"].replace("Z", "+00:00"))
        _require(verified_at.tzinfo is not None, "CPQ verification timestamp must include a timezone.")
    except (TypeError, ValueError, AttributeError) as exc:
        raise CpqSettingsReadinessError("CPQ verification timestamp is invalid.") from exc
    # New GET correlations/timestamps do not change approved business scope.
    semantic = {key: value for key, value in proof.items() if key != "verified_at"}
    digest = hashlib.sha256(json.dumps(semantic, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()
    return {"verification_mode": PREEXISTING_SETTINGS, "readiness_sha256": digest}


def build_preexisting_cpq_verification(
    preflight: Mapping[str, Any], *, project_id: str, workflow_id: str, verified_at: str,
) -> dict[str, Any]:
    """Project fresh authoritative preflight into a sanitized, non-executable proof."""
    _require(preflight.get("status") == "already_configured", "A fresh already_configured preflight is required.")
    cpq = _mapping(preflight.get("cpq_preflight"))
    _require(cpq.get("status") == "already_enabled", "CPQ preflight must confirm existing enablement.")
    commerce = _mapping(cpq.get("commerce_settings"))
    function = _mapping(cpq.get("abo_delta_action_library_function"))
    validation = _mapping(cpq.get("process_validation"))
    process = validation.get("process_variable_name")
    _require(isinstance(process, str) and validation.get("exists") is True
             and validation.get("is_standard_process") is True
             and type(validation.get("process_type")) is int and validation["process_type"] == 0,
             "The exact selected Standard Process must be verified.")
    expected_reads = _readbacks(process)
    for source, expected in zip((commerce, function, validation), expected_reads):
        audit = _mapping(source.get("audit_summary"))
        _require(all(audit.get(key) == expected[key] for key in ("method", "http_status", "endpoint_path")),
                 "Fresh preflight lacks an exact successful CPQ GET.")
    _require(function.get("is_expected") is True, "The Delta function must match its required value.")
    try:
        selection = _validate_process_selection(cpq.get("process_selection"), process)
    except CpqSettingsWritePlanError as exc:
        raise CpqSettingsReadinessError(str(exc)) from exc
    proof = {
        "evidence_version": "1.0", "verification_mode": PREEXISTING_SETTINGS, "status": "completed",
        "project_id": project_id, "workflow_id": workflow_id, "target": dict(_mapping(preflight.get("target"))),
        "validated_process_variable_name": process, "process_selection": selection,
        "process_validation": {key: validation[key] for key in ("exists", "is_standard_process", "process_type")},
        "settings": {key: commerce.get(key) for key in (
            "enable_standard_abo", "enable_fusion_abo", "fusion_abo_process_variable_name")},
        "feature_states": dict(_mapping(preflight.get("feature_states"))),
        "readbacks": expected_reads, "verified_at": verified_at,
    }
    proof["settings"]["abo_delta_action_library_function"] = function.get("configured_function")
    validate_preexisting_cpq_verification(proof, project_id=project_id, workflow_id=workflow_id,
                                        target=proof["target"], process=process)
    return proof
