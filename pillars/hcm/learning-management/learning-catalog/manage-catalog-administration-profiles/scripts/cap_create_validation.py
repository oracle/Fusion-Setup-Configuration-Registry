"""Offline, opt-in single-root POST archive checks; never authenticates or submits."""
from __future__ import annotations
import cap_visibility
import cap_environment
import cap_set_policy

from datetime import datetime, timezone
import hashlib
import io
import re
import zipfile
import json
from urllib.parse import urlsplit

# CAP policy, not a declaration that any target's schema/grants have passed.
CONTRACT = {
    "businessObject": "learningCatalogProfiles", "datFile": "learningCatalogProfiles.dat",
    "restContext": "ORA_HCM_REST", "identityField": "learningCatalogProfileNumber",
    "allowedFields": ["learningCatalogProfileNumber", "name", "description", "visibility"],
    "requiredFields": ["name", "visibility"], "maxRows": 1, "restAction": "POST",
}


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def preparation_binding(content, evidence, fingerprint, config, run_id, *, now=None):
    """Offline binding only; supplied evidence must still be independently verified."""
    validate_evidence(evidence, CONTRACT, fingerprint, now=now)
    verify_environment(evidence, config, run_id)
    summary = validate_archive(content, CONTRACT, evidence)
    binding = {"operation": "create", "archiveSha256": summary["archiveSha256"],
               "environment": evidence["environment"], "runbook": evidence["runbook"],
               "inputs": evidence["intendedFields"], "sourceFingerprint": fingerprint,
               "evidenceSha256": _digest(evidence)}
    return {"validation_purpose": "create_preparation_only", "write_eligible": False,
            "binding": binding, "bindingSha256": _digest(binding)}


def verify_preparation_approval(content, evidence, fingerprint, config, run_id,
                                prepared, approval, *, now=None):
    """Reject altered inputs/target/operation/artifact; never authorize a core call."""
    actual = preparation_binding(content, evidence, fingerprint, config, run_id, now=now)
    _require(isinstance(prepared, dict) and prepared == actual, "prepared binding changed")
    _require(isinstance(approval, dict) and approval.get("approved") is True
             and approval.get("operation") == "create"
             and approval.get("bindingSha256") == actual["bindingSha256"],
             "explicit approval of the exact preparation binding is required")
    return actual


def _require(condition, message):
    if not condition:
        raise ValueError("Create validation: " + message)


def validate_privilege_assessment(item):
    """Keep grant evidence distinct from shared runtime authorization enforcement.

    The shared loader has no effective-role lookup or grant-certificate input.
    An assessed state permits read-only preparation, not a claim of write access.
    Known denials cannot be converted into that state. The handoff must still
    complete real shared preflight before producing an approval-ready preview.
    """
    _require(isinstance(item, dict) and isinstance(item.get("source"), str)
             and bool(item["source"].strip()), "privileges requires an attributed assessment")
    _require(item.get("knownDenial", False) is False, "privileges has a known authorization denial")
    if item.get("status") == "verified":
        return
    _require(item.get("status") == "assessed"
             and item.get("enforcement") == "core.data-loader"
             and item.get("grantsVerified") is False
             and item.get("knownDenial") is False,
             "privileges requires verified evidence or an explicit shared-loader assessment; unknown is not passed")


# These are create-time server effects, not writable lifecycle fields.
SERVER_OMISSIONS = {
    "learningCatalogProfileNumber": ("server-generated", None),
    "status": ("server-defaulted", "ORA_ACTIVE"),
    # CAP VO aliases of LearningItemId and CreatedById. Entity defaults are
    # attributed in create-source-contract.md; current target evidence is still
    # required. These fields are not added to the writable CONTRACT.
    "learningCatalogProfileId": ("server-generated", None),
    "createdByPersonId": ("server-derived", None),
    "isSystemDefault": ("server-defaulted", "N"),
    "creationDate": ("server-maintained", None),
    "lastModifiedDate": ("server-maintained", None),
}


def supported_omissions(evidence, *, now=None):
    """Validate attributed omission contracts without claiming live acceptance.

    Raw fields.required markers remain unchanged. The handoff still binds the
    enclosing defaultsAndDates evidence reference to this target and its bytes.
    Unknown fields and known target contradictions cannot use this exception.
    """
    check = evidence.get("checks", {}).get("defaultsAndDates", {})
    rules = check.get("omissionRules", {})
    _require(isinstance(rules, dict), "omissionRules must be an object")
    for name, rule in rules.items():
        if name == "setId":
            _require(cap_set_policy.policy(evidence, now=now)["mode"] == "server-default",
                     "setId omission requires disabled Set filtering")
            continue
        _require(name in SERVER_OMISSIONS and isinstance(rule, dict),
                 "unsupported server omission field " + str(name))
        handling, expected = SERVER_OMISSIONS[name]
        _require(rule.get("handling") == handling
                 and isinstance(rule.get("source"), str) and bool(rule["source"].strip())
                 and rule.get("knownContradiction") is False
                 and rule.get("readbackRequired") is True,
                 "unsupported or contradictory omission contract for " + name)
        if expected is not None:
            _require(rule.get("expectedValue") == expected, "invalid create default for " + name)
        elif name == "learningCatalogProfileNumber":
            _require(evidence.get("checks", {}).get("identity", {}).get("numberMode") == "generated",
                     "number omission requires generated identity mode")
    return set(rules)


def validate_contract_fact(key, item, evidence, *, now=None):
    """Contract support permits preparation; observed runtime results stay separate."""
    _require(isinstance(item, dict) and isinstance(item.get("source"), str)
             and bool(item["source"].strip()), key + " requires attributed contract evidence")
    _require(item.get("knownContradiction", False) is False,
             key + " has contradictory target evidence")
    if item.get("status") == "verified":
        return  # Existing target-bound evidence remains readable.
    _require(item.get("status") == "contract-supported"
             and item.get("runtimeVerified") is False
             and item.get("knownContradiction") is False,
             key + " requires verified or contract-supported evidence")
    omissions = supported_omissions(evidence, now=now)
    _require("status" in omissions, "contract-supported defaults require status omission evidence")
    if evidence.get("checks", {}).get("identity", {}).get("numberMode") == "generated":
        _require("learningCatalogProfileNumber" in omissions,
                 "contract-supported identity requires number omission evidence")


def validate_evidence(evidence, contract, fingerprint, *, now=None):
    """Check the shape/binding of evaluator evidence, not invent its truth.

    Callers must evaluate source-owned rules against authorized live metadata and
    privilege assessment. A supplied status or a passing offline fixture is not
    live proof of grants; assessed privileges remain explicitly unverified.
    """
    _require(isinstance(evidence, dict), "current createEvidence is required")
    if 'rowEvidence' in evidence:
        _require(evidence.get('schemaVersion') == '2.0'
                 and evidence.get('mode') == 'single-dataset-roots', 'unsupported batch evidence version')
        rows = evidence['rowEvidence']
        _require(isinstance(rows, list) and 1 <= len(rows) <= 20, 'batch budget is 1 to 20 roots')
        ids = evidence.get('rowIds')
        _require(isinstance(ids, list) and len(ids) == len(rows)
                 and all(isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,100}', v) for v in ids)
                 and len(set(ids)) == len(ids), 'distinct stable batch row IDs are required')
        for row in rows:
            _require(isinstance(row, dict) and 'rowEvidence' not in row, 'nested batch evidence is forbidden')
            validate_evidence(row, contract, fingerprint, now=now)
            for key in ('environment', 'runbook', 'fields', 'templateFields', 'sourceFingerprint',
                        'businessObject', 'restContext', 'operation'):
                _require(row.get(key) == evidence.get(key), 'incompatible batch ' + key)
            _require(row.get('checks', {}).get('setFiltering', {}).get('profiles')
                     == rows[0].get('checks', {}).get('setFiltering', {}).get('profiles'),
                     'incompatible batch Set filtering observations')
        _require(evidence.get('checks') == rows[0]['checks'], 'batch summary evidence differs')
        _require(evidence.get('intendedFields') == [r.get('intendedFields') for r in rows],
                 'ordered batch inputs differ from per-row evidence')
        inputs = evidence['intendedFields']
        _require(all(isinstance(r, dict) for r in inputs), 'batch inputs must be objects')
        _require(all(set(r) == set(inputs[0]) for r in inputs),
                 'incompatible omissions require a reviewed correction or split')
        names = [r.get('name') for r in inputs]
        numbers = [r.get('learningCatalogProfileNumber') for r in inputs if r.get('learningCatalogProfileNumber')]
        _require(all(isinstance(n, str) and n for n in names) and len(set(names)) == len(names)
                 and len(set(numbers)) == len(numbers), 'duplicate or missing batch identity')
        return evidence
    _require(evidence.get('schemaVersion', '1.0') == '1.0', 'unsupported create evidence version')
    _require(evidence.get("sourceFingerprint") == fingerprint, "source fingerprint mismatch")
    _require(evidence.get("businessObject") == contract["businessObject"], "business object mismatch")
    _require(evidence.get("restContext") == contract["restContext"], "REST context mismatch")
    _require(evidence.get("operation") == "create", "explicit create operation is required")
    env = evidence.get("environment", {})
    _require(isinstance(env, dict), "environment is required")
    host = env.get("host", "")
    _require(isinstance(host, str), "invalid host")
    parsed = urlsplit(host)
    _require(parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username
             and not parsed.password and parsed.path == "" and not parsed.query and not parsed.fragment,
             "confirmed HTTPS origin is required")
    _require(isinstance(env.get("name"), str) and bool(env["name"].strip()), "environment name is required")
    cap_environment.identity(env['name'], host)
    runbook = evidence.get("runbook", {})
    _require(isinstance(runbook, dict) and runbook.get("status") == "active"
             and isinstance(runbook.get("runID"), str) and bool(runbook["runID"].strip())
             and isinstance(runbook.get("projectStateRef"), str) and bool(runbook["projectStateRef"].strip()),
             "active project-bound Run Book is required")
    clock = now or datetime.now(timezone.utc)
    try:
        checked = datetime.fromisoformat(evidence["verifiedAt"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(evidence["expiresAt"].replace("Z", "+00:00"))
        _require(checked.tzinfo is not None and expires.tzinfo is not None
                 and checked <= clock < expires, "evidence is expired or future-dated")
    except (KeyError, AttributeError, TypeError, ValueError) as exc:
        raise ValueError("Create validation: valid current evidence timestamps with timezone are required") from exc
    facts = evidence.get("checks", {})
    _require(isinstance(facts, dict), "checks are required")
    for key in ("registration", "fieldMapping", "duplicateCheck", "processingAcceptance"):
        item = facts.get(key, {})
        _require(isinstance(item, dict) and item.get("status") == "verified"
                 and isinstance(item.get("source"), str) and bool(item["source"].strip()),
                 key + " requires verified source evidence")
    for key in ("identity", "defaultsAndDates"):
        validate_contract_fact(key, facts.get(key), evidence, now=now)
    omissions = supported_omissions(evidence, now=now)
    validate_privilege_assessment(facts.get("privileges"))
    _require(facts["duplicateCheck"].get("matchCount") == 0
             and type(facts["duplicateCheck"].get("matchCount")) is int
             and facts["duplicateCheck"].get("complete") is True,
             "completed zero-match duplicate check is required; account absence alone is insufficient")
    _require(facts["identity"].get("numberMode") in {"supplied", "generated"}
             and facts["identity"].get("uniquenessEnforced") is True,
             "documented number handling and server uniqueness are required")
    fields = evidence.get("fields")
    _require(isinstance(fields, dict) and all(isinstance(v, dict) for v in fields.values()), "typed create fields are required")
    template = evidence.get("templateFields")
    _require(isinstance(template, list) and all(isinstance(v, str) and v for v in template)
             and len(template) == len(set(template)) and "RestAction" in template,
             "exact live template fields are required")
    for name in contract["allowedFields"]:
        field = fields.get(name, {})
        _require(isinstance(field, dict) and field.get("type") == "string"
                 and field.get("createAllowed") is True
                 and type(field.get("required")) is bool
                 and type(field.get("maxLength")) is int and field["maxLength"] > 0
                 and name in template, "missing or contradictory create metadata for " + name)
        if "enum" in field:
            _require(isinstance(field["enum"], list) and field["enum"]
                     and all(isinstance(v, str) and v for v in field["enum"]), "invalid enum metadata")
    set_policy = cap_set_policy.policy(evidence, now=now)
    allowed = set(contract["allowedFields"])
    if set_policy["mode"] == "selected":
        allowed.add("setId")
    unsupported = sorted(key for key, value in fields.items()
                         if value.get("required") and key not in allowed
                         and key not in omissions)
    _require(not unsupported, "target requires fields outside the bounded create policy: "
             + ", ".join(unsupported))
    return evidence


def _archive_records(content, contract):
    """Read bounded root DAT records without extracting or refreshing evidence."""
    _require(isinstance(content, bytes) and 0 < len(content) <= 4 * 1024 * 1024, "archive exceeds CAP size bound")
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = archive.infolist()
            _require(len(members) == 1, "exactly one DAT member is required")
            member = members[0]
            _require(member.filename == contract["datFile"] and not member.is_dir()
                     and not (member.flag_bits & 1) and member.file_size <= 1024 * 1024
                     and (member.external_attr >> 16) & 0o170000 != 0o120000,
                     "invalid, encrypted, oversized or unsafe DAT member")
            text = archive.read(member).decode("utf-8-sig")
    except (zipfile.BadZipFile, UnicodeError, RuntimeError, OSError) as exc:
        raise ValueError("Create validation: invalid ZIP or UTF-8 DAT") from exc
    lines = [line for line in text.splitlines() if line.strip()]
    _require(2 <= len(lines) <= 21, "one METADATA and 1 to 20 MERGE rows are required")
    header = lines[0].split("|")
    obj = contract["businessObject"]
    columns = header[2:]
    _require(header[:2] == ["METADATA", obj] and len(columns) == len(set(columns))
             and all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", v) for v in columns), "invalid columns or row width")
    records = []
    for line in lines[1:]:
        values = line.split("|")
        _require(values[:2] == ["MERGE", obj] and len(header) == len(values), "root MERGE only with matching row width")
        records.append(dict(zip(columns, values[2:])))
    return records


def _archive_evidence(records, evidence):
    if 'rowEvidence' in evidence:
        rows = evidence['rowEvidence']
        _require(evidence.get('schemaVersion') == '2.0' and evidence.get('mode') == 'single-dataset-roots'
                 and isinstance(rows, list) and 1 <= len(rows) <= 20
                 and len(records) == len(rows), 'batch row count or version differs')
        _require(all(isinstance(row, dict) and 'rowEvidence' not in row for row in rows),
                 'invalid batch row evidence')
        _require(evidence.get('intendedFields') == [row.get('intendedFields') for row in rows],
                 'ordered batch inputs differ from per-row evidence')
        return rows
    _require(len(records) == 1, "one METADATA and one MERGE row are required")
    return [evidence]


def _archive_summary(content, contract, records):
    return {"archiveSha256": hashlib.sha256(content).hexdigest(), "rowCount": len(records),
            "businessObject": contract["businessObject"], "restAction": "POST"}


def validate_archive(content, contract, evidence):
    """Inspect the final immutable bytes before preview; no extraction to disk."""
    records = _archive_records(content, contract)
    for row, reviewed in zip(records, _archive_evidence(records, evidence)):
        validate_record(row, contract, reviewed)
    return _archive_summary(content, contract, records)


def validate_frozen_archive(content, contract, evidence):
    """Bind retained bytes to reviewed fields without rerunning business checks."""
    records = _archive_records(content, contract)
    allowed = set(contract['allowedFields']) | {'setId'}
    for row, reviewed in zip(records, _archive_evidence(records, evidence)):
        _require(set(row) <= set(reviewed['templateFields']), 'column absent from frozen template')
        _require(row.get('RestAction') == 'POST', 'RestAction must be explicit POST')
        intended = reviewed.get('intendedFields')
        actual = {key: value for key, value in row.items() if key != 'RestAction' and value != ''}
        _require(isinstance(intended, dict) and set(intended) <= allowed and actual == intended,
                 'archive does not match reviewed intended fields')
    return _archive_summary(content, contract, records)


def validate_record(row, contract, evidence, *, now=None):
    """Validate captured structured input without constructing a DAT or ZIP."""
    _require(isinstance(row, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in row.items()), "text row required")
    _require(set(row) <= set(evidence["templateFields"]), "column absent from live template")
    _require(row.get("RestAction") == "POST", "RestAction must be explicit POST")
    allowed = set(contract["allowedFields"])
    set_policy = cap_set_policy.policy(evidence, now=now)
    if set_policy["mode"] == "selected":
        allowed.add("setId")
    elif set_policy["mode"] == "server-default":
        _require("setId" not in row, "disabled filtering requires omitting the setId column")
    _require(all(key in allowed or key == "RestAction" or value == "" for key, value in row.items()),
             "populated output-only/helper/unsupported field")
    omissions = supported_omissions(evidence, now=now)
    required = set(contract["requiredFields"]) | {
        k for k, v in evidence["fields"].items() if v.get("required") and k not in omissions}
    if set_policy["mode"] == "selected":
        required.add("setId")
    for name in required:
        _require(bool(row.get(name, "").strip()), "missing required field " + name)
    for name in allowed:
        value = row.get(name, "")
        if not value:
            continue
        if name == "setId":
            _require(cap_set_policy.set_id(value) == set_policy["expectedSetId"], "selected Set changed")
            continue
        if name == "visibility":
            _require(value in cap_visibility.CODES, "visibility must use an exact CAP code; normalize and review before packaging")
        field = evidence["fields"][name]
        _require(len(value) <= field["maxLength"] and all(ord(c) >= 32 for c in value), "invalid value for " + name)
        if "enum" in field:
            _require(value in field["enum"], "invalid enum value for " + name)
    identity = contract["identityField"]
    supplied = evidence["checks"]["identity"]["numberMode"] == "supplied"
    _require(bool(row.get(identity, "").strip()) == supplied, "number mode does not match submitted identity")
    intended = evidence.get("intendedFields")
    actual = {key: value for key, value in row.items() if key in allowed and value != ""}
    _require(isinstance(intended, dict) and actual == intended, "archive does not match reviewed intended fields")
    return {"status": "validated_record", "writeEligible": False}


def verify_environment(evidence, config, run_id):
    """Compare against core's selected context, not a caller-chosen alternate pod."""
    env = evidence["environment"]
    cap_environment.identity(env['name'], env['host'])
    cap_environment.identity(config.get('environment') or config['host'], config['host'])
    _require(config["host"] == env["host"]
             and (config.get("environment") or config["host"]) == env["name"]
             and run_id == evidence["runbook"]["runID"], "environment or Run Book binding changed")
