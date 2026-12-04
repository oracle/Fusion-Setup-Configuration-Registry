#!/usr/bin/env python3
"""Check the bounded Transaction Sources experiment input; never submit a load.

This guard checks candidate scope and local evidence integrity only. It cannot
attest environment classification, acquisition authority, privileges, freshness,
waiver consent, or successful import. Core retains those execution gates.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime

TASK = "PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS"
SOURCE = "PJF_TXN_SOURCE.csv"
DOCUMENT = "PJF_TXN_DOC.csv"
ENTRY = "PJF_TXN_DOC_ENTRY.csv"
TRANSLATIONS = (
    "PJF_TXN_SOURCE_TRANSLATION.csv", "PJF_TXN_DOC_TRANSLATION.csv",
    "PJF_TXN_DOC_ENTRY_TRANSLATION.csv",
)
TRANSLATION_FIELDS = {
    TRANSLATIONS[0]: {"PJF_TXN_SOURCE.UserTransactionSource", "UserTransactionSource",
                      "Description", "Language", "SourceLang"},
    TRANSLATIONS[1]: {"PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName",
                      "DocumentName", "Description", "Language", "SourceLang"},
    TRANSLATIONS[2]: {"PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName",
                      "PJF_TXN_DOC_ENTRY.DocEntryName", "DocEntryName",
                      "Description", "Language", "SourceLang"},
}
METADATA = "ASM_SETUP_CSV_METADATA.xml"
MEMBERS = {SOURCE, DOCUMENT, ENTRY, *TRANSLATIONS, METADATA}
WAIVERS = {
    "incomplete_registry", "native_create_matching",
    "native_field_domains_and_defaults", "empty_optional_field_semantics",
    "approval_field_presence", "native_partial_outcomes",
}
SOURCE_FIELDS = {"UserTransactionSource", "BatchSize", "Description",
                 "PreProcessingExtension", "PostProcessingExtension", "PredefinedFlag"}
DOC_FLAGS = {
    "AcctDuringImport", "AdjustAccJournalFlag", "AllowBurdenFlag",
    "AllowDuplicateRefFlag", "AllowEmpOrgOverrideFlag", "CostAccJournalFlag",
    "CostedFlag", "ImportCostAccFlag", "PredefinedFlag", "ProcessFundsCheck",
    "PurgeableFlag", "SkipTxnControls", "TiebackToSource", "CommitmentFlag",
    "RevalidateFlag", "AllowInactiveSuspAssgnFlag",
}
DOC_FIELDS = {"PJF_TXN_SOURCE.UserTransactionSource", "DocumentName", "Description",
              "StartDateActive", "EndDateActive", "AcctSourceCode", "CommitmentType",
              "ExpBatchApprovalFlag", *DOC_FLAGS}
ENTRY_FLAGS = {"AllowAdjustmentsFlag", "AllowReversalFlag", "CcProcessFlag",
               "ModifyInterfaceFlag", "PredefinedFlag", "RelatedItemsFlag"}
ENTRY_FIELDS = {"PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName",
                "DocEntryName", "Description", "DocumentName",
                "SystemLinkageFunction", *ENTRY_FLAGS}
DFF = {"AttributeCategory", *(f"Attribute{i}" for i in range(1, 16))}
APPROVAL_FEATURE = "ORA_PJC_APPROVE_UNPROCESSED_COSTS"
APPROVAL_FEATURE_NAME = "Review and Approve Expenditure Batches Before Creating Project Costs"


class QualificationError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise QualificationError(message)


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def protocol_loads(content):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate qualification protocol property.")
            result[key] = value
        return result
    def invalid_constant(value):
        raise QualificationError("Nonfinite protocol number is not valid JSON.")
    return json.loads(content, object_pairs_hook=unique, parse_constant=invalid_constant)


def validate_approval_feature(response):
    """Validate a completed exact-code read; never acquire data or enable opt-in."""
    require(isinstance(response, dict) and response.get("hasMore") is False and
            isinstance(response.get("items"), list) and len(response["items"]) == 1,
            "Approval feature requires one result from a complete exact-code read.")
    row = response["items"][0]
    require(isinstance(row, dict) and row.get("FeatureCode") == APPROVAL_FEATURE and
            row.get("FeatureName") == APPROVAL_FEATURE_NAME and row.get("FeatureType") == "FEATURE",
            "Approval feature identity changed or is ambiguous; rediscover its contract.")
    require(row.get("EnabledFlag") == "Y" and row.get("ObsoleteFlag") == "N",
            "Approval feature must be explicitly enabled and non-obsolete.")
    choices = row.get("SelectedChoices")
    require(isinstance(choices, str), "Approval feature choices must use the native JSON string.")
    try:
        choices = protocol_loads(choices)
    except (ValueError, TypeError) as exc:
        raise QualificationError("Approval feature choices contain invalid JSON.") from exc
    require(choices == [APPROVAL_FEATURE + "_YES"],
            "Approval feature requires its explicit YES choice without conflicting or unknown choices.")
    return {"status": "verified_approval_feature", "feature_code": APPROVAL_FEATURE,
            "enabled": True, "production_ready": False,
            "remaining_gate": "Caller must verify selected target, acquisition authority and freshness."}


def read_package(content, environment):
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            items = archive.infolist()
            require(len(items) == len(MEMBERS) and {i.filename for i in items} == MEMBERS,
                    "Require exactly the seven native root members, without duplicates.")
            require(all(not i.flag_bits & 1 and not i.is_dir() and
                        stat.S_IFMT(i.external_attr >> 16) in {0, stat.S_IFREG} and
                        i.file_size <= 10_000_000 for i in items),
                    "Encrypted, special-file, directory or oversized native members are not eligible.")
            files = {i.filename: archive.read(i) for i in items}
        xml = files[METADATA]
        xml_text = xml.decode("utf-8-sig")
        require("\x00" not in xml_text, "Metadata must use UTF-8 XML, without NUL bytes.")
        declaration = re.match(r"^\s*<\?xml\b([^?]*)\?>", xml_text)
        encoding = re.search(r'''encoding\s*=\s*['"]([^'"]+)['"]''', declaration[1], re.I) if declaration else None
        require(encoding is None or encoding[1].casefold() in {"utf-8", "utf8"},
                "Metadata declares an unsupported XML encoding.")
        require(not re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", xml_text, re.I),
                "Unsafe metadata declaration.")
        root = ET.fromstring(xml_text)
        for tag, expected in (("ObjectShortName", TASK), ("ProcessEnv", environment),
                              ("ProcessType", "EXPORT"), ("ProcessStatus", "COMPLETED")):
            values = [(e.text or "").strip().upper() for e in root.iter()
                      if e.tag.split("}")[-1] == tag]
            require(values == [expected.upper()], "Metadata identity/status mismatch: " + tag)
        tables = {}
        for name in MEMBERS - {METADATA}:
            text = files[name].decode("utf-8-sig")
            require("\x00" not in text, "NUL bytes are not valid native CSV data: " + name)
            reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
            headers = reader.fieldnames
            require(bool(headers) and all(headers) and len(headers) == len(set(headers)),
                    "Invalid native headers: " + name)
            rows = list(reader)
            require(all(None not in r and all(v is not None for v in r.values()) for r in rows),
                    "Malformed CSV record: " + name)
            tables[name] = (headers, rows)
        for name, fields in ((SOURCE, SOURCE_FIELDS), (DOCUMENT, DOC_FIELDS), (ENTRY, ENTRY_FIELDS)):
            require(set(tables[name][0]) == fields | DFF,
                    "Native base schema changed; review before qualification: " + name)
        for name, fields in TRANSLATION_FIELDS.items():
            require(set(tables[name][0]) == fields,
                    "Native translation schema changed; review before qualification: " + name)
        return files, tables
    except (OSError, ValueError, csv.Error, ET.ParseError, zipfile.BadZipFile, RuntimeError) as exc:
        if isinstance(exc, QualificationError):
            raise
        raise QualificationError("Unreadable native package or metadata.") from exc


def hierarchy(tables):
    keys = {}
    for name, columns in (
        (SOURCE, ("UserTransactionSource",)),
        (DOCUMENT, ("PJF_TXN_SOURCE.UserTransactionSource", "DocumentName")),
        (ENTRY, ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName", "DocEntryName")),
    ):
        rows = tables[name][1]
        tuples = [tuple(row[c] for c in columns) for row in rows]
        require(all(all(k) for k in tuples) and len(tuples) == len(set(tuples)),
                "Empty or duplicate base hierarchy key: " + name)
        require(all(r["PredefinedFlag"] in {"N", "Y"} for r in rows),
                "Unresolved predefined state in baseline.")
        keys[name] = set(tuples)
    require(all((k[0],) in keys[SOURCE] for k in keys[DOCUMENT]) and
            all(k[:2] in keys[DOCUMENT] for k in keys[ENTRY]), "Orphaned baseline hierarchy.")
    parent_columns = (
        ("PJF_TXN_SOURCE.UserTransactionSource",),
        ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName"),
        ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName",
         "PJF_TXN_DOC_ENTRY.DocEntryName"),
    )
    for name, base, columns in zip(TRANSLATIONS, (SOURCE, DOCUMENT, ENTRY), parent_columns):
        rows = tables[name][1]
        tuples = [tuple(row[c] for c in (*columns, "Language")) for row in rows]
        require(all(all(k) for k in tuples) and len(tuples) == len(set(tuples)),
                "Empty or duplicate translation key: " + name)
        require(all(k[:-1] in keys[base] for k in tuples), "Orphaned translation hierarchy: " + name)
        require(all(row["SourceLang"] for row in rows), "Missing translation source language: " + name)
    return keys


def validate_qualification(protocol, template, baseline, candidate):
    require(isinstance(protocol, dict) and protocol.get("schema_version") == "1.0" and
            protocol.get("mode") == "native_create_qualification" and
            protocol.get("task_code") == TASK, "Wrong qualification protocol or task.")
    environment = protocol.get("environment", "")
    require(isinstance(environment, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", environment),
            "Explicit target environment is required.")
    require(protocol.get("environment_class") == "non-production",
            "Qualification is restricted to an independently confirmed non-production target.")
    fixture = protocol.get("fixture_id", "")
    require(isinstance(fixture, str) and re.fullmatch(r"FSCR_TXNS_Q_\d{8}_[a-f0-9]{8}", fixture),
            "Require a unique synthetic fixture identity.")
    require(protocol.get("cleanup_policy") == "retain" and
            protocol.get("automatic_retry") is False and protocol.get("automatic_polling") is False,
            "Require explicit retention, no retries and no automatic polling.")
    requests = protocol.get("waiver_requests")
    require(isinstance(requests, list) and all(isinstance(w, dict) and
            isinstance(w.get("contract"), str) and isinstance(w.get("reason"), str) and
            w["reason"].strip() for w in requests),
            "Every requested experimental waiver needs a reason.")
    require(len(requests) == len(WAIVERS) and {w.get("contract") for w in requests} == WAIVERS,
            "Waivers must enumerate only the six supported experimental unknowns.")
    hashes = protocol.get("artifact_sha256", {})
    require(isinstance(hashes, dict) and set(hashes) == {"template", "baseline", "candidate"} and all(hashes.get(name) == sha256(data)
            for name, data in (("template", template), ("baseline", baseline), ("candidate", candidate))),
            "Qualification artifacts changed or have missing hashes.")
    template_files, template_tables = read_package(template, environment)
    baseline_files, baseline_tables = read_package(baseline, environment)
    candidate_files, candidate_tables = read_package(candidate, environment)
    require(all(not rows for _, rows in template_tables.values()), "Template contains setup rows.")
    require(candidate_files[METADATA] == template_files[METADATA],
            "Candidate must preserve the exact template metadata.")
    releases = []
    for files in (template_files, baseline_files):
        root = ET.fromstring(files[METADATA])
        values = [(e.text or "").strip() for e in root.iter()
                  if e.tag.split("}")[-1] == "ProcessRelease"]
        require(len(values) == 1 and bool(values[0]), "Missing or ambiguous target release.")
        releases.append(values[0])
    require(releases[0] == releases[1], "Template and baseline releases differ.")
    require(all(template_tables[n][0] == baseline_tables[n][0] == candidate_tables[n][0]
                for n in template_tables), "Template, baseline and candidate headers differ.")
    original_keys = hierarchy(baseline_tables)
    hierarchy(candidate_tables)
    require(all(not candidate_tables[n][1] for n in TRANSLATIONS),
            "Authored translation rows are outside qualification scope.")
    require(all(len(candidate_tables[n][1]) == 1 for n in (SOURCE, DOCUMENT, ENTRY)),
            "Require exactly one source, one document and one entry.")
    requested_keys = {SOURCE: (fixture,), DOCUMENT: (fixture, fixture + "_DOC"),
                      ENTRY: (fixture, fixture + "_DOC", fixture + "_ENTRY")}
    for name, key in requested_keys.items():
        normalized = lambda t: tuple(v.strip().casefold() for v in t)
        require(normalized(key) not in {normalized(k) for k in original_keys[name]},
                "Synthetic identity collides with baseline setup: " + name)
    start = protocol.get("document_start_date", "")
    require(isinstance(start, str) and re.fullmatch(r"\d{4}/\d{2}/\d{2}", start),
            "Require an explicit YYYY/MM/DD start date.")
    try:
        datetime.strptime(start, "%Y/%m/%d")
    except ValueError as exc:
        raise QualificationError("Invalid document start date.") from exc
    expected = {
        SOURCE: {**{k: "" for k in DFF}, "UserTransactionSource": fixture,
                 "BatchSize": "10000", "Description": fixture + " qualification source",
                 "PreProcessingExtension": "", "PostProcessingExtension": "", "PredefinedFlag": "N"},
        DOCUMENT: {**{k: "" for k in DFF}, **{k: "N" for k in DOC_FLAGS},
                   "PJF_TXN_SOURCE.UserTransactionSource": fixture, "DocumentName": fixture + "_DOC",
                   "Description": fixture + " qualification document", "StartDateActive": start,
                   "EndDateActive": "", "AcctSourceCode": "", "CommitmentType": "",
                   "ExpBatchApprovalFlag": ""},
        ENTRY: {**{k: "" for k in DFF}, **{k: "N" for k in ENTRY_FLAGS},
                "PJF_TXN_SOURCE.UserTransactionSource": fixture,
                "PJF_TXN_DOC.DocumentName": fixture + "_DOC", "DocEntryName": fixture + "_ENTRY",
                "DocumentName": fixture + "_DOC", "Description": fixture + " qualification entry",
                "SystemLinkageFunction": "USG"},
    }
    # These are explicit experimental inputs, not asserted Oracle defaults.
    for name, row in expected.items():
        require(candidate_tables[name][1] == [row],
                "Candidate exceeds the fixed create-only qualification values: " + name)
        for field, value in row.items():
            if value and field not in DFF and field not in {"Description", "StartDateActive"} and \
                    "Source" not in field and field not in {"DocumentName", "DocEntryName", "PJF_TXN_DOC.DocumentName"}:
                require(any(r[field] == value for r in baseline_tables[name][1]),
                        "Experimental code/value lacks same-target baseline evidence: " + field)
    return {"status": "eligible_for_waiver_review", "task_code": TASK,
            "environment": environment, "fixture_id": fixture, "artifact_sha256": hashes,
            "intended_rows": {SOURCE: 1, DOCUMENT: 1, ENTRY: 1},
            "waivers_approved": False, "load_approved": False, "production_ready": False,
            "remaining_gates": ["Independent target/non-production, auth, privilege and acquisition checks",
                                "Explicit user acceptance of each exact experimental waiver",
                                "Matching captured package and complete Core rule results",
                                "Core retained-session exact-package approval"],
            "risks": ["Read-before-write race remains; no conditional-create guarantee",
                      "Fusion may default fields, create derived translations or persist a partial hierarchy",
                      "No automatic rollback, cleanup, retry or production qualification is established"]}


def verify_readback(protocol, template, baseline, candidate, readback):
    """Compare exported state; caller must separately verify terminal Core status."""
    validate_qualification(protocol, template, baseline, candidate)
    environment, fixture = protocol["environment"], protocol["fixture_id"]
    template_files, before = read_package(baseline, environment)
    _, intended = read_package(candidate, environment)
    after_files, after = read_package(readback, environment)
    hierarchy(after)
    def release(files):
        root = ET.fromstring(files[METADATA].decode("utf-8-sig"))
        values = [(e.text or "").strip() for e in root.iter()
                  if e.tag.split("}")[-1] == "ProcessRelease"]
        require(len(values) == 1 and bool(values[0]), "Readback has missing or ambiguous release.")
        return values[0]
    require(release(template_files) == release(after_files), "Readback target release changed.")
    columns = {
        SOURCE: ("UserTransactionSource",),
        DOCUMENT: ("PJF_TXN_SOURCE.UserTransactionSource", "DocumentName"),
        ENTRY: ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName", "DocEntryName"),
        TRANSLATIONS[0]: ("PJF_TXN_SOURCE.UserTransactionSource", "Language"),
        TRANSLATIONS[1]: ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName", "Language"),
        TRANSLATIONS[2]: ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName",
                          "PJF_TXN_DOC_ENTRY.DocEntryName", "Language"),
    }
    derived = {}
    for name, key_fields in columns.items():
        require(before[name][0] == after[name][0], "Readback headers changed: " + name)
        def index(rows):
            require(all(all(k in row and row[k] for k in key_fields) for row in rows),
                    "Readback has an empty/missing hierarchy or language key: " + name)
            keys = [tuple(row[k] for k in key_fields) for row in rows]
            require(len(keys) == len(set(keys)), "Readback has duplicate keys: " + name)
            return dict(zip(keys, rows))
        original, current = index(before[name][1]), index(after[name][1])
        require(all(key in current and current[key] == row for key, row in original.items()),
                "Pre-existing setup is missing or changed in readback: " + name)
        additions = [row for key, row in current.items() if key not in original]
        owner = "UserTransactionSource" if name == SOURCE else "PJF_TXN_SOURCE.UserTransactionSource"
        require(all(row[owner] == fixture for row in additions),
                "Readback contains additions outside the fixture: " + name)
        if name in (SOURCE, DOCUMENT, ENTRY):
            require(additions == intended[name][1], "New hierarchy differs from submitted values: " + name)
        else:
            require(bool(additions), "New hierarchy has no derived translation readback: " + name)
            base_name = (SOURCE, DOCUMENT, ENTRY)[TRANSLATIONS.index(name)]
            base = intended[base_name][1][0]
            for row in additions:
                for field, expected in (("Description", base["Description"]),
                                        ("UserTransactionSource", fixture),
                                        ("PJF_TXN_DOC.DocumentName", fixture + "_DOC"),
                                        ("DocumentName", fixture + "_DOC"),
                                        ("PJF_TXN_DOC_ENTRY.DocEntryName", fixture + "_ENTRY"),
                                        ("DocEntryName", fixture + "_ENTRY")):
                    if field in row:
                        require(row[field] == expected, "Derived translation differs from base input: " + name)
                require(bool(row.get("SourceLang")), "Missing derived translation source language: " + name)
            derived[name] = {"rows": len(additions), "languages": sorted({r["Language"] for r in additions}),
                             "source_languages": sorted({r["SourceLang"] for r in additions})}
    return {"status": "verified_create_readback", "task_code": TASK, "environment": environment,
            "fixture_id": fixture, "submitted_base_rows_match": True,
            "preexisting_rows_changed_or_missing": 0, "unexpected_additions": 0,
            "derived_translations": derived, "production_ready": False,
            "not_established": ["Repeat/upsert or case normalization", "Update clearing or omitted/null fields",
                                "Other flag combinations or business areas", "Failure atomicity or safe replay"],
            "terminal_import_status": "Must be verified independently through Core Data Loader"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    for name in ("protocol", "template", "baseline", "candidate"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--readback", type=Path,
                        help="After a separately verified terminal result, compare an independent task export.")
    args = parser.parse_args()
    try:
        repo = next(p for p in Path(__file__).resolve().parents if (p / "schemas").is_dir())
        root = args.project_root.resolve(strict=True)
        require(root.parent == repo / "project" and root.name != "_template" and
                (root / "state/project-state.json").is_file(), "Select an initialized project workspace.")
        data = {}
        for name in ("protocol", "template", "baseline", "candidate", *(("readback",) if args.readback else ())):
            path = getattr(args, name).resolve(strict=True)
            require(root in path.parents and path.is_file(), "Artifacts must remain in the selected project.")
            require(path.stat().st_size <= 70_000_000, "Qualification artifact exceeds guard size bound.")
            data[name] = path.read_bytes()
        protocol = protocol_loads(data["protocol"])
        result = (verify_readback(protocol, data["template"], data["baseline"], data["candidate"], data["readback"])
                  if args.readback else validate_qualification(protocol, data["template"], data["baseline"], data["candidate"]))
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, StopIteration) as exc:
        print(json.dumps({"status": "blocked", "failure_class": "input_validation",
                          "message": str(exc), "load_approved": False}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
