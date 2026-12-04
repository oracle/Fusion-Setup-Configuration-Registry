"""Prepare one lookup-code business update from captured evidence, offline.

No authentication, network, write, preview approval or execution is implemented.
The released maintenance profile distinguishes explicit clears from omissions.
Fresh optional/writable metadata constrains each allowed clear. Historical proof,
when explicitly supplied, is additionally validated, never discovered at runtime.
Preparation is not saved-state evidence. Evidence receipts bind supplied bytes;
the owning core client and coordinator establish that the calls actually ran.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import re
from urllib.parse import quote

_spec = importlib.util.spec_from_file_location("pjf_update_evidence", Path(__file__).with_name("resolve_dff.py"))
_evidence = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_evidence)
_spec = importlib.util.spec_from_file_location("pjf_update_numbers", Path(__file__).with_name("business_values.py"))
_numbers = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_numbers)
_spec = importlib.util.spec_from_file_location("pjf_update_sequence_qualification", Path(__file__).with_name("sequence_qualification.py"))
_sequence = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sequence)
_spec = importlib.util.spec_from_file_location("pjf_update_meaning", Path(__file__).with_name("resolve_meaning.py"))
_meaning = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_meaning)
UpdateError = _evidence.DffError
stop = _evidence.stop
PARENT = _evidence.PARENT
PARENT_PATH = _evidence.BASE + "/standardLookups/" + PARENT
SKILL_ID = "erp.project-financial-management.burdening.manage-burden-cost-base-types"
REPO = Path(__file__).resolve().parents[1].parents[4]
FIELDS = {"name": "Meaning", "description": "Description", "enabled": "EnabledFlag",
          "start_date": "StartDateActive", "end_date": "EndDateActive",
          "display_sequence": "DisplaySequence", "tag": "Tag"}
AUDIT = {"LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin"}
CLEAR_TYPES = {"Description": "string", "Tag": "string",
               "EndDateActive": "date", "DisplaySequence": "integer"}


def optional_clear_contract(native, attribute, metadata_ref):
    """Apply only this task's explicit optional-field maintenance contract."""
    if native not in CLEAR_TYPES:
        stop("unsupported_clear", "This field has no released clear operation: " + native)
    if attribute.get("mandatory") is not False:
        stop("metadata_unknown", native + " clear requires explicitly optional deployed metadata")
    if attribute.get("type") != CLEAR_TYPES[native]:
        stop("metadata_unknown", native + " does not match the released clear datatype")
    if native == "DisplaySequence" and (type(attribute.get("precision")) is not int
                                        or attribute["precision"] != 18):
        stop("metadata_unknown", "Sequence clear requires the deployed 18-digit integer profile")
    return {"native_field": native, "native_clear_value": None,
            "authority": "ora-resource/ora_input_validation.md#maintenance-field-presence",
            "metadata_authority": metadata_ref, "saved_state_verified": False}


def code_path(code, fields=None):
    """Apply the ordinary-update profile; omitted scope retains protection."""
    if not isinstance(code, str) or not code or len(code) > 30 or any(ord(c) < 32 for c in code):
        stop("invalid_identity", "Require one exact existing code of at most 30 characters")
    other_enabled_only = code == "OTHER" and isinstance(fields, dict) and set(fields) == {"enabled"}
    if code in {"INDIRECT COST", "OTHER"} and not other_enabled_only:
        stop("protected_code", "Protected seeded codes cannot be changed")
    return PARENT_PATH + "/child/lookupCodes/" + quote(code, safe="")


def row_identity(row, code, request):
    if row.get("LookupCode") != code or row.get("LookupType", PARENT) != PARENT:
        stop("invalid_identity", "Returned lookup code or parent differs from the requested identity")
    links = row.get("links")
    if (not isinstance(links, list) or not all(isinstance(link, dict) and isinstance(link.get("rel"), str) for link in links)):
        stop("invalid_identity", "Lookup-code identity requires a structured link collection")
    identity_links = [link for link in links if link["rel"] in {"self", "canonical"}]
    if not all(isinstance(link.get("href"), str) and bool(link["href"]) for link in identity_links):
        stop("invalid_identity", "Lookup-code identity links require exact item paths")
    paths = {_evidence.item_path(link["href"], request["target"], PARENT_PATH + "/child/lookupCodes/")
             for link in identity_links}
    if paths != {code_path(code, request.get("fields"))}:
        stop("invalid_identity", "Require the exact same-target canonical lookup-code identity")


def text_clear_proof(proof, request, current_metadata=None, current_capture=None, native="Tag"):
    """Verify one retained same-resource clear experiment, not a boolean attestation."""
    if not isinstance(proof, dict):
        stop("clear_semantics_unverified", native + " clear requires captured successful null-PATCH and exact GET verification")
    if native not in {"Tag", "Description"} or proof.get("native_field", "Tag") != native:
        stop("invalid_evidence", "Clear qualification belongs to a different native field")
    # The business request's own evidence remains fresh. A retained semantics
    # experiment has a separate metadata-anchored chronology and is reusable
    # only while the complete deployed metadata bytes still match exactly.
    _evidence.bound(current_metadata, request, _evidence.DESCRIBE)
    _evidence.bound(current_capture, request, code_path(request["code"]))
    historical_metadata = proof.get("metadata")
    if not isinstance(historical_metadata, dict) or not isinstance(historical_metadata.get("receipt"), dict):
        stop("missing_evidence", native + " clear proof requires its captured prequalification deployed metadata")
    metadata_time = _evidence.instant(historical_metadata["receipt"].get("captured_at"))
    historical_request = {**request, "not_before": metadata_time.isoformat()}
    _evidence.bound(historical_metadata, historical_request, _evidence.DESCRIBE)
    if historical_metadata["receipt"]["sha256"] != current_metadata["receipt"]["sha256"]:
        stop("clear_metadata_changed", "Deployed metadata changed since the retained " + native + " clear qualification")
    code = proof.get("code")
    endpoint = code_path(code)
    before, before_ref = _evidence.bound(proof.get("before"), historical_request, endpoint)
    after, after_ref = _evidence.bound(proof.get("after"), historical_request, endpoint)
    row_identity(before, code, request)
    row_identity(after, code, request)
    if any(native not in row for row in (before, after) for native in FIELDS.values()):
        stop("missing_evidence", "Clear qualification must explicitly acquire every preserved ordinary property before and after")
    capture = proof.get("patch", {})
    if not isinstance(capture, dict) or not isinstance(capture.get("receipt"), dict):
        stop("invalid_evidence", "Clear proof PATCH capture and receipt must be structured objects")
    receipt, raw = capture.get("receipt", {}), capture.get("response")
    if (receipt.get("environment") != request["environment"] or receipt.get("target") != request["target"]
            or receipt.get("method") != "PATCH" or receipt.get("http_status") != 200
            or receipt.get("endpoint") != endpoint or not receipt.get("source_ref")):
        stop("invalid_evidence", "Clear proof requires the same-target successful PATCH receipt")
    when = _evidence.instant(receipt.get("captured_at"))
    if not (metadata_time <= _evidence.instant(proof["before"]["receipt"]["captured_at"]) <= when <=
            _evidence.instant(proof["after"]["receipt"]["captured_at"]) <=
            _evidence.instant(current_capture["receipt"]["captured_at"]) <= datetime.now(timezone.utc)):
        stop("invalid_evidence", "Clear proof must order metadata, before GET, PATCH, after GET and fresh current GET")
    body = receipt.get("request_body")
    if (not isinstance(body, str) or hashlib.sha256(body.encode()).hexdigest() != receipt.get("request_sha256")
            or _evidence.strict_json(body) != {native: None}):
        stop("invalid_evidence", "Clear proof must bind the exact one-field null " + native + " request bytes")
    if not isinstance(raw, str) or hashlib.sha256(raw.encode()).hexdigest() != receipt.get("sha256"):
        stop("hash_mismatch", "Clear PATCH response differs from its receipt")
    response = _evidence.strict_json(raw)
    if not isinstance(response, dict):
        stop("invalid_evidence", "Clear PATCH response must be a resource object")
    row_identity(response, code, request)
    if any(native not in response for native in FIELDS.values()):
        stop("missing_evidence", "Clear PATCH response omits an ordinary property required for verification")
    if not isinstance(before.get(native), str) or not before[native] or after.get(native, "missing") is not None:
        stop("clear_semantics_unverified", "Clear proof requires an existing nonblank " + native + " followed by literal null")
    if response.get(native, "missing") is not None:
        stop("clear_semantics_unverified", "Successful clear response did not return literal null " + native)
    if set(before) != set(after) or any(before[k] != after[k] for k in before if k not in AUDIT | {native, "links"}):
        stop("unexpected_change", "Clear proof changed an omitted non-audit field")
    if any(response.get(k, object()) != before[k] for k in before if k not in AUDIT | {native, "links"}):
        stop("unexpected_change", "Clear PATCH response changed an omitted non-audit field")
    return {"code": code, "native_field": native, "native_clear_value": None,
            "before_ref": before_ref, "patch_ref": receipt["source_ref"], "after_ref": after_ref,
            "request_sha256": receipt["request_sha256"], "qualification_metadata_sha256":historical_metadata["receipt"]["sha256"],
            "qualification_metadata_ref":historical_metadata["receipt"]["source_ref"]}


def tag_clear_proof(proof, request, current_metadata=None, current_capture=None):
    return text_clear_proof(proof, request, current_metadata, current_capture, "Tag")


def selected_project(input_path=None, explicit_root=None):
    """Resolve only an explicitly selected or input-contained FSCR project."""
    inferred = None
    if input_path is not None:
        lexical = Path(input_path).absolute()
        path = Path(input_path).resolve(strict=True)
        projects = (REPO / "project").resolve(strict=True)
        selected_path = lexical if lexical.is_relative_to(projects) else path
        if selected_path.is_relative_to(projects):
            parts = selected_path.relative_to(projects).parts
            if len(parts) < 2:
                stop("invalid_project", "Business input must be inside one selected project workspace")
            inferred = (projects / parts[0]).resolve(strict=True)
            if not path.is_relative_to(inferred):
                stop("invalid_project", "Business input symlink escapes its selected project")
    root = Path(explicit_root).resolve(strict=True) if explicit_root is not None else inferred
    if root is None:
        return None
    if root.parent != (REPO / "project").resolve(strict=True) or root.name == "_template" or not root.is_dir():
        stop("invalid_project", "Require one selected project/<project_id> workspace")
    if inferred is not None and root != inferred:
        stop("invalid_project", "Explicit project root differs from the business input's project")
    return root


def discover_text_clear_proof(project_root, request, evidence, native="Tag"):
    """Select reviewed domain evidence from the project index, never a scan."""
    root = selected_project(explicit_root=project_root)
    if root is None:
        stop("clear_semantics_unverified", "A selected project or explicit retained " + native + " clear proof is required")
    index_path = root / "artifacts/artifact-index.json"
    state_path = root / "state/project-state.json"
    for path in (index_path, state_path):
        if not path.resolve(strict=True).is_relative_to(root):
            stop("invalid_project", "Project identity or artifact index escapes the selected workspace")
    index = _evidence.strict_json(index_path.read_text())
    state = _evidence.strict_json(state_path.read_text())
    if (not isinstance(index, dict) or not isinstance(state, dict)
            or index.get("project_id") != root.name or state.get("project_id") != root.name
            or not isinstance(index.get("artifacts"), list)):
        stop("invalid_project", "Project state and artifact index must identify the same selected project")
    lookup = {"lookup_authority":"artifacts/artifact-index.json", "project_id":root.name,
              "index_sha256":hashlib.sha256(index_path.read_bytes()).hexdigest(),
              "selection_policy":"Unique newest valid reviewed/approved validation_result for this exact skill; qualification after-GET time",
              "rejected_candidates":[], "execution_authorized":False}
    eligible = [a for a in index["artifacts"] if isinstance(a, dict)
                and a.get("artifact_type") == "validation_result" and isinstance(a.get("status"), str)
                and a["status"] in {"reviewed", "approved"}
                and a.get("skill_id") == SKILL_ID]
    lookup["eligible_candidates"] = len(eligible)
    valid = []
    for artifact in eligible:
        label = {"artifact_id":artifact.get("artifact_id"), "registered_location":artifact.get("location")}
        try:
            if not isinstance(artifact.get("artifact_id"), str) or not artifact["artifact_id"].strip():
                stop("invalid_artifact_registration", "Qualification registration requires its project artifact identity")
            location = artifact.get("location")
            if (not isinstance(location, str) or not location or Path(location).is_absolute()
                    or ".." in Path(location).parts or "\\" in location or Path(location).suffix.lower() != ".json"):
                stop("invalid_artifact_path", "Qualification must be a safe registered relative JSON artifact")
            relative = Path(location)
            if relative.parts and relative.parts[0] == "project":
                path = (REPO / relative).resolve(strict=True)
            else:
                path = (root / relative).resolve(strict=True)
            if not path.is_relative_to(root / "artifacts") or not path.is_file():
                stop("invalid_artifact_path", "Qualification artifact must stay inside this project's artifacts")
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if artifact.get("checksum") != digest:
                stop("invalid_artifact_registration", "Registered qualification checksum is missing or differs from the artifact bytes")
            proof = _evidence.strict_json(raw.decode("utf-8"))
            text_clear_proof(proof, request, evidence["metadata"], evidence["current"], native)
            stamp = _evidence.instant(proof["after"]["receipt"]["captured_at"])
            valid.append({"proof":proof, "stamp":stamp, "artifact_ref":str(path.relative_to(root)),
                          "artifact_id":artifact.get("artifact_id"), "artifact_sha256":digest})
        except (UpdateError, OSError, ValueError, KeyError, TypeError) as exc:
            lookup["rejected_candidates"].append({**label, "code":getattr(exc, "code", "invalid_evidence"), "reason":str(exc)})
    if not valid:
        error = UpdateError("clear_semantics_unverified", "No valid registered " + native + " clear qualification matches this target and current deployed metadata")
        error.lookup_evidence = lookup
        error.native_field = native
        raise error
    newest = max(item["stamp"] for item in valid)
    finalists = [item for item in valid if item["stamp"] == newest]
    if any(item["proof"] != finalists[0]["proof"] for item in finalists[1:]):
        lookup["ambiguous_candidates"] = [{k:v for k,v in item.items() if k not in {"proof","stamp"}} for item in finalists]
        error = UpdateError("ambiguous_reference", "Newest registered " + native + " clear qualifications differ; select an authoritative qualification explicitly")
        error.lookup_evidence = lookup
        error.native_field = native
        raise error
    chosen = sorted(finalists, key=lambda item:(item["artifact_ref"], str(item["artifact_id"])))[0]
    lookup["selected"] = {k:v for k,v in chosen.items() if k not in {"proof","stamp"}}
    lookup["selected"]["qualification_completed_at"] = newest.isoformat()
    return chosen["proof"], lookup


def discover_tag_clear_proof(project_root, request, evidence):
    return discover_text_clear_proof(project_root, request, evidence, "Tag")


def prepare_update(request, evidence, project_root=None):
    if not isinstance(request, dict) or set(request) != {"environment", "target", "not_before", "code", "fields"}:
        stop("invalid_request", "Require environment, target, not_before, exact code and business fields")
    if not isinstance(request["environment"], str) or not request["environment"]:
        stop("invalid_request", "Require the selected environment")
    _evidence.origin(request["target"])
    if _evidence.instant(request["not_before"]) > datetime.now(timezone.utc):
        stop("invalid_request", "Request start cannot be future-dated")
    fields = request["fields"]
    if not isinstance(fields, dict) or not fields or set(fields) - FIELDS.keys():
        stop("invalid_input", "Use a nonempty ordinary business field delta only; identity, DFF, parent and translations have separate boundaries")
    endpoint = code_path(request["code"], fields)
    if not isinstance(evidence, dict):
        stop("missing_evidence", "Require fresh parent, metadata and exact current code evidence")
    parent, parent_ref = _evidence.bound(evidence.get("parent"), request, PARENT_PATH)
    if parent.get("LookupType") != PARENT:
        stop("invalid_identity", "The fixed parent lookup must match PJF_COST_BASE_TYPE")
    metadata, metadata_ref = _evidence.bound(evidence.get("metadata"), request, _evidence.DESCRIBE)
    current, current_ref = _evidence.bound(evidence.get("current"), request, endpoint)
    row_identity(current, request["code"], request)
    if any(native not in current for native in FIELDS.values()):
        stop("missing_evidence", "Current row must explicitly acquire every ordinary business property; missing is not null")
    try:
        schema = metadata["Resources"]["standardLookups"]["children"]["lookupCodes"]
        attributes = schema["attributes"]
        actions = schema["item"]["actions"]
    except (KeyError, TypeError):
        stop("metadata_unknown", "Missing deployed lookup-code attributes or item operations")
    if (not isinstance(attributes, list) or not all(isinstance(a, dict) for a in attributes)
            or not isinstance(actions, list) or not all(isinstance(a, dict) for a in actions)):
        stop("metadata_unknown", "Deployed attribute and operation collections must be complete objects")
    if not any(a.get("method") == "PATCH" and a.get("name") == "update" for a in actions):
        stop("unsupported_operation", "Deployed lookup-code item does not advertise update PATCH")
    payload, mappings, clear_proofs, clear_lookups, clear_contracts = {}, [], {}, {}, {}
    sequence_qualification = None
    meaning_collection_ref = None
    meaning_language = None
    for business, supplied in fields.items():
        native = FIELDS[business]
        matches = [a for a in attributes if a.get("name") == native]
        if len(matches) != 1 or matches[0].get("updatable") is not True or matches[0].get("allowChanges") not in (None, "always"):
            stop("unsupported_field", "Requested native field is not uniquely writable in deployed metadata: " + native)
        if native not in current:
            stop("missing_evidence", "Current row omits requested native field: " + native)
        if supplied is None:
            stop("invalid_input", "Explicit null is not omission; use an exact empty string for a supported optional-field clear")
        if business in {"name", "description", "tag"}:
            maximum = {"name": 80, "description": 240, "tag": 150}[business]
            try:
                deployed_max = int(matches[0]["maxLength"])
                if matches[0].get("type") != "string" or deployed_max < 1:
                    raise ValueError()
            except (KeyError, ValueError, TypeError):
                stop("metadata_unknown", "Requested text field requires its deployed maximum length")
            maximum = min(maximum, deployed_max)
            if not isinstance(supplied, str) or len(supplied) > maximum:
                stop("invalid_value", business + " must be text within its task length limit")
            if supplied == "" and business in {"tag", "description"}:
                clear_contracts[native] = optional_clear_contract(native, matches[0], metadata_ref)
                key = business + "_clear_verification"
                if key in evidence:
                    clear_proofs[native] = text_clear_proof(evidence[key], request, evidence["metadata"], evidence["current"], native)
                value = None
            elif not supplied.strip():
                stop("unsupported_clear", "Only exact empty Tag/Description requests can clear; name and whitespace-only updates are not inferred")
            else:
                value = supplied
            if business == "name" and value != current[native]:
                current_receipt = evidence["current"]["receipt"]
                try:
                    if "meaning_translations" in evidence:
                        indexed, language, meaning_collection_ref, latest = _meaning.body_projection(
                            request, evidence.get("meaning_collection"), evidence["meaning_translations"])
                        _meaning.body_current(request, evidence, indexed, language, latest, request["code"])
                        rows = list(indexed.values())
                    else:
                        language = _meaning.response_language(current_receipt)
                        rows, meaning_collection_ref = _meaning.complete_collection(request, evidence.get("meaning_collection"), language)
                        collection_receipt = evidence["meaning_collection"]["receipt"]
                        if _evidence.instant(current_receipt["captured_at"]) < _evidence.instant(collection_receipt["captured_at"]):
                            stop("invalid_evidence", "Exact current item read must follow the Meaning collection")
                        selected = [row for row in rows if row["LookupCode"] == request["code"]]
                        if len(selected) != 1 or selected[0]["Meaning"] != current["Meaning"]:
                            stop("identity_drift", "Collection does not agree with the current code and Meaning")
                    if any(row["LookupCode"] != request["code"] and row["Meaning"] == value for row in rows):
                        stop("duplicate_meaning", "Another code already has the requested exact Meaning")
                    meaning_language = ({"projection_language": language, "authority": "body_projection"}
                                        if "meaning_translations" in evidence else
                                        {"response_language": language, "authority": "response_header"})
                except _meaning.ev.DffError as exc:
                    stop(exc.code, str(exc))
        elif business == "enabled":
            if type(supplied) is bool:
                value = "Y" if supplied else "N"
            elif supplied in ("yes", "no"):
                value = "Y" if supplied == "yes" else "N"
            else:
                stop("invalid_value", "enabled must be yes/no or boolean; omission preserves current state")
        elif business == "display_sequence":
            if supplied == "" and isinstance(supplied, str):
                clear_contracts[native] = optional_clear_contract(native, matches[0], metadata_ref)
                value = None
            else:
                try:
                    value = _numbers.normalize_sequence(supplied)
                except ValueError as exc:
                    stop("invalid_value", str(exc))
                if isinstance(supplied, Decimal) and supplied != value:
                    try:
                        sequence_qualification = _sequence.resolve_business_profile(request, evidence)
                    except _sequence.ev.DffError as exc:
                        stop(exc.code, str(exc))
        elif business == "end_date" and supplied == "":
            clear_contracts[native] = optional_clear_contract(native, matches[0], metadata_ref)
            value = None
        else:
            try:
                if not isinstance(supplied, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", supplied):
                    raise ValueError()
                value = date.fromisoformat(supplied).isoformat()
            except ValueError:
                stop("invalid_value", "Supply a real YYYY-MM-DD date; only an exact empty end_date has a released clear operation")
        mappings.append({"business_field": business, "presence": "supplied", "requested_input": supplied,
                         "native_property": native, "native_value": value, "current_native_value": current[native],
                         "source": "explicit_business_input", "default_provenance": "No update default",
                         "metadata_authority": metadata_ref,
                         "changed": current[native] != value})
        if native in clear_contracts:
            mappings[-1].update(intent="clear", clear_contract=clear_contracts[native])
        elif business == "display_sequence":
            mappings[-1].update(_numbers.sequence_mapping(supplied))
        if current[native] != value:
            payload[native] = value
    merged = {**current, **payload}
    for native in ("StartDateActive", "EndDateActive"):
        old = merged.get(native)
        if old is not None:
            try:
                if not isinstance(old, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", old):
                    raise ValueError()
                date.fromisoformat(old)
            except ValueError:
                stop("invalid_current_state", "Cannot validate resulting row with an unknown existing effective date")
    if merged.get("StartDateActive") and merged.get("EndDateActive") and merged["EndDateActive"] < merged["StartDateActive"]:
        stop("invalid_date_range", "Resulting end date cannot precede the preserved or supplied start date")
    return {"status": "prepared_local_only" if payload else "no_change_local_only", "environment": request["environment"],
            "target": request["target"], "code": request["code"], "method": "PATCH" if payload else None,
            "endpoint": endpoint if payload else None, "execution_authorized":False,
            "payload": payload, "mappings": mappings,
            "meaning_collection_ref": meaning_collection_ref,
            "meaning_language": meaning_language,
            "preserved_omitted_business_values": {native: current[native] for business, native in FIELDS.items() if business not in fields},
            "evidence_bindings": {"parent": parent_ref, "metadata": metadata_ref, "current": current_ref},
            "tag_clear_verification": clear_proofs.get("Tag"), "tag_clear_lookup": clear_lookups.get("Tag"),
            "description_clear_verification": clear_proofs.get("Description"),
            "description_clear_lookup": clear_lookups.get("Description"), "submitted": False,
            "clear_contracts": clear_contracts,
            "sequence_normalization_verification": sequence_qualification,
            "pending": ["task graph and active project gates", "fresh exact code drift check", "owning capability preview and approval",
                        "single core client PATCH only when payload is nonempty", "exact GET and applicable native export verification"] if payload else []}


def verify_update(request, evidence, after):
    """Verify an actual owning-workflow GET; never perform or retry a write."""
    prepared = prepare_update(request, evidence)
    endpoint = code_path(request['code'], request['fields'])
    before, _ = _evidence.bound(evidence['current'], request, endpoint)
    saved, saved_ref = _evidence.bound(after, request, endpoint)
    row_identity(saved, request['code'], request)
    if _evidence.instant(after['receipt']['captured_at']) < _evidence.instant(evidence['current']['receipt']['captured_at']):
        stop('stale_evidence', 'Saved-state GET must not precede the current-state GET')
    expected = {**before, **prepared['payload']}
    ignored = AUDIT | {'links'}
    if (set(saved) - ignored != set(expected) - ignored
            or any(type(saved[k]) is not type(value) or saved[k] != value
                   for k, value in expected.items() if k not in ignored)):
        stop('verification_mismatch', 'Saved code differs from the requested delta or preserved omitted values')
    return {'status': 'verified_code_get_only', 'code': request['code'],
            'requested_native_values': prepared['payload'], 'after_authority': saved_ref,
            'preserved_omitted_business_values': prepared['preserved_omitted_business_values'],
            'execution_authorized': False, 'submitted': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--project-root", type=Path, help="Selected project; otherwise infer it from a project-contained input")
    parser.add_argument("--after", type=Path, help="Actual post-write GET capture for offline saved-state verification")
    args = parser.parse_args()
    try:
        data = _numbers.strict_business_json(args.input.read_text())
        root = selected_project(args.input, args.project_root)
        result = (verify_update(data['request'], data['evidence'], _evidence.strict_json(args.after.read_text()))
                  if args.after else prepare_update(data["request"], data["evidence"], root))
        print(json.dumps(result, indent=2, default=_numbers.json_default))
        return 0
    except (UpdateError, OSError, ValueError, KeyError, TypeError) as exc:
        result = {"status": "blocked", "code": getattr(exc, "code", "invalid_input"), "message": str(exc)}
        if hasattr(exc, "lookup_evidence"):
            result[getattr(exc, "native_field", "Tag").lower() + "_clear_lookup"] = exc.lookup_evidence
        print(json.dumps(result))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
