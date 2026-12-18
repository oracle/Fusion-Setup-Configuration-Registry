#!/usr/bin/env python3
"""Offline third-party/site PTP intake, artifact checks and readback reconciliation.

The caller supplies evidence from the selected FSCR workflow. This helper never
authenticates it, connects to Fusion, constructs a loader file, or submits data.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

import fsm_task_adapter as fsm

CONTRACT_PATH = Path(__file__).resolve().parents[1] / "third-party-rest-contract.json"
CONTRACT = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
FIELDS = CONTRACT["createFields"]
CONTROL = {"RequestId", "Action", "Method", "PartyRole", "PartyTypeCode", "PartyNumber", "PartySiteNumber", "PartyName", "PartySiteName"}


class ProfileError(ValueError):
    pass


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _text(value, field, maximum, *, preserve=False):
    if not isinstance(value, str):
        raise ProfileError(f"{field} must be text; preserve identifier leading zeros.")
    result = value if preserve else value.strip()
    if not result.strip() or len(result) > maximum or any(c in result for c in "\r\n|"):
        raise ProfileError(f"{field} requires nonblank text of at most {maximum} characters without DAT delimiters.")
    return result


def _boolean(value, field):
    if type(value) is bool:
        return value
    if isinstance(value, str) and value.strip().casefold() in {"y", "n", "true", "false"}:
        return value.strip().casefold() in {"y", "true"}
    raise ProfileError(f"{field} requires true/false or Y/N.")


def normalize_row(raw):
    if not isinstance(raw, dict):
        raise ProfileError("Each requested profile must be an object.")
    unknown = set(raw) - CONTROL - set(FIELDS)
    if unknown:
        raise ProfileError("Unsupported or derived create fields: " + ", ".join(sorted(unknown)))
    row = {k: v for k, v in raw.items() if v is not None and v != "" and not (isinstance(v, str) and not v.strip())}
    for field in ("PartyTypeCode", "PartyRole", "Action", "Method"):
        if isinstance(row.get(field), str):
            row[field] = row[field].strip()
    if row.get("Action", "create") != "create" or row.get("Method", "REST") != "REST":
        raise ProfileError("Third-party/site creation uses REST through core.data-loader; no update, upsert or FSM fallback.")
    typ = row.get("PartyTypeCode")
    if typ is not None and (not isinstance(typ, str) or typ not in CONTRACT["partyTypes"]):
        raise ProfileError("Select THIRD_PARTY or THIRD_PARTY_SITE; BU/LE belong to the FSM adapter.")
    if "PartyRole" in row and row["PartyRole"] not in CONTRACT["roles"]:
        raise ProfileError("PartyRole must identify customer, supplier or customer_and_supplier.")
    for field, maximum in CONTRACT["identityLengths"].items():
        if field in row:
            row[field] = _text(row[field], field, maximum)
    if typ == "THIRD_PARTY" and row.get("PartySiteName"):
        raise ProfileError("PartySiteName is site validation context; select THIRD_PARTY_SITE.")
    if typ == "THIRD_PARTY" and row.get("PartySiteNumber"):
        raise ProfileError("PartySiteNumber conflicts with THIRD_PARTY; select the site type explicitly.")
    for field, spec in FIELDS.items():
        if field in row:
            row[field] = (_boolean(row[field], field) if spec["type"] == "boolean" else
                          _text(row[field], field, spec["maxLength"], preserve=field == "RepresentativeRegistrationNumber"))
    return row


def _request(request):
    if not isinstance(request, dict) or set(request) - {"environment", "rows"}:
        raise ProfileError("Request requires environment and rows only.")
    env = _text(request.get("environment"), "environment", 200)
    if not isinstance(request.get("rows"), list) or not request["rows"]:
        raise ProfileError("Supply at least one requested profile.")
    return env, [normalize_row(row) for row in request["rows"]]


def _missing(row):
    if not row.get("PartyTypeCode"):
        return ["PartyTypeCode"]
    field = CONTRACT["partyTypes"][row["PartyTypeCode"]]["identityField"]
    missing = [] if row.get(field) else [field]
    if row.get("RepresentativeRegistrationNumber") and not row.get("CountryCode"):
        missing.append("CountryCode")
    return missing


def _conditions(row):
    conditions = {"PartyTypeCode": row["PartyTypeCode"], "PartyNumber": row["PartyNumber"]}
    if row["PartyTypeCode"] == "THIRD_PARTY_SITE":
        conditions["PartySiteNumber"] = row["PartySiteNumber"]
    return conditions


def plan(request):
    env, rows = _request(request)
    results = []
    for index, row in enumerate(rows):
        missing = _missing(row)
        results.append({"index": index, "normalized": row, "status": "AWAITING_INPUT" if missing else "LOOKUP_REQUIRED",
                        "missingFields": missing,
                        "nextAction": ("Resolve and validate supplied parent/site names through references/third-party-site-name-validation.md before helper assessment; ask for role or site selection only when needed."
                                       if "PartySiteNumber" in missing and row.get("PartySiteName") and (row.get("PartyName") or row.get("PartyNumber")) else
                                       "Reuse one applicable verified identity mapping; otherwise ask for " + ", ".join(missing)) if missing else
                                      "Verify the existing party/site and parent independently, then retrieve all exact profile matches.",
                        "lookup": {"method": "GET", "path": CONTRACT["collectionPath"], "transport": "core.fusion-api.rest-api-client",
                                   "frameworkVersion": "9", "filterFields": ["PartyTypeCode", "PartyNumber"] +
                                   (["PartySiteNumber"] if row.get("PartyTypeCode") == "THIRD_PARTY_SITE" else []),
                                   "pagination": "all pages; use shared query escaping"}})
    return {"status": "PLANNED_NOT_EXECUTED", "environment": env, "requestSha256": _digest(request),
            "rows": results, "executor": CONTRACT["executor"], "loadReady": False}


def _proof(proof, env, label):
    if (not isinstance(proof, dict) or proof.get("environment") != env or proof.get("verified") is not True
            or not isinstance(proof.get("sourceRef"), str) or not proof["sourceRef"].strip()):
        raise ProfileError(f"Verified same-environment {label} evidence with a sourceRef is required.")


def _owner(row, proof, env):
    if row.get("PartyTypeCode") not in CONTRACT["partyTypes"]:
        raise ProfileError("Ask for PartyTypeCode before owner resolution.")
    if row["PartyTypeCode"] == "THIRD_PARTY_SITE" and not row.get("PartySiteNumber"):
        raise ProfileError("Ask for the exact PartySiteNumber before selecting site evidence.")
    _proof(proof, env, "owning-party/site")
    if proof.get("PartyTypeCode") != row.get("PartyTypeCode"):
        raise ProfileError("Owner evidence party type differs.")
    if row["PartyTypeCode"] == "THIRD_PARTY" and not row.get("PartyNumber") and row.get("PartyName"):
        if type(proof.get("matchCount")) is not int or proof["matchCount"] != 1:
            raise ProfileError("Name resolution requires one verified match; ask for the party number or an exact selection.")
    canonical = dict(row)
    for field in ("PartyNumber", "PartySiteNumber", "PartyName", "PartySiteName"):
        if row.get(field) and row[field] != proof.get(field):
            raise ProfileError("Owner evidence mismatch: " + field)
    canonical["PartyNumber"] = _text(proof.get("PartyNumber"), "PartyNumber", 30)
    if row["PartyTypeCode"] == "THIRD_PARTY_SITE":
        canonical["PartySiteNumber"] = _text(proof.get("PartySiteNumber"), "PartySiteNumber", 30)
    elif not row.get("PartyNumber") and not row.get("PartyName"):
        raise ProfileError("Ask for PartyNumber or a resolvable party name before selecting owner evidence.")
    if _missing(canonical):
        raise ProfileError("Required input remains unresolved: " + ", ".join(_missing(canonical)))
    roles = proof.get("roles")
    if not isinstance(roles, list) or not roles or any(not isinstance(r, str) for r in roles) or set(roles) - {"customer", "supplier"}:
        raise ProfileError("Verified customer/supplier usage is required; bank-only profiles are outside this create route.")
    requested = ({"customer", "supplier"} if row.get("PartyRole") == "customer_and_supplier" else
                 {row["PartyRole"]} if row.get("PartyRole") else set(roles))
    if not requested <= set(roles):
        raise ProfileError("Requested customer/supplier role conflicts with owner evidence.")
    canonical["PartyRole"] = "customer_and_supplier" if len(requested) == 2 else next(iter(requested))
    canonical["verifiedRoles"] = sorted(set(roles))
    return canonical


def _identity(value):
    if type(value) is int:
        value = str(value)
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,18}", value) or int(value) <= 0:
        raise ProfileError("PartyTaxProfileId must be a positive integer or decimal text, with no precision loss.")
    return str(int(value))


def _profiles(proof, row, env):
    if (not isinstance(proof, dict) or proof.get("environment") != env or proof.get("status") != "success"
            or proof.get("authorizedScope") is not True or not isinstance(proof.get("sourceRef"), str) or not proof["sourceRef"].strip()):
        raise ProfileError("A successful authorized same-environment profile lookup is required; errors are not absence.")
    if proof.get("exactConditions") != _conditions(row):
        raise ProfileError("Profile lookup criteria do not match the exact canonical party/site.")
    pages = proof.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ProfileError("Complete profile lookup pages are required.")
    offset, found = 0, {}
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            raise ProfileError("Profile pages must be objects.")
        items, more = page.get("items"), page.get("hasMore")
        if (not isinstance(items, list) or type(more) is not bool or type(page.get("offset")) is not int
                or type(page.get("count")) is not int or page["offset"] != offset or page["count"] != len(items)
                or more != (index < len(pages) - 1) or (more and not items)):
            raise ProfileError("Incomplete or inconsistent profile pagination.")
        offset += len(items)
        for item in items:
            if not isinstance(item, dict) or any(item.get(k) != v for k, v in _conditions(row).items()):
                raise ProfileError("Returned profile belongs to another party, parent, site or type.")
            if row["PartyTypeCode"] == "THIRD_PARTY" and item.get("PartySiteNumber") not in (None, ""):
                raise ProfileError("A site profile cannot stand in for a party profile.")
            pid = _identity(item.get("PartyTaxProfileId"))
            if pid in found and found[pid] != item:
                raise ProfileError("Repeated profile identity has conflicting evidence.")
            found[pid] = item
    if len(found) > 1:
        raise ProfileError("Multiple profiles match one exact owner; investigate before creation.")
    return next(iter(found.values()), None)


def _settings(row):
    return {field: row[field] for field in FIELDS if field in row}


def _reference_checks(row, proof, env):
    checks = proof.get("referenceChecks", [])
    if not isinstance(checks, list):
        raise ProfileError("Reference checks must be a list.")
    for field, value in _settings(row).items():
        if not FIELDS[field].get("referenceValidation"):
            continue
        matching = [c for c in checks if isinstance(c, dict) and c.get("field") == field and c.get("value") == value]
        if len(matching) != 1:
            raise ProfileError("Target attribute/reference validation is required for " + field)
        _proof(matching[0], env, field)
        lookup_types = FIELDS[field].get("lookupTypes", [])
        if lookup_types and matching[0].get("lookupType") not in lookup_types:
            raise ProfileError("Exact declared lookup type evidence is required for " + field)
        if FIELDS[field].get("requireAllLookupTypesSearched") and set(matching[0].get("searchedLookupTypes", [])) != set(lookup_types):
            raise ProfileError("Complete classification lookup-type coverage is required for " + field)
        if field == "InclusiveTaxFlag" and matching[0].get("lookupCode") != ("Y" if value else "N"):
            raise ProfileError("InclusiveTaxFlag lookup code must match its verified boolean mapping.")
        if field == "RepresentativeRegistrationNumber" and matching[0].get("CountryCode") != row["CountryCode"]:
            raise ProfileError("Registration-number validation must retain its exact country context.")


def assess(request, evidence):
    env, rows = _request(request)
    if (not isinstance(evidence, dict) or evidence.get("environment") != env or not isinstance(evidence.get("rows"), list)
            or len(evidence["rows"]) != len(rows) or any(not isinstance(p, dict) for p in evidence["rows"])):
        raise ProfileError("Evidence must bind every input row in the selected environment.")
    results, seen = [], {}
    for index, (row, proof) in enumerate(zip(rows, evidence["rows"])):
        canonical = _owner(row, proof.get("owner"), env)
        existing = _profiles(proof.get("profileLookup"), canonical, env)
        identity_field = CONTRACT["partyTypes"][canonical["PartyTypeCode"]]["identityField"]
        key = (canonical["PartyTypeCode"], canonical[identity_field])
        payload = {"PartyTypeCode": canonical["PartyTypeCode"], identity_field: canonical[identity_field], **_settings(canonical)}
        result = {"index": index, "owner": canonical, "status": "ALREADY_EXISTS_SKIPPED" if existing else "READY_FOR_LOADER_PREPARATION",
                  "profileId": _identity(existing["PartyTaxProfileId"]) if existing else None,
                  "proposedCreate": None if existing else payload}
        if key in seen:
            earlier = seen[key]
            if (earlier["intent"] != payload or earlier["profileId"] != result["profileId"]
                    or earlier["parent"] != canonical["PartyNumber"] or earlier["roles"] != canonical["verifiedRoles"]):
                raise ProfileError("Conflicting requests or existence evidence for one canonical owner.")
            result.update(status="DUPLICATE_INPUT_SKIPPED", duplicateOf=earlier["index"], proposedCreate=None)
        else:
            seen[key] = {"intent": payload, "profileId": result["profileId"], "parent": canonical["PartyNumber"],
                         "roles": canonical["verifiedRoles"], "index": index}
        if not existing:
            _reference_checks(canonical, proof, env)
        results.append(result)
    return {"status": "READY_FOR_LOADER_PREPARATION" if any(r["proposedCreate"] for r in results) else "NO_LOAD_REQUIRED",
            "environment": env, "requestSha256": _digest(request), "evidenceSha256": _digest(evidence), "rows": results,
            "loadReady": False, "nextAction": "Use current core.data-loader registration/template/mapping, exact-artifact Task Hook and its approval; never POST directly."}


def _artifact_records(path, loader):
    raw = fsm._read_bytes(path)
    if len(raw) > fsm.MAX_TOTAL_BYTES:
        raise ProfileError("Prepared archive exceeds the task size limit.")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        meaningful, names = [], set()
        for info in fsm._safe_zip_infos(archive, allow_directories=True):
            if info.filename.casefold() in names:
                raise ProfileError("Duplicate archive member.")
            names.add(info.filename.casefold())
            if "__MACOSX" in Path(info.filename).parts or info.is_dir():
                continue
            if info.flag_bits & 1 or info.file_size > fsm.MAX_MEMBER_BYTES or info.file_size / max(1, info.compress_size) > fsm.MAX_COMPRESSION_RATIO:
                raise ProfileError("Unsafe or oversized archive member.")
            meaningful.append(info)
        if len(meaningful) != 1 or meaningful[0].filename != loader["businessObject"] + ".dat":
            raise ProfileError("Require one registered-root DAT only; never mix FSM metadata or other imports.")
        data = archive.read(meaningful[0]).decode("utf-8-sig")
    sections, records, identifiers = {}, [], set()
    for line in data.splitlines():
        if not line.strip():
            continue
        cells = line.split("|")
        if len(cells) < 3:
            raise ProfileError("Malformed DAT record.")
        directive, section, *values = cells
        if directive == "METADATA":
            if section in sections or len(set(values)) != len(values) or not all(values):
                raise ProfileError("Duplicate or blank DAT metadata.")
            if section not in loader["sections"] or set(values) - set(loader["sections"][section]):
                raise ProfileError("DAT attributes differ from the current loader template.")
            if section == loader["businessObject"] and set(values) - (set(FIELDS) | {"PartyTypeCode", "PartyNumber", "PartySiteNumber", "RestAction", "Identifier"}):
                raise ProfileError("Root metadata includes derived, unreviewed or system-managed fields.")
            sections[section] = values
            continue
        if directive != "MERGE" or section != loader["businessObject"] or section not in sections:
            raise ProfileError("Only root create records are allowed; no child, update or delete data.")
        if len(values) != len(sections[section]):
            raise ProfileError("DAT field count differs from its metadata.")
        record = dict(zip(sections[section], values))
        if record.pop("RestAction", None) != "POST":
            raise ProfileError("Every requested create must explicitly use RestAction POST.")
        identifier = record.pop("Identifier", None)
        if identifier is not None:
            if not identifier or identifier in identifiers:
                raise ProfileError("Each loader correlation Identifier must be nonblank and unique.")
            identifiers.add(identifier)
        record = {k: v for k, v in record.items() if v != ""}
        normalized = normalize_row(record)
        records.append(normalized)
    if not records:
        raise ProfileError("Prepared archive contains no create records.")
    return raw, records


def validate_artifact(request, evidence, artifact, loader):
    assessment = assess(request, evidence)
    env = assessment["environment"]
    _proof(loader, env, "live Data Loader contract")
    if (loader.get("businessObject") != CONTRACT["businessObjectCandidate"] or loader.get("collectionPath") != CONTRACT["collectionPath"]
            or loader.get("createSupported") is not True or not isinstance(loader.get("sections"), dict)
            or any(not isinstance(v, list) or not all(isinstance(f, str) and f for f in v) for v in loader["sections"].values())
            or loader["businessObject"] not in loader["sections"]):
        raise ProfileError("Current registered loader root, endpoint, sections and create support must match this task.")
    for field in ("templateSha256", "metadataSha256"):
        if not isinstance(loader.get(field), str) or not re.fullmatch(r"[0-9a-f]{64}", loader[field]):
            raise ProfileError("Retain current loader metadata/template digests.")
    if assessment["status"] == "NO_LOAD_REQUIRED":
        raise ProfileError("All profiles already exist or are duplicates; do not submit an archive.")
    raw, records = _artifact_records(artifact, loader)
    expected = [r["proposedCreate"] for r in assessment["rows"] if r["proposedCreate"]]
    canonical = lambda r: json.dumps(r, sort_keys=True, separators=(",", ":"))
    if Counter(map(canonical, expected)) != Counter(map(canonical, records)):
        raise ProfileError("Prepared records differ from the exact requested missing profiles/settings.")
    return {"status": "PASS_OFFLINE_TASK_CHECKS", "environment": env, "requestSha256": assessment["requestSha256"],
            "evidenceSha256": assessment["evidenceSha256"], "artifactSha256": hashlib.sha256(raw).hexdigest(),
            "loaderContractSha256": _digest(loader), "createCount": len(records), "loadReady": False,
            "nextAction": "Complete central Task Hook rule evaluation, immutable preview and candidate-specific Data Loader approval; recheck absence before submission."}


def reconcile(request, before, after):
    assessed = assess(request, before)
    if (not isinstance(after, dict) or after.get("environment") != assessed["environment"] or not isinstance(after.get("rows"), list)
            or len(after["rows"]) != len(assessed["rows"]) or any(not isinstance(p, dict) for p in after["rows"])):
        raise ProfileError("Fresh readback evidence must bind every requested row and environment.")
    outcomes = []
    for row, proof in zip(assessed["rows"], after["rows"]):
        if row["status"] == "ALREADY_EXISTS_SKIPPED":
            outcomes.append({"index": row["index"], "status": "ALREADY_EXISTS_SKIPPED", "profileId": row["profileId"]})
            continue
        if row["status"] == "DUPLICATE_INPUT_SKIPPED":
            outcomes.append({"index": row["index"], "status": "DUPLICATE_INPUT_SKIPPED", "duplicateOf": row["duplicateOf"]})
            continue
        try:
            receipt = after.get("loadReceipt", {})
            validation = after.get("taskValidation", {})
            if (not isinstance(receipt, dict) or not isinstance(validation, dict)
                    or validation.get("status") != "PASS_OFFLINE_TASK_CHECKS" or validation.get("environment") != assessed["environment"]
                    or validation.get("requestSha256") != assessed["requestSha256"] or validation.get("evidenceSha256") != assessed["evidenceSha256"]):
                raise ProfileError("The exact pre-import task-validation binding is unavailable.")
            if (receipt.get("requestSha256") != assessed["requestSha256"] or receipt.get("artifactSha256") != validation.get("artifactSha256")
                    or not re.fullmatch(r"[0-9a-f]{64}", str(receipt.get("artifactSha256", "")))):
                raise ProfileError("Load receipt is not bound to the approved request/artifact.")
            if (receipt.get("environment") != assessed["environment"] or not receipt.get("sourceRef")
                    or receipt.get("diagnosticsReviewed") is not True):
                raise ProfileError("The same-environment load receipt and full row-diagnostic review are required.")
            row_results = receipt.get("rowOutcomes", {})
            if not isinstance(row_results, dict):
                raise ProfileError("Row outcomes must be bound to original request row indices.")
            row_result = row_results.get(str(row["index"]), {})
            if not isinstance(row_result, dict):
                raise ProfileError("A row outcome must retain its status and diagnostic source.")
            if row_result.get("status") in {"failed", "skipped"} and row_result.get("sourceRef"):
                outcomes.append({"index": row["index"], "status": "NOT_CREATED_" + row_result["status"].upper(),
                                 "reason": row_result.get("reason", "Conclusive row-level noncreation; inspect the retained diagnostic."),
                                 "sourceRef": row_result["sourceRef"]})
                continue
            if row_result and row_result.get("status") not in {"succeeded", "created"}:
                raise ProfileError("The requested row outcome is unresolved; package success is insufficient.")
            if receipt.get("status") != "succeeded":
                raise ProfileError("Successful load processing is unavailable; creation is unverified.")
            def instant(value):
                try:
                    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                    if parsed.utcoffset() is None:
                        raise ValueError()
                    return parsed
                except (ValueError, TypeError, AttributeError):
                    raise ProfileError("Timezone-qualified retrieval/submission/completion times are required for creation verification.") from None
            baseline_time = instant(before["rows"][row["index"]]["profileLookup"].get("retrievedAt"))
            submitted, completed = instant(receipt.get("submittedAt")), instant(receipt.get("completedAt"))
            readback = proof.get("profileLookup")
            if not isinstance(readback, dict):
                raise ProfileError("Fresh profile readback is unavailable.")
            readback_time = instant(readback.get("retrievedAt"))
            if not baseline_time <= submitted <= completed <= readback_time:
                raise ProfileError("Readback must follow this load; pre-import absence must precede submission.")
            found = _profiles(proof.get("profileLookup"), row["owner"], assessed["environment"])
            if found is None:
                outcomes.append({"index": row["index"], "status": "NOT_CREATED", "reason": "Complete authorized readback found no matching profile."})
                continue
            roles = row["owner"]["verifiedRoles"]
            if (any(found.get(role.title() + "Flag") is not (role in roles) for role in ("customer", "supplier"))
                    or found.get("SiteFlag") is not (row["owner"]["PartyTypeCode"] == "THIRD_PARTY_SITE")):
                raise ProfileError("Persisted role/site flags do not match the verified owner.")
            if any(found.get(k) != v for k, v in _settings(row["owner"]).items()):
                raise ProfileError("Persisted profile settings differ from the requested values.")
            outcomes.append({"index": row["index"], "status": "CREATED_AND_VERIFIED", "profileId": _identity(found["PartyTaxProfileId"])})
        except ProfileError as error:
            outcomes.append({"index": row["index"], "status": "CREATION_UNVERIFIED", "reason": str(error)})
    return {"status": "RECONCILED_READBACK", "environment": assessed["environment"], "rows": outcomes, "submit": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "assess", "validate", "reconcile"))
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--artifact", type=Path)
    parser.add_argument("--loader-contract", type=Path)
    parser.add_argument("--after", type=Path)
    args = parser.parse_args()
    read = lambda p: fsm._read_json(p) if p else None
    try:
        request = read(args.request)
        if args.action == "plan":
            result = plan(request)
        elif args.action == "assess":
            result = assess(request, read(args.evidence))
        elif args.action == "validate":
            if not args.artifact:
                raise ProfileError("--artifact is required for exact-archive validation.")
            result = validate_artifact(request, read(args.evidence), args.artifact, read(args.loader_contract))
        else:
            result = reconcile(request, read(args.evidence), read(args.after))
    except (ProfileError, OSError, ValueError, TypeError, zipfile.BadZipFile, fsm.AdapterError) as error:
        print(json.dumps({"status": "BLOCKED", "stage": "third-party-profile-" + args.action, "message": str(error), "submit": False}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
