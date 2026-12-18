"""Offline assignment intake; original cells remain evidence, never code.

Native FSM headers and seed attribute labels are source qualified. Other source
headers (including EBS extracts) need an explicit mapping, not guessed aliases.
This module neither resolves references nor prepares an import package.
"""
import csv
from collections.abc import Mapping
from datetime import date
import io

from assignment_semantics import AssignmentError, missing_input_questions, _date
from assignment_routes import family_contract, RouteError


FIELDS = {"BuName", "RuleName", "RuleSetType", "EffectiveStartDate", "EffectiveEndDate", "Operation"}
HEADERS = {field: field for field in FIELDS}
HEADERS.update({"Business Unit Name": "BuName", "Receipt Rule Set": "RuleName",
                "Start Date": "EffectiveStartDate"})
PARENT = "EXM_RCPT_MANAGEMENT_RULE.Name"
SOURCE_ONLY = {"CreatedBy", "CreationDate", "LastUpdateDate", "LastUpdateLogin", "LastUpdatedBy", "MigrationFlag"}
NATIVE_PARENTS = {"EXM_RCPT_MANAGEMENT_RULE.Name": "RECEIPT",
                  "EXM_AUDIT_RULE.Name": "AUDIT_RULE",
                  "EXM_AUDIT_LIST_RULE.Name": "AUDIT_LIST",
                  "ORA_EXM_EXPENSE_TYPE_RULE_SET.Name": "EXPENSE_TYPE"}
PARENT_FIELDS = {*NATIVE_PARENTS, "ORA_EXM_EXPENSE_TYPE_RULE_SET.BuName"}


def _value(field, value):
    if value is None or value == "":
        return ""
    if isinstance(value, date) and not hasattr(value, "hour") and field in {"EffectiveStartDate", "EffectiveEndDate"}:
        return value.isoformat()
    if not isinstance(value, str):
        raise AssignmentError(f"{field} requires text; resolve spreadsheet datatypes explicitly.")
    if ((field != "RuleName" and value != value.strip())
            or (field == "RuleName" and not value.strip())
            or any(ord(char) < 32 for char in value)):
        raise AssignmentError(f"{field} has surrounding whitespace or control characters; confirm the exact value.")
    if field in {"EffectiveStartDate", "EffectiveEndDate"}:
        # Only the two qualified unambiguous date spellings; never locale guessing.
        if len(value) == 10 and value[4] == "/" and value[7] == "/":
            value = value.replace("/", "-")
        _date(value, field)
    return value


def map_table(headers, rows, *, column_mapping=None, operation=None):
    """Map actual table cells for the four declared families and collect gaps.

    ``column_mapping`` maps exact source headers to supported fields or None
    (evidence only). It is a reviewed current-request decision. Unknown source
    columns stay evidence only and are reported, never prompted as requirements.
    Spreadsheet readers must reject formulas/errors before passing cell values.
    """
    headers = list(headers)
    if not headers or any(not isinstance(h, str) or not h for h in headers) or len(set(headers)) != len(headers):
        raise AssignmentError("Source headers must be nonempty and unique.")
    native_parents = set(headers) & set(NATIVE_PARENTS)
    if len(native_parents) > 1:
        raise AssignmentError("Source mixes native parent contracts; separate the assignment tables.")
    native_parent = next(iter(native_parents), None)
    native_family = NATIVE_PARENTS.get(native_parent)
    # Other services also export definition children. Their parent header alone
    # is insufficient to recognize an assignment record.
    if native_family and native_family != "RECEIPT" and not {"RuleSetType", "EffectiveStartDate"} <= set(headers):
        raise AssignmentError("Native assignment table requires its type and start-date headers.")
    mapping = dict(HEADERS)
    if native_family and native_family != "RECEIPT":
        mapping["Name"] = "RuleName"
    if column_mapping is not None:
        if not isinstance(column_mapping, Mapping):
            raise AssignmentError("Column mapping must contain exact source headers and supported fields.")
        for source, target in column_mapping.items():
            if source not in headers or (target is not None and target not in FIELDS):
                raise AssignmentError("Column mapping names an absent source header or unsupported FSM field.")
            if source in mapping and target != mapping[source]:
                raise AssignmentError("A qualified source header cannot be remapped to a different meaning.")
            if source in PARENT_FIELDS or source in SOURCE_ONLY:
                raise AssignmentError("Native parent/audit columns cannot be repurposed as customer inputs.")
            mapping[source] = target
    if operation is not None and operation not in {"Create", "Edit"}:
        raise AssignmentError("Specify Create or Edit for this request.")
    records, evidence, changes = [], [], []
    # A qualified child signature identifies its family without asking EBS/Fusion.
    for number, cells in enumerate(rows, 2):
        if isinstance(cells, (str, bytes, Mapping)):
            raise AssignmentError(f"Source row {number} must contain cells in header order.")
        cells = list(cells)
        if len(cells) != len(headers):
            raise AssignmentError(f"Source row {number} does not match the header count.")
        if all(value is None or value == "" for value in cells):
            continue
        original = dict(zip(headers, cells))
        record = {}
        for header, value in original.items():
            field = mapping.get(header)
            if field is None:
                continue
            value = _value(field, value)
            if value:
                if record.get(field) and record[field] != value:
                    raise AssignmentError(f"Source row {number} has conflicting values for {field}.")
                record[field] = value
        if native_parent:
            if record.get("RuleSetType", native_family) != native_family:
                raise AssignmentError(f"Source row {number} has a conflicting family in its native child record.")
            record["RuleSetType"] = native_family
            parent = _value("RuleName", original[native_parent])
            if record.get("RuleName") and parent and record["RuleName"] != parent:
                raise AssignmentError(f"Source row {number} conflicts with its rule parent.")
            if parent:
                record["RuleName"] = parent
        row_operation = record.pop("Operation", None)
        if row_operation is not None and row_operation not in {"Create", "Edit"}:
            raise AssignmentError(f"Source row {number} requires Create or Edit.")
        if operation and row_operation and operation != row_operation:
            raise AssignmentError(f"Source row {number} conflicts with the requested operation.")
        if record.get("EffectiveStartDate") and record.get("EffectiveEndDate"):
            if record["EffectiveEndDate"] < record["EffectiveStartDate"]:
                raise AssignmentError(f"Source row {number}: End Date must be on or after Start Date.")
        records.append(record)
        evidence.append({"source_row": number, "values": original})
        changes.append({"operation": row_operation or operation, "assignment": record})
    questions = _family_questions(records)
    # Question numbers refer to actual source rows, including skipped empty rows.
    for question in questions:
        index = question["record"] - 1
        question["source_row"] = evidence[index]["source_row"]
    for index, change in enumerate(changes):
        if change["operation"] is None:
            questions.append({"record": index + 1, "source_row": evidence[index]["source_row"],
                              "field": "Operation", "question":
                              f"Assignment {index + 1}: Should this create an assignment or edit an existing one? This determines how the record is matched."})
    return {"changes": changes, "questions": questions, "source_evidence": evidence,
            "source_only_headers": [h for h in headers if mapping.get(h) is None and h not in PARENT_FIELDS],
            "import_ready": False}


def _family_questions(records):
    if not records:
        raise AssignmentError("No assignment records were supplied.")
    # A missing family is a supported input question, not an invented default.
    # Still reject an explicit unsupported type anywhere before returning a
    # partial batch of questions, and do not turn source-only rows into input.
    for row in records:
        if not row:
            raise AssignmentError("Identify assignment fields or a reviewed source mapping before intake.")
        if not row.get("RuleSetType"):
            continue
        try:
            family_contract(row["RuleSetType"])
        except RouteError as exc:
            raise AssignmentError(str(exc)) from exc
    if all(row.get("RuleSetType") == "RECEIPT" for row in records):
        return missing_input_questions(records)
    questions = []
    for number, row in enumerate(records, 1):
        family = row.get("RuleSetType")
        if not family:
            questions.append({"record": number, "field": "RuleSetType", "question":
                f"Assignment {number}: Which assignment family should this rule use? This identifies the receipt/notification, audit-list, audit-selection or expense-template/type assignment to manage."})
        label = family_contract(family)["label"] if family else "expense rule"
        prompts = {"BuName": f"Which Business Unit should this {label} assignment apply to? This identifies the assignment's organization.",
                   "RuleName": f"Which existing {label} should be assigned? This identifies the rule to activate.",
                   "EffectiveStartDate": "On what date should this assignment start? A start date is required to identify the assignment."}
        for field, question in prompts.items():
            if not row.get(field):
                questions.append({"record": number, "field": field,
                                  "question": f"Assignment {number}: {question}"})
    return questions


def read_csv(data, **kwargs):
    """Read UTF-8 CSV bytes/text without formula evaluation or file writes."""
    try:
        if isinstance(data, bytes):
            data = data.decode("utf-8-sig")
        if not isinstance(data, str):
            raise AssignmentError("CSV input must be UTF-8 bytes or text.")
        if len(data) > 20_000_000:
            raise AssignmentError("CSV exceeds the 20 MB intake limit.")
        reader = csv.reader(io.StringIO(data, newline=""), strict=True)
        headers = next(reader, None)
        if headers is None:
            raise AssignmentError("No assignment records were supplied.")
        return map_table(headers, reader, **kwargs)
    except (UnicodeError, csv.Error) as exc:
        raise AssignmentError("CSV encoding or structure is invalid.") from exc
