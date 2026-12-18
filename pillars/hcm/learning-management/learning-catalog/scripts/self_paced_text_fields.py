"""Target-bound optional Self-Paced text fields. No transport or mutations."""
from copy import deepcopy
import csv
import hashlib
import zipfile

from catalog_access import fingerprint, validate_envelope

ROOT = "learningSelfPacedItems"
PROVIDER = "learning-catalog.manage-self-paced-learning"
FIELDS = {
    "learningItemObjective": ("objective", "Objective", "objective_preview_only"),
    "learningItemIdealLearner": ("ideal_learner", "Ideal Learner", "ideal_learner_preview_only"),
}


def values(request):
    """Normalize known intake aliases without coercing, trimming or dropping text."""
    inputs = request.get("inputs", {})
    if not isinstance(inputs, dict):
        raise ValueError("Self-Paced inputs must be an object")
    result = {}
    for field, aliases in FIELDS.items():
        supplied = [inputs[k] for k in (field, *aliases) if k in inputs]
        if supplied:
            if any(type(v) is not str or not v.strip() for v in supplied):
                raise ValueError(field + " requires nonblank text; clearing is not supported")
            if any(v != supplied[0] for v in supplied):
                raise ValueError(field + " has conflicting aliases")
            result[field] = supplied[0]
    return result


def applies(request):
    if request.get("task") != "manage-self-paced-learning" or request.get("operation") not in ("create", "update"):
        return False
    inputs = request.get("inputs", {})
    return isinstance(inputs, dict) and (
        inputs.get("mode") == "demo" or any(k in inputs for f, aliases in FIELDS.items() for k in (f, *aliases)))


def observation(envelope, describe, schema):
    """Retain only relevant owner-read metadata, with the standard binding/expiry."""
    root = describe.get("Resources", {}).get(ROOT, {})
    attrs = root.get("attributes")
    section = schema.sections_by_discriminator.get(ROOT)
    return {
        **{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
        "provider": PROVIDER, "source": "REST Describe and core.data-loader UCM template/attributes",
        "metadata": {
            "rest_complete": isinstance(attrs, list) and all(isinstance(a, dict) and a.get("name") for a in attrs),
            "rest": [{k: a[k] for k in ("name", "type", "updatable", "creatable", "allowChanges", "maxLength", "precision", "lov") if k in a}
                     for a in (attrs or []) if isinstance(a, dict) and a.get("name") in FIELDS],
            "loader_complete": schema.discriminator == ROOT and schema.schema_source == "UCM_TEMPLATE"
                and section is not None and ROOT in schema.attributes,
            "template": [n for n in (section.attribute_names if section else ()) if n in FIELDS],
            "attributes": [{k: a[k] for k in ("AttributeName", "DataType", "DataLength", "LookupName") if k in a}
                           for a in schema.attributes.get(ROOT, ()) if a.get("AttributeName") in FIELDS],
        },
    }


def _limit(value):
    if type(value) is int and value > 0:
        return value
    if isinstance(value, str) and value.isdecimal() and int(value) > 0:
        return int(value)
    raise ValueError("Missing or invalid text length metadata")


def capability(metadata, field, operation):
    def answer(status, reason, limit=None):
        return {"status": status, "reason": reason, "max_length": limit, "operation": operation}
    if operation not in ("create", "update"):
        return answer("unverified", "No text-field operation contract")
    try:
        if metadata.get("rest_complete") is not True or metadata.get("loader_complete") is not True:
            return answer("unverified", "Complete REST and registered UCM metadata required")
        rest = [a for a in metadata["rest"] if a.get("name") == field]
        registered = [a for a in metadata["attributes"] if a.get("AttributeName") == field]
        occurrences = metadata["template"].count(field)
        if len(rest) > 1 or len(registered) > 1 or occurrences > 1:
            return answer("unverified", "Ambiguous field metadata")
        if not rest and not registered and not occurrences:
            return answer("unsupported", "Field absent from REST, registration and template")
        if not (len(rest) == len(registered) == occurrences == 1):
            return answer("unverified", "REST, registration and template disagree")
        r, a = rest[0], registered[0]
        if r.get("type") != "string" or a.get("DataType") != "String" or r.get("lov") or a.get("LookupName"):
            return answer("unverified", "Expected matching free-text string metadata")
        limits = [_limit(a.get("DataLength"))]
        limits.extend(_limit(r[k]) for k in ("maxLength", "precision") if k in r)
        if len(limits) == 1:
            return answer("unverified", "REST text length unavailable")
        limit = min(limits)
        allow = r.get("allowChanges")
        flag = r.get("creatable", r.get("updatable")) if operation == "create" else r.get("updatable")
        if flag is False or allow == "never" or (operation == "update" and allow == "inCreate"):
            return answer("unsupported", "Field is not writable for this operation", limit)
        if flag is not True or allow not in ("always", "inCreate"):
            return answer("unverified", "Operation writability unresolved", limit)
        return answer("supported", "Writable string in root REST, registration and UCM template", limit)
    except (KeyError, TypeError, ValueError, AttributeError):
        return answer("unverified", "Malformed or incomplete metadata")


def assess(request, fact, now=None):
    result = {"status": "satisfied", "fields": {}, "root_values": {}, "omissions": {}, "issues": []}
    if not applies(request):
        return {**result, "status": "not_applicable"}
    try:
        supplied = values(request)
        if request["inputs"].get("mode") == "demo" and set(supplied) != set(FIELDS):
            raise ValueError("Generate Objective and Ideal Learner for each demo row before final preparation")
    except ValueError as exc:
        return {**result, "status": "missing", "issues": [str(exc)]}
    if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER or not fact.get("source")):
        return {**result, "status": "unverified", "issues": ["Obtain fresh request-bound text-field metadata"]}
    metadata = fact.get("metadata", {})
    accepted = request.get("text_field_omissions", {})
    if not isinstance(accepted, dict) or any(k not in supplied or accepted[k] != supplied[k] for k in accepted):
        return {**result, "status": "missing", "issues": ["Omission decisions must name exact supplied fields and text"]}
    for field, value in supplied.items():
        c = capability(metadata, field, request["operation"])
        result["fields"][field] = c
        if c["status"] == "unverified":
            result["status"] = "unverified"
            result["issues"].append(field + ": " + c["reason"])
        elif c["max_length"] is not None and len(value) > c["max_length"]:
            result["issues"].append(field + ": text exceeds target length; do not truncate")
        elif c["status"] == "supported":
            if field in accepted:
                result["issues"].append(field + ": supported field cannot use an omission decision")
            result["root_values"][field] = value
        else:
            result["omissions"][field] = value
            if accepted.get(field) != value:
                result["issues"].append(field + ": explicit acceptance of omission required")
    if result["issues"] and result["status"] != "unverified":
        result["status"] = "missing"
    result["capability_fingerprint"] = fingerprint(metadata)
    result["decision_fingerprint"] = fingerprint({k: result[k] for k in ("fields", "root_values", "omissions")})
    return result


def validate_artifact(request, assessment, content):
    """Check the actual final DAT/ZIP bytes, never a caller's mapped-values claim.

    One normalized request per learning item number; a batch validates each row
    against the same immutable archive. Other task rules still own the load.
    """
    issues = []
    number = request.get("inputs", {}).get("learningItemNumber")
    if assessment.get("status") != "satisfied" or not isinstance(number, str) or not number:
        return ["Resolved text decisions and exact learningItemNumber are required"]
    if hashlib.sha256(content).hexdigest() != request.get("artifact_sha256"):
        return ["Final artifact hash differs from the bound request"]
    try:
        from self_paced_content_contract import bounded_dat_events
        matches = 0
        for event in bounded_dat_events(content):
            if 'dat_member' in event:
                headers = {}
                continue
            row = event['dat_row']
            if not row or not any(row):
                continue
            if len(row) < 2:
                raise ValueError("Invalid DAT row")
            section = row[1]
            if row[0] == "METADATA":
                if section in headers or len(set(row[2:])) != len(row[2:]):
                    raise ValueError("Duplicate section or attribute")
                headers[section] = row[2:]
                if section != ROOT and any(f in row[2:] for f in FIELDS):
                    issues.append("Text fields must occur only in the root section")
            elif row[0] in ("MERGE", "DELETE"):
                if section not in headers or len(row[2:]) != len(headers[section]):
                    raise ValueError("DAT row does not match metadata")
                data = dict(zip(headers[section], row[2:]))
                if section == ROOT and data.get("learningItemNumber") == number:
                    matches += 1
                    expected_action = "POST" if request["operation"] == "create" else "PATCH"
                    if row[0] != "MERGE" or data.get("RestAction") != expected_action:
                        issues.append("Root operation does not match requested operation")
                    for field in FIELDS:
                        if field in assessment["root_values"]:
                            if data.get(field) != assessment["root_values"][field]:
                                issues.append(field + ": final root value differs from preview")
                        elif field in data:
                            issues.append(field + ": unselected/omitted field must be absent")
            elif row[0] not in ("COMMENT", "SET"):
                raise ValueError("Unsupported DAT directive")
        if matches != 1:
            issues.append("Require exactly one root row matching learningItemNumber")
    except (ValueError, KeyError, UnicodeError, csv.Error, zipfile.BadZipFile, RuntimeError):
        issues.append("Unable to validate final DAT/ZIP text mapping")
    return issues


def artifact_evidence(request, assessment, content, envelope):
    return {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": "self_paced_text_fields.validate_artifact",
            "artifact_sha256": hashlib.sha256(content).hexdigest(),
            "decision_fingerprint": assessment.get("decision_fingerprint"),
            "capability_fingerprint": assessment.get("capability_fingerprint"),
            "issues": validate_artifact(request, assessment, content)}


def verify_artifact_evidence(request, assessment, proof, now=None):
    return (assessment.get("status") == "satisfied" and validate_envelope(request, proof, now)
            and proof.get("provider") == PROVIDER
            and proof.get("source") == "self_paced_text_fields.validate_artifact"
            and proof.get("artifact_sha256") == request.get("artifact_sha256")
            and proof.get("decision_fingerprint") == assessment.get("decision_fingerprint")
            and proof.get("capability_fingerprint") == assessment.get("capability_fingerprint")
            and proof.get("issues") == [])


def compare_readback(assessment, root):
    """Used only during separately requested results; omissions are not clears."""
    if assessment.get("status") != "satisfied" or not isinstance(root, dict):
        return ["Resolved decisions and a root readback are required"]
    return [field for field, value in assessment["root_values"].items() if root.get(field) != value]
