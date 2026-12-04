"""Validate base hierarchy and the skill's UI-aligned creation policy in an FSM ZIP."""
import argparse
import csv
import io
import json
from pathlib import Path
import zipfile

MEMBERS = ("PJF_TXN_SOURCE.csv", "PJF_TXN_DOC.csv", "PJF_TXN_DOC_ENTRY.csv")
POLICY_COLUMNS = {
    MEMBERS[1]: {"CommitmentFlag", "CommitmentType", "CostedFlag", "AllowBurdenFlag"},
    MEMBERS[2]: {"ModifyInterfaceFlag"},
}


def rows(archive, member):
    try:
        reader = csv.DictReader(io.StringIO(archive.read(member).decode("utf-8-sig")))
        return list(reader), set(reader.fieldnames or ())
    except KeyError as error:
        raise ValueError("Missing required member: " + member) from error


def validate(path):
    with zipfile.ZipFile(path) as archive:
        tables = {member: rows(archive, member) for member in MEMBERS}
    source_rows, document_rows, entry_rows = (tables[member][0] for member in MEMBERS)
    issues = []
    for member, required in POLICY_COLUMNS.items():
        missing = required - tables[member][1]
        if missing:
            issues.append({"member": member, "kind": "missing_policy_columns", "fields": sorted(missing)})
    sources = set()
    documents = set()
    entries = set()
    for index, row in enumerate(source_rows, 2):
        key = row.get("UserTransactionSource", "")
        if not key or key in sources:
            issues.append({"member": MEMBERS[0], "row": index, "kind": "duplicate_or_empty_source", "identity": key})
        sources.add(key)
    for index, row in enumerate(document_rows, 2):
        key = (row.get("PJF_TXN_SOURCE.UserTransactionSource", ""), row.get("DocumentName", ""))
        if not all(key) or key in documents:
            issues.append({"member": MEMBERS[1], "row": index, "kind": "duplicate_or_empty_document", "identity": key})
        if key[0] not in sources:
            issues.append({"member": MEMBERS[1], "row": index, "kind": "orphan_document", "identity": key})
        documents.add(key)
        commitment = row.get("CommitmentFlag")
        if commitment not in {"", "Y"}:
            issues.append({"member": MEMBERS[1], "row": index, "kind": "unchecked_flag_must_be_blank",
                           "field": "CommitmentFlag", "identity": key})
        if commitment == "Y" and not (row.get("CommitmentType") or "").strip():
            issues.append({"member": MEMBERS[1], "row": index, "kind": "commitment_type_required", "identity": key})
        if (commitment == "Y" or row.get("AllowBurdenFlag") == "Y") and row.get("CostedFlag") != "Y":
            issues.append({"member": MEMBERS[1], "row": index, "kind": "raw_import_required", "identity": key})
    for index, row in enumerate(entry_rows, 2):
        parent = (row.get("PJF_TXN_SOURCE.UserTransactionSource", ""), row.get("PJF_TXN_DOC.DocumentName", ""))
        key = parent + (row.get("DocEntryName", ""),)
        if not all(key) or key in entries:
            issues.append({"member": MEMBERS[2], "row": index, "kind": "duplicate_or_empty_entry", "identity": key})
        if parent not in documents:
            issues.append({"member": MEMBERS[2], "row": index, "kind": "orphan_entry", "identity": key})
        entries.add(key)
        if row.get("ModifyInterfaceFlag") not in {"", "Y"}:
            issues.append({"member": MEMBERS[2], "row": index, "kind": "unchecked_flag_must_be_blank",
                           "field": "ModifyInterfaceFlag", "identity": key})
    return {"status": "passed" if not issues else "blocked", "issues": issues}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    result = validate(args.package)
    print(json.dumps(result))
    raise SystemExit(0 if result["status"] == "passed" else 1)
