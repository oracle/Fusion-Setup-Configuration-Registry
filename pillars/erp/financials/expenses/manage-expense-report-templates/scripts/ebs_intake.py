#!/usr/bin/env python3
"""Offline EBS Expenses export -> task workbook model, provenance and issues.

Never connects to a database or Fusion and never executes SQL. The generated
model is consumed by intake_workbook.mjs, not by an FSM import endpoint.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = Path(__file__).resolve().parents[1]
ROOT = TASK.parents[4]
ENTITIES = {
    "templates": {"apexpensereportsall", "apexpreportsall", "expensereportsvo"},
    "types": {"apexpensereportparamsall", "apexpreportsparams", "expensereportparamsvo"},
    "itemizations": {"appolitem", "appolitemizations", "apexpensereportparamsitem", "itemizationsvo"},
}
SOURCE_KINDS = set(ENTITIES) | {'joined'}
COMPARISON = 'references/ebs-migration-intake.md#mapping-evidence-and-remaining-dependencies'
ALIASES = {
    "flexconcatenatedcanonical": "flex_concactenated",
    "fromreporttype": "from_report_type", "fromprompt": "from_prompt",
    "toreporttype": "to_report_type", "toprompt": "to_prompt",
}
FIELDS = """expense_report_id report_type description org_id org_name business_group_name
parameter_id itemization_parameter_id prompt category_code inactive_date end_date
company_policy_id company_policy_name receipt_required_flag require_receipt_amount
justification_required_flag itemization_required_flag itemization_all_flag
web_enabled_flag mobile_enabled_flag web_friendly_prompt line_type_lookup_code
flex_ccid flex_description flex_concactenated vat_code amount_includes_tax_flag
pa_expenditure_type card_exp_type_lookup_code card_require_receipt_amount
neg_receipt_required_flag calculate_amount_flag summary_flag web_sequence
expense_type_code data_capture_rule_id duplicates_allowed web_image_filename
default_parameter_id creation_date created_by last_update_date last_updated_by
last_update_login zd_edition_name zd_sync""".split()
ALIASES.update({re.sub(r"[^a-z0-9]", "", x): x for x in FIELDS})
AUDIT = {"creation_date", "created_by", "last_update_date", "last_updated_by",
         "last_update_login", "zd_edition_name", "zd_sync"}
IDENTITY = {"expense_report_id", "parameter_id", "itemization_parameter_id",
            "org_id", "org_name", "business_group_name", "report_type", "prompt"}
CHANNEL_AVAILABILITY = {"web_enabled_flag", "mobile_enabled_flag"}
UNSUPPORTED = CHANNEL_AVAILABILITY | {"company_policy_id", "company_policy_name", "vat_code",
               "amount_includes_tax_flag", "pa_expenditure_type",
               "card_exp_type_lookup_code", "card_require_receipt_amount", "data_capture_rule_id"}
DEPENDENCY_ACTIONS = {
    'company_policy_id': 'Resolve the target policy family and identity, policy definition/rates and dated EXM_POL_EXP_TYPE_MAP relationship through a separately supported workflow.',
    'company_policy_name': 'Resolve the target policy family and identity, policy definition/rates and dated EXM_POL_EXP_TYPE_MAP relationship through a separately supported workflow.',
    'pa_expenditure_type': 'Resolve the source expenditure name to target EXPENDITURE_TYPE_ID and PROJECT_UNIT_ID for EXM_PROJECT_EXP_TYPE_MAPS; this cash-only workbook does not support Projects mappings.',
    'card_exp_type_lookup_code': 'Resolve EXM_CARD_EXP_TYPE_MAPS and its automatic-itemization settings through a separately supported corporate-card workflow.',
    'card_require_receipt_amount': 'CC_RECEIPT_THRESHOLD is a semantic candidate, outside this cash-only workbook; resolve its value domain and corporate-card workflow.',
    'data_capture_rule_id': 'Entertainment/data-capture relationships are redesigned and not a verified direct mapping; retain this dependency for source and target review.',
    'web_enabled_flag': 'No verified per-template Fusion web switch exists in the inspected setup/import contract. See references/ebs-template-availability.md. StartDate/InactiveDate govern lifecycle, not an independent channel restriction; preserve this requirement until a supported route or explicit requirement change is established.',
    'mobile_enabled_flag': 'No verified per-template Fusion mobile switch exists in the inspected setup/import contract. See references/ebs-template-availability.md. EXM_MOBILE_DISABLE_SCAN only controls scanning; neither that profile nor lifecycle dates are a verified equivalent. Preserve the required restriction.',
    'default_parameter_id': 'Resolve the EBS default-type intent separately; do not map this source ID to a Fusion default corporate-card type ID.',
    'flex_ccid': 'Resolve the source account and target ledger/account crosswalk; do not copy a source code-combination ID.',
}


class IntakeError(ValueError):
    pass


def present(value):
    return value is not None and value != ""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise IntakeError("Duplicate JSON key")
        result[key] = value
    return result


def read_json(text):
    def bad_constant(_):
        raise IntakeError("Nonfinite JSON number")
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=bad_constant)


def normalize(row):
    result = {}
    for key, value in row.items():
        if not isinstance(key, str) or isinstance(value, (dict, list)):
            raise IntakeError("Rows require scalar named fields")
        if isinstance(value, float) and not math.isfinite(value):
            raise IntakeError("Nonfinite source number")
        canonical = ALIASES.get(re.sub(r"[^a-z0-9]", "", key.lower()), key.lower())
        if canonical in result:
            raise IntakeError("Ambiguous source field aliases")
        result[canonical] = value
    return result


def infer_entity(name):
    key = re.sub(r"[^a-z0-9]", "", name.lower())
    key = re.sub(r"\d+$", "", key)
    return next((e for e, aliases in ENTITIES.items() if key in aliases), None)


def sql_rows(text):
    # Consume the entire document. Comments are tokens, not stripped inside strings.
    token = re.compile(r"\s+|--[^\n]*(?:\n|$)|/\*.*?\*/|'(?:''|[^'])*'|"
                       r'"(?:""|[^"])*"|[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|'
                       r"[A-Za-z_][A-Za-z0-9_$#]*|[(),.;]", re.S)
    tokens, end = [], 0
    for match in token.finditer(text):
        if match.start() != end:
            raise IntakeError("Unsupported SQL syntax; supply literal INSERT data or query-result JSON")
        end = match.end()
        t = match.group()
        if not t.isspace() and not t.startswith(("--", "/*")):
            tokens.append(t)
    if end != len(text):
        raise IntakeError("Unsupported SQL syntax")
    index = 0

    def pop(expected=None):
        nonlocal index
        if index >= len(tokens):
            raise IntakeError("Incomplete SQL INSERT")
        value = tokens[index]
        index += 1
        if expected and value.upper() != expected:
            raise IntakeError("Only INSERT INTO with explicit columns and literal VALUES is accepted")
        return value

    def identifier():
        value = pop()
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_$#]*|"[A-Za-z_][A-Za-z0-9_$#]*"', value):
            raise IntakeError("Invalid SQL identifier")
        return value.strip('"')

    while index < len(tokens):
        pop("INSERT"); pop("INTO")
        table = identifier()
        if index < len(tokens) and tokens[index] == ".":
            pop("."); table = identifier()
        pop("(")
        columns = [identifier()]
        while tokens[index:index + 1] == [","]:
            pop(","); columns.append(identifier())
        pop(")"); pop("VALUES"); pop("(")
        values = []
        while True:
            t = pop()
            if t.upper() == "NULL":
                value = None
            elif t.upper() == "DATE":
                literal = pop()
                if not re.fullmatch(r"'\d{4}-\d{2}-\d{2}'", literal):
                    raise IntakeError("SQL DATE must be an ISO date literal")
                value = literal[1:-1]
                dt.date.fromisoformat(value)
            elif t.startswith("'"):
                value = t[1:-1].replace("''", "'")
            elif re.fullmatch(r"[+-]?\d+", t):
                value = int(t)
            elif re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", t):
                value = float(t)
                if not math.isfinite(value):
                    raise IntakeError("Nonfinite SQL number")
            else:
                raise IntakeError("SQL expressions, queries and executable blocks are not input data")
            values.append(value)
            separator = pop()
            if separator == ")":
                break
            if separator != ",":
                raise IntakeError("Unsupported SQL value expression")
        pop(";")
        if len(columns) != len(values) or len(set(c.lower() for c in columns)) != len(columns):
            raise IntakeError("SQL columns/values disagree or repeat")
        yield table, dict(zip(columns, values))


def csv_rows(text):
    """Read one comma-delimited entity, preserving text and physical line spans."""
    reader = csv.reader(io.StringIO(text, newline=''), strict=True)
    try:
        headers = next(reader, None)
        if not headers:
            raise IntakeError("CSV requires a named header row")
        headers = [h.strip() for h in headers]
        if any(not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', h) for h in headers):
            raise IntakeError("CSV headers must be nonempty EBS column names; use comma delimiters")
        if len(set(headers)) != len(headers):
            raise IntakeError("Duplicate CSV header")
        # Check aliases before constructing row dictionaries to avoid data loss.
        normalize(dict.fromkeys(headers))
        while True:
            start_line = reader.line_num + 1
            values = next(reader, None)
            if values is None:
                break
            if not values:  # Ignore empty physical lines, not empty fields.
                continue
            if len(values) != len(headers):
                raise IntakeError(f"CSV column count mismatch at line {start_line}")
            yield dict(zip(headers, (None if v == '' else v for v in values))), {
                'line_start': start_line, 'line_end': reader.line_num}
    except csv.Error as exc:
        raise IntakeError(f"Malformed CSV or oversized field near line {reader.line_num}") from exc


def load_source(path, entity=None):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 20_000_000:
        raise IntakeError("Source must be a regular nonsymlink file under 20 MB")
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    records = []
    csv_locations = []
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = read_json(text)
        groups = data.get("results", [data]) if isinstance(data, dict) else [data]
        for group in groups:
            rows = group.get("items", group.get("rows")) if isinstance(group, dict) else group
            if not isinstance(rows, list):
                raise IntakeError("JSON requires row array or results[].items")
            for row in rows:
                if not isinstance(row, dict):
                    raise IntakeError("JSON rows must be objects; export with column names")
                records.append((entity or infer_entity(path.stem), row))
    elif suffix == ".xml":
        if re.search(r"<!\s*(DOCTYPE|ENTITY)", text, re.I):
            raise IntakeError("XML DTDs and entities are not accepted")
        root = ET.fromstring(text)
        for node in root.iter():
            # EBS extracts repeat a VO name for its collection and each scalar row.
            if len(node) and all(len(child) == 0 for child in node):
                pairs = [(child.tag.rsplit("}", 1)[-1], child.text or None) for child in node]
                records.append((entity or infer_entity(node.tag.rsplit("}", 1)[-1]), unique_object(pairs)))
    elif suffix == ".sql":
        records = [(entity or infer_entity(table), row) for table, row in sql_rows(text)]
    elif suffix == ".csv":
        for row, location in csv_rows(text):
            records.append((entity or infer_entity(path.stem), row))
            csv_locations.append(location)
    else:
        raise IntakeError("Supported sources: JSON, XML, CSV, SQL literal INSERT exports")
    if not records or any(kind not in SOURCE_KINDS for kind, _ in records):
        raise IntakeError("Empty or unrecognized entity; supply ENTITY=PATH for a single-entity export")
    digest = hashlib.sha256(raw).hexdigest()
    normalized = [{"entity": kind, "values": normalize(row), "source": {
        "path": str(path.resolve()), "sha256": digest, "record": i + 1,
        **(csv_locations[i] if csv_locations else {})}}
        for i, (kind, row) in enumerate(records)]
    return split_joined(normalized)


def split_joined(records):
    """Split the comparison's header/type projection without losing row provenance.

    A dedicated mode avoids guessing ownership of fields shared by both tables.
    Repeated parents must agree, and child identities are still checked by convert.
    """
    result, parents = [], {}
    shared = {'expense_report_id', 'report_type', 'org_id'}
    header_fields = shared | {'description', 'inactive_date', 'web_enabled_flag',
                              'mobile_enabled_flag', 'default_parameter_id'} | AUDIT
    ambiguous = (header_fields - shared) & set(FIELDS)
    for row in records:
        if row['entity'] != 'joined':
            result.append(row)
            continue
        v = row['values']
        if not shared <= v.keys() or not all(present(v[k]) for k in shared) or 'parameter_id' not in v:
            raise IntakeError('Joined input requires expense_report_id, report_type, org_id and parameter_id columns')
        header, child = {k: v[k] for k in shared}, {k: v[k] for k in shared}
        for field, value in v.items():
            if field in shared:
                continue
            if field in ambiguous:
                raise IntakeError('Joined input requires template_ or type_ prefixes for ambiguous settings and audit columns')
            if field.startswith('template_'):
                target = field[len('template_'):]
                if target not in header_fields or target in shared:
                    raise IntakeError('Unsupported joined template column; use a separate templates export')
                header[target] = value
            else:
                target = field[len('type_'):] if field.startswith('type_') else field
                if target in child:
                    raise IntakeError('Conflicting joined child column aliases')
                child[target] = value
        key = str(v['expense_report_id'])
        if key in parents:
            if parents[key]['values'] != header:
                raise IntakeError('Conflicting repeated joined template fields or source organization')
            parents[key]['source']['contributing_records'].append(row['source'])
        else:
            parent = {'entity': 'templates', 'values': header, 'source': {
                **row['source'], 'derived_joined_header': True, 'contributing_records': [row['source']]}}
            parents[key] = parent
            result.append(parent)
        if present(child.get('parameter_id')):
            result.append({'entity': 'types', 'values': child, 'source': row['source']})
        elif any(present(value) for field, value in child.items() if field not in shared):
            raise IntakeError('Joined row has child data without parameter_id')
    return result


def identity(row, kind):
    v = row["values"]
    key = v.get("expense_report_id" if kind == "templates" else "parameter_id")
    if present(key):
        return str(key)
    parts = [v.get("org_name"), v.get("report_type")]
    if kind == "types":
        parts.append(v.get("prompt"))
    if not all(present(x) for x in parts):
        raise IntakeError("Source identity requires ID or organization/template/type names")
    return json.dumps(parts, ensure_ascii=False, separators=(",", ":"))


def convert(records, mapping, template, type_keys, catalog):
    allowed_map = {"business_units", "categories", "value_maps", "account_numbers",
                   "overrides", "exclusions", "date_formats", "type_names"}
    if set(mapping) - allowed_map:
        raise IntakeError("Unknown mapping section")
    if any(not isinstance(value, dict) for value in mapping.values()):
        raise IntakeError("Mapping sections must be objects")
    naming = mapping.get('type_names', {})
    if naming and (set(naming) != {'source_field', 'decision_ref'} or
                   naming.get('source_field') not in ('prompt', 'web_friendly_prompt') or
                   not isinstance(naming.get('decision_ref'), str) or not naming['decision_ref'].strip()):
        raise IntakeError('type_names requires source_field prompt or web_friendly_prompt and a decision_ref')
    # Some R12 XML extracts contain only type rows with named parent references.
    # Recover only that parent identity, never template defaults or audit dates.
    records = list(records)
    known_parents = {(r['values'].get('org_name'), r['values'].get('report_type'))
                     for r in records if r['entity'] == 'templates'}
    for row in list(records):
        v = row['values']
        names = (v.get('org_name'), v.get('report_type'))
        if row['entity'] == 'types' and not present(v.get('expense_report_id')) and all(present(x) for x in names) and names not in known_parents:
            known_parents.add(names)
            records.append({'entity': 'templates', 'values': dict(zip(('org_name', 'report_type'), names)),
                            'source': {**row['source'], 'derived_parent_identity': True}})
    by_kind = {k: {} for k in ENTITIES}
    for row in records:
        kind = row["entity"]
        if kind == "itemizations":
            continue
        key = identity(row, kind)
        if key in by_kind[kind]:
            raise IntakeError("Duplicate source identity; select one authoritative extract")
        by_kind[kind][key] = row
    if template not in by_kind["templates"]:
        raise IntakeError("Selected source template identity not found")
    parent = by_kind["templates"][template]
    pv = parent["values"]
    children = {}
    for key, row in by_kind["types"].items():
        v = row["values"]
        linked = (present(pv.get("expense_report_id")) and
                  str(v.get("expense_report_id")) == str(pv["expense_report_id"])) or (
                  not present(v.get("expense_report_id")) and
                  v.get("report_type") == pv.get("report_type") and v.get("org_name") == pv.get("org_name"))
        if linked:
            if present(pv.get("org_id")) and present(v.get("org_id")) and str(pv['org_id']) != str(v['org_id']):
                raise IntakeError("Parent/type organization mismatch")
            children[key] = row
    selected = set(type_keys) if type_keys else set(children)
    if not selected or selected - children.keys():
        raise IntakeError("Selected types are missing or belong to another template")
    fields = {s["key"]: {f["key"]: f for f in s["fields"]} for s in catalog["sections"]}
    blocks = {k: [] for k in fields}
    issues, provenance, pending_create_fields, lifecycle_reviews = [], [], [], []

    def issue(row, field, code, action):
        issues.append({"source": row["source"], "field": field, "code": code,
                       "failure_class": "input_validation", "recommended_action": action})

    def assign(out, key, value):
        if key in out and out[key] != value:
            raise IntakeError("Conflicting assignments to a workbook field")
        out[key] = value

    org = str(pv.get("org_id") if present(pv.get("org_id")) else pv.get("org_name", ""))
    bu = mapping.get("business_units", {}).get(org)
    if not isinstance(bu, str) or not bu.strip():
        bu = None
        issue(parent, "org_id/org_name", "missing_business_unit_mapping", "Provide an explicit source organization to target BU name mapping; verify the target via the declared reference route.")

    for kind, key, row in [("templates", template, parent)] + [("types", k, children[k]) for k in sorted(selected)]:
        v, out = row["values"], {}
        direct = {"report_type": "name", "description": "description", "inactive_date": "inactive_date"} if kind == "templates" else {
            "prompt": "name", "end_date": "end_date", "require_receipt_amount": "receipt_rules.cash_receipt_threshold"}
        if kind == "templates":
            out["business_unit"] = bu
        else:
            out["template_name"] = pv.get("report_type")
        overrides = mapping.get("overrides", {}).get(kind, {}).get(key, {})
        if not isinstance(overrides, dict) or set(overrides) - fields[kind].keys():
            raise IntakeError("Override contains unsupported workbook fields")
        name_field = None
        if kind == 'types':
            direct.pop('prompt')
            if present(overrides.get('name')):
                name_field = 'override'
            elif naming:
                name_field = naming['source_field']
                if not present(v.get(name_field)):
                    issue(row, name_field, 'missing_selected_name', 'Supply the chosen source name or an explicit per-type name override; no fallback is assumed.')
            elif present(v.get('web_friendly_prompt')):
                issue(row, 'prompt/web_friendly_prompt', 'missing_type_name_rule', 'Choose type_names.source_field with decision_ref, or supply an explicit per-type name override.')
            else:
                name_field = 'prompt'
            if name_field in ('prompt', 'web_friendly_prompt'):
                direct[name_field] = 'name'
        for source_field, value in v.items():
            disposition, targets = "empty", {}
            if not present(value):
                pass
            elif source_field in AUDIT or re.sub(r"_1$", "", source_field) in AUDIT:
                disposition = "source_audit_only"
            elif source_field in direct:
                target = direct[source_field]
                if fields[kind][target]["kind"] == "date":
                    fmt = mapping.get("date_formats", {}).get(source_field, "%Y-%m-%d")
                    try:
                        value = dt.datetime.strptime(str(value), fmt).date().isoformat()
                    except ValueError:
                        issue(row, source_field, "ambiguous_date", "Provide the explicit source date format or correct the export.")
                        provenance.append({"source": row["source"], "field": source_field,
                                           "disposition": "unresolved", "target_fields": [target]})
                        continue
                targets = {target: value}; disposition = "mapped"
            elif kind == 'types' and source_field in ('prompt', 'web_friendly_prompt'):
                disposition = 'alternate_name_preserved' if name_field else 'unresolved'
            elif source_field in IDENTITY or source_field == "parameter_id_1":
                disposition = "source_join_only"
            elif source_field == "category_code" and kind == "types" and str(value) in mapping.get("categories", {}):
                targets = {"category_value": mapping["categories"][str(value)]}; disposition = "mapped_pending_target_lookup"
            elif source_field == "flex_concactenated" and kind == "types" and str(value) in mapping.get("account_numbers", {}):
                targets = {"account_number": mapping["account_numbers"][str(value)]}; disposition = "mapped_pending_ledger_lookup"
            elif source_field not in UNSUPPORTED and str(value) in mapping.get("value_maps", {}).get(source_field, {}):
                targets = mapping["value_maps"][source_field][str(value)]; disposition = "explicit_code_mapping"
            else:
                decision = mapping.get("exclusions", {}).get(kind, {}).get(key, {}).get(source_field)
                if isinstance(decision, dict) and all(isinstance(decision.get(x), str) and decision[x].strip() for x in ("reason", "decision_ref")):
                    disposition = "explicit_scope_exclusion"
                else:
                    disposition = "unresolved"
                    issue(row, source_field, "unsupported_channel_availability" if source_field in CHANNEL_AVAILABILITY else
                          "unsupported_setting" if source_field in UNSUPPORTED else "unmapped_field",
                          DEPENDENCY_ACTIONS.get(source_field, "Resolve source meaning and supported mapping, or record an explicit user scope decision; never silently drop the value."))
            if not isinstance(targets, dict) or set(targets) - fields[kind].keys():
                raise IntakeError("Code mapping contains unsupported workbook fields")
            for target, target_value in targets.items():
                if isinstance(target_value, (dict, list, bool)):
                    raise IntakeError("Workbook mappings require scalar text or numeric values")
                assign(out, target, target_value)
            provenance.append({"source": row["source"], "field": source_field,
                               "disposition": disposition, "target_fields": list(targets),
                               **({'decision_ref': naming['decision_ref']} if kind == 'types' and naming and source_field in ('prompt', 'web_friendly_prompt') else {})})
        for field, value in overrides.items():
            # Explicit target decisions may replace a proposed source mapping.
            out[field] = value
            provenance.append({"source": row["source"], "field": field,
                               "disposition": "explicit_target_override", "target_fields": [field]})
        for field, value in out.items():
            spec = fields[kind][field]
            if isinstance(value, (dict, list, bool)):
                raise IntakeError("Workbook values require scalar text or numeric values")
            if not present(value):
                continue
            if spec.get("options") and value not in spec["options"]:
                issue(row, field, "invalid_target_value", "Choose a value in the current workbook contract.")
            if value in spec.get("unsupportedValues", []):
                issue(row, field, "unsupported_target_value", "Task import does not support this operation.")
            if spec["kind"] == "number":
                try:
                    number = float(value)
                    if isinstance(value, bool) or not math.isfinite(number):
                        raise ValueError()
                    out[field] = number
                except (ValueError, TypeError):
                    issue(row, field, "invalid_number", "Provide a finite number; zero is not blank.")
            if spec["kind"] == "date":
                try:
                    dt.date.fromisoformat(str(value))
                except ValueError:
                    issue(row, field, "invalid_date", "Provide an explicit YYYY-MM-DD effective date; audit dates are not effective dates.")
        for field, spec in fields[kind].items():
            if spec.get('requiredFor') == 'create' and not present(out.get(field)):
                pending_create_fields.append({'entity': kind, 'source_identity': key, 'field': field,
                    'recommended_action': 'Resolve create/update against the fresh target export; if creating, supply an explicit value. WHO timestamps are not effective dates.'})
        end_field = 'inactive_date' if kind == 'templates' else 'end_date'
        if present(out.get(end_field)):
            lifecycle_reviews.append({'entity': kind, 'source_identity': key, 'field': end_field,
                'recommended_action': 'Review preserved end-date intent with the chosen start date; do not silently reactivate or replace source dates.'})
            if present(out.get('start_date')):
                try:
                    if dt.date.fromisoformat(str(out[end_field])) < dt.date.fromisoformat(str(out['start_date'])):
                        issue(row, end_field, 'invalid_effective_period', 'End date precedes start date. Resolve the intended lifecycle explicitly; do not substitute an audit date or silently reactivate.')
                except ValueError:
                    pass  # The individual date validation above already reports this.
        blocks[kind].append(out)

    # The selected parent is canonical even when its target name was explicitly changed.
    for row in blocks["types"]:
        row["template_name"] = blocks["templates"][0].get("name")
    target_types = dict(zip(sorted(selected), blocks['types']))
    names = [str(r['name']).strip().casefold() for r in blocks['types'] if present(r.get('name'))]
    if len(names) != len(set(names)):
        issue(parent, 'name', 'duplicate_target_identity', 'Resolve duplicate target type names.')
    # Resolve relationships by source identity, applying explicit target renames.
    # Never infer self-link semantics or pull types into the requested subset.
    seen_relations = set()
    for row in records:
        if row['entity'] != 'itemizations':
            continue
        v = row['values']
        def endpoint(id_field, template_field, type_field):
            if present(v.get(id_field)):
                return str(v[id_field])
            matches = [k for k, child in by_kind['types'].items()
                       if child['values'].get('report_type') == v.get(template_field)
                       and child['values'].get('prompt') == v.get(type_field)
                       and child['values'].get('org_name') == v.get('org_name')]
            return matches[0] if len(matches) == 1 else None
        owner = endpoint('parameter_id', 'from_report_type', 'from_prompt')
        child = endpoint('itemization_parameter_id', 'to_report_type', 'to_prompt')
        if owner is None:
            issue(row, 'parent', 'unresolved_relationship_owner', 'Supply an unambiguous source parent identity.')
            continue
        if owner not in selected:
            continue
        relation_key = json.dumps([owner, child], separators=(',', ':'))
        decision = mapping.get('exclusions', {}).get('itemizations', {}).get(relation_key)
        if isinstance(decision, dict) and all(isinstance(decision.get(x), str) and decision[x].strip() for x in ('reason', 'decision_ref')):
            provenance.append({'source': row['source'], 'field': 'relationship',
                               'disposition': 'explicit_scope_exclusion', 'decision_ref': decision['decision_ref']})
            continue
        if owner == child or child not in selected:
            issue(row, 'child', 'relationship_scope_gap', 'Resolve self-links or the child outside the selected subset; expand scope only with user authorization, or record the explicit scope decision.')
            continue
        if relation_key in seen_relations:
            issue(row, 'child', 'duplicate_relationship', 'Select one authoritative source relationship.')
            continue
        seen_relations.add(relation_key)
        recognized = AUDIT | IDENTITY | {'from_report_type', 'to_report_type', 'from_prompt', 'to_prompt', 'parameter_id_1'}
        for field, value in v.items():
            if present(value) and field not in recognized:
                issue(row, field, 'unmapped_relationship_field', 'Reconcile the relationship setting before packaging.')
        if target_types[owner].get('itemization') not in ('Enabled', 'Required'):
            issue(row, 'itemization', 'relationship_control_gap', 'Resolve the parent itemization control explicitly.')
        blocks['itemizations'].append({'business_unit': bu, 'template_name': blocks['templates'][0].get('name'),
            'parent_type_name': target_types[owner].get('name'), 'child_type_name': target_types[child].get('name'), 'include': 'Yes'})
        provenance.append({'source': row['source'], 'field': 'relationship', 'disposition': 'mapped',
                           'target_fields': ['itemizations']})
    for kind, rows in blocks.items():
        for row in rows:
            for field, spec in fields[kind].items():
                if spec.get('requiredFor') == 'always' and not present(row.get(field)):
                    issue(parent, field, 'required_identity', 'Supply the missing workbook identity.')
    model = {"schema_version": catalog["schema_version"], "blocks": [
        {"section": kind, "operation": "target-resolved", "rows": rows} for kind, rows in blocks.items()]}
    return {"status": "needs_mapping" if issues else "mapped_for_workbook_validation",
            "review_version": "1.1", "mapping_reference": COMPARISON,
            "import_ready": False, "model": model, "issues": issues, "provenance": provenance,
            "pending_create_fields": pending_create_fields, "lifecycle_reviews": lifecycle_reviews,
            "selected_template": template, "selected_type_count": len(selected),
            "excluded_type_count": len(children) - len(selected),
            "pending_checks": ["workbook_reparse", "source_issue_reconciliation", "target_business_unit",
                               "target_category_and_ledger", "fresh_target_export", "create_required_fields",
                               "task_schema_and_preservation", "runbook_and_prevalidation", "native_data_loader_approval"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', action='append', required=True, help='JSON/XML/CSV/SQL PATH or templates|types|itemizations|joined=PATH; repeat for related files')
    ap.add_argument('--mapping', type=Path, required=True, help='Explicit source-to-target decisions JSON')
    ap.add_argument('--template', required=True, help='Exact source ID, or compact JSON [org_name, report_type] for XML')
    ap.add_argument('--type', action='append', default=[], dest='types', help='Exact source type ID, or compact JSON [org_name, report_type, prompt]; defaults to all children')
    ap.add_argument('--project-root', type=Path, required=True)
    ap.add_argument('--output-dir', type=Path, required=True, help='New directory under the initialized project artifacts/')
    ap.add_argument('--dry-run', action='store_true', help='Parse and validate without writing; prints counts only')
    args = ap.parse_args(argv)
    stage = 'input_validation'
    try:
        sys.path.insert(0, str(TASK.parent / 'scripts'))
        from ebs_artifacts import validate_artifact_path, artifact_directory, publish_json
        validate_artifact_path(args.output_dir, args.project_root, repository_root=ROOT)
        records = []
        for source in args.source:
            entity, sep, filename = source.partition('=')
            if sep and entity in SOURCE_KINDS:
                records.extend(load_source(Path(filename), entity))
            else:
                records.extend(load_source(Path(source)))
        mapping = read_json(args.mapping.read_text())
        if not isinstance(mapping, dict):
            raise IntakeError('Mapping must be an object')
        catalog = read_json((TASK / 'references/intake-fields.json').read_text())
        result = convert(records, mapping, args.template, args.types, catalog)
        if not args.dry_run:
            validate_artifact_path(args.output_dir, args.project_root, repository_root=ROOT)
            stage = 'artifact_persistence'
            model_text = json.dumps(result.pop('model'), indent=2, ensure_ascii=False) + '\n'
            result['model_sha256'] = hashlib.sha256(model_text.encode()).hexdigest()
            result['mapping_sha256'] = hashlib.sha256(args.mapping.read_bytes()).hexdigest()
            with artifact_directory(args.output_dir, args.project_root, repository_root=ROOT, exclusive=True) as directory:
                publish_json(directory, 'workbook-model.json', json.loads(model_text))
                publish_json(directory, 'migration-review.json', result)
        print(json.dumps({'status': result['status'], 'issues': len(result['issues']),
                          'selected_types': result['selected_type_count'], 'import_ready': False,
                          'dry_run': args.dry_run}))
        return 2 if result['issues'] else 0
    except (ValueError, OSError, ET.ParseError, KeyError, TypeError, IndexError, AttributeError) as exc:
        # Do not echo source literals, paths, SQL or exception payloads.
        print(json.dumps({'status': 'blocked', 'stage': stage, 'failure_class': stage,
                          'message': str(exc) if isinstance(exc, IntakeError) else 'Input structure, path or mapping validation failed.',
                          'recommended_action': 'Check documented source grammar, explicit identities and project destination.'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
