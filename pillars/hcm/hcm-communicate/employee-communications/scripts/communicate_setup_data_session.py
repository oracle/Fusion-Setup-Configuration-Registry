#!/usr/bin/env python3
"""Prepare Employee Communications FSM CSV changes in one retained session.

Task transformations and reusable candidate validation share this module.
Unchanged Core owns capture, approval, serialization and writes. No candidate
ZIP or approval state is saved to disk; ZIP generation follows approval.
"""
from __future__ import annotations

import argparse
import base64
from collections.abc import Mapping
import csv
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
from types import MappingProxyType
import xml.etree.ElementTree as ET
import zipfile


AREA = Path(__file__).resolve().parents[1]
REPOSITORY = Path(__file__).resolve().parents[5]
CORE_SCRIPTS = REPOSITORY / "core/data-loader/scripts"
if str(CORE_SCRIPTS) in sys.path:
    sys.path.remove(str(CORE_SCRIPTS))
sys.path.insert(0, str(CORE_SCRIPTS))
try:
    _CORE_SPEC = importlib.util.find_spec("load_session")
    _CORE_PATH = CORE_SCRIPTS / "load_session.py"
    if (_CORE_SPEC is None or _CORE_SPEC.origin is None
            or Path(_CORE_SPEC.origin).resolve() != _CORE_PATH
            or ("load_session" in sys.modules
                and Path(getattr(sys.modules["load_session"], "__file__", "")).resolve() != _CORE_PATH)):
        raise ImportError("Core helper must originate from the repository Data Loader scripts.")
except (ValueError, TypeError, OSError, RuntimeError):
    raise ImportError("Core helper must originate from the repository Data Loader scripts.") from None

import load_session as core  # noqa: E402

loader = core.loader
Error = core.Error
Member = core.Member


def _rule_members(content, source, replacements=None):
    result = []
    replacements = replacements or {}
    load = core.Load(source, (source,), native=content, source_type=loader.FSM_SOURCE_TYPE)
    _, captured = core.captured_sources((load,))
    for row in captured:
        if row['member'] not in replacements:
            result.append(row)
            continue
        value = replacements[row['member']]
        identity = {"source": source, "member": row['member']}
        try:
            result.append({**identity, "text": value.decode("utf-8-sig")})
        except UnicodeDecodeError:
            result.append({**identity, "encoding": "base64",
                           "content": base64.b64encode(value).decode("ascii")})
    return result


class FsmCandidateSession(core.LoadSession):
    """Expose derived CSVs and approval-bound baseline evidence to Task Hook."""

    def __init__(self, *args, comparison_sources=(), **kwargs):
        self._comparison_sources = tuple(comparison_sources)
        super().__init__(*args, **kwargs)

    def execution_record(self):
        record = super().execution_record()
        record['fsmComparisonSources'] = [
            {'name': source.name, 'sha256': hashlib.sha256(source.content).hexdigest()}
            for source in self._comparison_sources]
        return record

    def event(self):
        event = super().event()
        native, baseline = [], []
        for load in self.loads:
            replacements = {member.name: member.content for member in load.members}
            native.extend(_rule_members(load.native, load.sources[0], replacements))
            baseline.extend(_rule_members(load.native, load.sources[0]))
        event['nativeSources'] = native
        event['fsmBaselineSources'] = baseline
        event['fsmTargetSources'] = [
            member for source in self._comparison_sources
            for member in _rule_members(source.content, source.name)]
        return event

    def release(self):
        super().release()
        self._comparison_sources = ()


def _validate_fsm_csv(content, attributes):
    try:
        parsed = list(csv.reader(io.StringIO(content.decode('utf-8-sig'), newline=''), strict=True))
    except (UnicodeDecodeError, csv.Error) as exc:
        raise Error('file-validation', 'FSM CSV members must contain valid UTF-8 CSV data.') from exc
    if (not parsed or not parsed[0] or any(not header or header != header.strip() for header in parsed[0])
            or len(parsed[0]) != len(set(parsed[0]))
            or not set(parsed[0]).issubset(attributes)
            or any(row and len(row) != len(parsed[0]) for row in parsed[1:])):
        raise Error('file-validation', 'FSM CSV headers or row shape do not match its metadata.')


def _csv_rows(content):
    return list(csv.reader(io.StringIO(content.decode('utf-8-sig'), newline=''), strict=True))


def _validate_fsm_relationships(members, relationships):
    """Resolve captured ancestor references against the effective CSV members."""
    for child, header, parent, attribute in relationships:
        child_rows, parent_rows = _csv_rows(members[child]), _csv_rows(members[parent])
        if header not in child_rows[0] or attribute not in parent_rows[0]:
            raise Error('file-validation', 'FSM candidate must retain its exported relationship columns.')
        child_column, parent_column = child_rows[0].index(header), parent_rows[0].index(attribute)
        values = [row[parent_column] for row in parent_rows[1:] if row]
        if any(row and row[child_column] and values.count(row[child_column]) != 1 for row in child_rows[1:]):
            raise Error('file-validation', 'FSM relationship must resolve exactly one included ancestor row.')


def _read_fsm_export(content, task_code):
    try:
        with core.processing.GuardedZip(content, 'FSM export') as archive:
            members = {entry.filename: archive.read(entry) for entry in archive.infolist() if not entry.is_dir()}
    except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError) as exc:
        raise Error('file-validation', 'Cannot capture FSM export members.') from exc
    metadata_names = [name for name in members if name.rsplit('/', 1)[-1] == loader.FSM_METADATA_MEMBER_NAME]
    if len(metadata_names) != 1:
        raise Error('file-validation', 'FSM candidate requires exactly one ASM metadata member.')
    metadata_content = members[metadata_names[0]]
    if b'<!DOCTYPE' in metadata_content.upper() or b'<!ENTITY' in metadata_content.upper():
        raise Error('file-validation', 'FSM metadata declarations and entities are unsupported.')
    try:
        root = ET.fromstring(metadata_content)
    except ET.ParseError as exc:
        raise Error('file-validation', 'FSM export metadata must be valid XML.') from exc
    local = lambda element: element.tag.rsplit('}', 1)[-1]
    namespace = lambda element: element.tag.rsplit('}', 1)[0] if element.tag.startswith('{') else ''
    metadata_namespace = namespace(root)
    rows = [element for element in root.iter() if local(element) == 'MigrationProcessCSVMetadataVORow']
    if len(rows) != 1:
        raise Error('task-validation', 'FSM export must describe exactly one setup task.')
    def direct_fields(element):
        children = list(element)
        if namespace(element) != metadata_namespace or any(namespace(child) != metadata_namespace for child in children):
            raise Error('file-validation', 'FSM metadata fields must use one consistent XML namespace.')
        names = [local(child) for child in children]
        if len(names) != len(set(names)):
            raise Error('file-validation', 'FSM metadata has duplicate direct fields.')
        return {local(child): (child.text or '').strip() for child in children}
    values = direct_fields(rows[0])
    if values.get('ObjectType') != 'TASK' or not task_code or values.get('ObjectShortName') != task_code:
        raise Error('task-validation', 'FSM export metadata does not match the selected setup task.')
    schemas, paths = {}, {}
    for element in root.iter():
        if local(element) != 'MigrationProcessBusinessObjectCSVMetadataVORow':
            continue
        fields = direct_fields(element)
        name = fields.get('BusinessObjectShortName')
        attributes = tuple(value.strip() for value in fields.get('XmlAttributeList', '').split(','))
        if not name or name in schemas or not all(attributes) or len(attributes) != len(set(attributes)):
            raise Error('file-validation', 'FSM metadata has missing or ambiguous business-object attributes.')
        schemas[name] = frozenset(attributes)
        path = fields.get('XmlNodePath', '')
        if path:
            segments = tuple(path.split('/')[1:])
            if not path.startswith('/') or not segments or any(part in {'', '.', '..'} for part in segments):
                raise Error('file-validation', 'FSM metadata has an invalid XML node path.')
            if segments in paths.values():
                raise Error('file-validation', 'FSM metadata has ambiguous XML node paths.')
            paths[name] = segments
    if not schemas:
        raise Error('file-validation', 'FSM metadata has no business-object attribute definitions.')
    csv_members = {}
    for business_object in schemas:
        matching = [name for name in members if name.rsplit('/', 1)[-1] == business_object + '.csv']
        if len(matching) > 1:
            raise Error('file-validation', 'FSM metadata resolves to multiple CSV members for one business object.')
        if matching:
            csv_members[business_object] = matching[0]
    relationships = []
    allowed = dict(schemas)
    for business_object, member in csv_members.items():
        try:
            headers = _csv_rows(members[member])[0]
        except (UnicodeDecodeError, csv.Error, IndexError) as exc:
            raise Error('file-validation', 'FSM CSV members must contain valid UTF-8 CSV data.') from exc
        references = set()
        for header in headers:
            if header in schemas[business_object] or '.' not in header:
                continue
            parent, separator, attribute = header.rpartition('.')
            parent_path, child_path = paths.get(parent), paths.get(business_object)
            if (not separator or parent not in schemas or attribute not in schemas[parent]
                    or parent not in csv_members or not parent_path or not child_path
                    or len(parent_path) >= len(child_path) or child_path[:len(parent_path)] != parent_path):
                raise Error('file-validation', 'FSM qualified column must reference a declared XML ancestor attribute.')
            references.add(header)
            relationships.append((member, header, csv_members[parent], attribute))
        allowed[business_object] = schemas[business_object] | references
        _validate_fsm_csv(members[member], allowed[business_object])
    _validate_fsm_relationships(members, relationships)
    return members, allowed, tuple(relationships)


def read_fsm_members(content, task_code):
    """Validate a captured export and return a read-only member-byte mapping."""
    members, _, _ = _read_fsm_export(content, task_code)
    return MappingProxyType(members)


def prepare_fsm_candidate(load, task_code, transform):
    """Freeze CSV replacements without producing an archive or changing ASM metadata.

    Only trusted task adapters supply ``transform``. Its input is a read-only map
    of captured archive members; its result maps existing CSV names to bytes.
    Business-specific values and allowed field changes remain task-rule concerns.
    """
    if (load.source_type != loader.FSM_SOURCE_TYPE or load.native is None
            or load.members or load.companions or load.omitted_sources
            or load.replaced_sources or load.cx_files):
        raise Error('source-selection', 'FSM candidate preparation requires one unchanged native FSM source.')
    members, schemas, relationships = _read_fsm_export(load.native, task_code)
    replacements = transform(MappingProxyType(members), task_code)
    if not isinstance(replacements, Mapping) or not replacements:
        raise Error('file-validation', 'FSM adapter must return at least one existing CSV replacement.')
    captured = []
    for name, content in replacements.items():
        if (not isinstance(name, str) or name not in members or not name.lower().endswith('.csv')
                or not isinstance(content, bytes)):
            raise Error('file-validation', 'FSM replacements must contain bytes for existing CSV members only.')
        business_object = name.rsplit('/', 1)[-1][:-4]
        if business_object not in schemas:
            raise Error('file-validation', 'FSM replacement has no exact metadata business-object definition.')
        _validate_fsm_csv(content, schemas[business_object])
        captured.append(Member(name, content=bytes(content), source=load.sources[0]))
    _validate_fsm_relationships({**members, **{member.name: member.content for member in captured}}, relationships)
    # Preserve original archive order rather than accepting adapter iteration order.
    order = {name: index for index, name in enumerate(members)}
    captured.sort(key=lambda member: order[member.name])
    return core.check_load_paths(replace(load, members=tuple(captured),
                                    replaced_sources=tuple(member.name for member in captured)))


def create_fsm_candidate_session(args, transform, *, comparison_sources=()):
    """Prepare a task-owned candidate before any rule event or approval exists."""
    bootstrap = core.create_session(args)
    try:
        if (bootstrap.state != 'awaiting_task_rules' or bootstrap.preview is not None
                or len(bootstrap.sources) != 1 or len(bootstrap.loads) != 1
                or bootstrap.schemas or bootstrap.allow_override):
            raise Error('source-selection', 'Select one native FSM export with ordinary task validation.')
        comparisons = tuple(comparison_sources)
        for source in comparisons:
            if not isinstance(source, core.SourceSnapshot):
                raise Error('source-selection', 'FSM comparison evidence must be a captured source snapshot.')
            read_fsm_members(source.content, bootstrap.plan.get('taskCode'))
        candidate = prepare_fsm_candidate(bootstrap.loads[0], bootstrap.plan.get('taskCode'), transform)
        return FsmCandidateSession(
            bootstrap.sources, (candidate,), bootstrap.config, bootstrap.run_id,
            bootstrap.plan, bootstrap.binding, audit=bootstrap.audit,
            supports_task_code=bootstrap.supports_task_code, hook=bootstrap.hook,
            clock=bootstrap.clock, timeout=bootstrap.timeout,
            poster=bootstrap.poster, uploader=bootstrap.uploader,
            allow_override=False, schemas=bootstrap.schemas, comparison_sources=comparisons,
        )
    finally:
        bootstrap.release()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[name] = loaded
    spec.loader.exec_module(loaded)
    return loaded


codes = module("communicate_template_codes", AREA / "manage-email-templates/scripts/generate_message_design_code.py")
TASKS = {
    "profile": ("Manage Email Profiles", "ORA_IRC_EMP_CAMP_VANITY_CONFIG"),
    "template": ("Manage Email Templates", "ORA_IRC_DESIGN_EMP_CAMPAIGN_EMAIL_TEMPLATES"),
    "numbering": ("Manage Communicate Info", "ORA_IRC_EMP_CAMP_INFORMATION"),
    "sms": ("Manage SMS Configuration", "ORA_IRC_EMP_CAMP_SMS_CONFIG"),
    "link": ("Manage Predefined Links", "ORA_IRC_EMP_CAMP_DEEP_LINKS"),
    "team": ("Manage Communication Teams", "ORA_IRC_EMP_CAMP_COMM_TEAMS"),
}
OPERATIONS = (
    "profile-create", "profile-delete", "template-create", "template-status",
    "template-filter-new", "numbering-update", "sms-create", "link-activate",
    "link-rename", "team-create",
)
LAYOUT = '{"backgroundColor":"#ffffff","pageColor":"#ffffff","sections":[{"id":"section_1_0_0cwv9psl","style":"","noOfColumns":1,"columnType":"a","editLock":false,"row":0,"rowIndex":0,"components":[]}]}'


def table(content):
    try:
        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")), strict=True)
        fields = reader.fieldnames
        if not fields or len(fields) != len(set(fields)) or any(not field for field in fields):
            raise ValueError("CSV requires unique nonblank headers.")
        rows = list(reader)
    except (UnicodeDecodeError, csv.Error) as error:
        raise ValueError("Current export must contain valid UTF-8 CSV data.") from error
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError("CSV row does not match its header.")
    return fields, rows


def render(fields, rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=fields, quoting=csv.QUOTE_ALL, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def select(members, required, *, exclude=()):
    matches = []
    for name, content in members.items():
        if not name.lower().endswith(".csv"):
            continue
        fields, rows = table(content)
        if set(required) <= set(fields) and not set(exclude) & set(fields):
            matches.append((name, fields, rows))
    if len(matches) != 1:
        raise ValueError("Current export must identify exactly one CSV with fields: " + ", ".join(required))
    return matches[0]


def required(values, key):
    value = values.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Supply a nonblank " + key + ".")
    return value


def only(values, allowed):
    if set(values) - set(allowed):
        raise ValueError("Unsupported request fields: " + ", ".join(sorted(set(values) - set(allowed))))
    if any(not isinstance(value, str) for value in values.values()):
        raise ValueError("Request field values must be strings.")


def exact(rows, identity):
    found = [row for row in rows if all(row.get(key) == value for key, value in identity.items())]
    if len(found) != 1:
        raise ValueError("Current export must resolve exactly one requested record.")
    return found[0]


def unique(rows, key, value):
    if any(row.get(key) == value for row in rows):
        raise ValueError("Requested " + key + " already exists in the current export.")


def new_row(fields, values):
    unknown = set(values) - set(fields)
    if unknown:
        raise ValueError("Current export lacks requested fields: " + ", ".join(sorted(unknown)))
    return {field: values.get(field, "") for field in fields}


def profile(members, operation, values):
    only(values, {"ConfigName", "SenderDisplayName", "SenderEmail", "ReplyToDisplayName", "ReplyToEmail"}
         if operation == "profile-create" else {"ConfigName"})
    name = required(values, "ConfigName")
    member, fields, rows = select(members, {"ConfigName", "ObjectStatus"})
    if operation == "profile-delete":
        row = exact(rows, {"ConfigName": name})
        row["ObjectStatus"] = "ORA_DELETED"
        return {member: render(fields, rows)}
    required(values, "SenderDisplayName")
    email = required(values, "SenderEmail")
    if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) is None:
        raise ValueError("Supply a valid sender email address.")
    unique(rows, "ConfigName", name)
    fields = [field for field in fields if field != "ConfigId"]
    data = {"ReplyToDisplayName": "", "ReplyToEmail": "", **values, "ObjectStatus": "ORA_ACTIVE"}
    return {member: render(fields, [new_row(fields, data)])}


def code_field(fields):
    matches = [field for field in fields if field == "MessageDesignCode" or field.endswith(".MessageDesignCode")]
    if len(matches) != 1:
        raise ValueError("Require exactly one template relationship code column.")
    return matches[0]


def template_tables(members):
    parent = select(members, {"DesignName", "MessageDesignCode"})
    metadata = select(members, {"DesignMetadata", "MessageLanguage", "DefaultLanguageFlag"}, exclude={"DesignName"})
    types = select(members, {"TypeCode"}, exclude={"DesignName"})
    for _, fields, rows in (metadata, types):
        key = code_field(fields)
        parent_codes = {row["MessageDesignCode"] for row in parent[2]}
        if any(row[key] not in parent_codes for row in rows):
            raise ValueError("Template dependent row has no current parent.")
    names = [row["DesignName"] for row in parent[2]]
    keys = [row["MessageDesignCode"] for row in parent[2]]
    if any(not value for value in names + keys) or len(set(names)) != len(names) or len(set(keys)) != len(keys):
        raise ValueError("Template parents require unique nonblank names and codes.")
    return parent, metadata, types


def template(members, operation, values, target_members=None):
    parent, metadata, types = template_tables(members)
    member, fields, rows = parent
    if operation == "template-status":
        if set(values) == {"Transitions"}:
            transitions = values["Transitions"]
            if (not isinstance(transitions, dict) or not transitions
                    or any(not isinstance(key, str) or not key.strip() or not isinstance(value, str)
                           for key, value in transitions.items())):
                raise ValueError("Transitions must map one or more exact template codes to requested statuses.")
        else:
            only(values, {"MessageDesignCode", "DesignStatusCode"})
            transitions = {required(values, "MessageDesignCode"): required(values, "DesignStatusCode")}
        for code, status in transitions.items():
            row = exact(rows, {"MessageDesignCode": code})
            if "DesignStatusCode" not in fields or row.get("DesignTypeCode") != "ORA_EMP_CAMP_TEMPLATE_USER":
                raise ValueError("Status changes require a Campaign template and current status field.")
            if status not in {"ORA_ACTIVE", "ORA_INACTIVE"} or row["DesignStatusCode"] not in {"ORA_ACTIVE", "ORA_INACTIVE"}:
                raise ValueError("Only supported Active/Inactive template transitions are allowed.")
            if row["DesignStatusCode"] == status:
                raise ValueError("Template already has the requested status.")
            row["DesignStatusCode"] = status
        return {member: render(fields, rows)}
    if operation == "template-filter-new":
        only(values, set())
        if target_members is None:
            raise ValueError("Supply the fresh target export for new-only filtering.")
        _, _, targets = select(target_members, {"DesignName", "MessageDesignCode"})
        names = {row["DesignName"] for row in targets}
        keys = {row["MessageDesignCode"] for row in targets}
        if len(names) != len(targets) or len(keys) != len(targets) or "" in names or "" in keys:
            raise ValueError("Target template identities must be unique and nonblank.")
        kept = [row for row in rows if row["DesignName"] not in names and row["MessageDesignCode"] not in keys]
        if not kept:
            raise ValueError("No new Campaign templates remain for import.")
        if any(row.get("DesignTypeCode") != "ORA_EMP_CAMP_TEMPLATE_USER" for row in kept):
            raise ValueError("Only Campaign Communication Templates are supported.")
        retained = {row["MessageDesignCode"] for row in kept}
        result = {member: render(fields, kept)}
        for child, columns, records in (metadata, types):
            key = code_field(columns)
            result[child] = render(columns, [row for row in records if row[key] in retained])
        return result
    only(values, {"DesignName", "EmailEditor", "TemplateDescription", "TypeCode", "DesignStatusCode"})
    name = required(values, "DesignName")
    editor = required(values, "EmailEditor")
    editors = {"Basic": "ORA_BASIC", "Advanced Block": "ORA_ADVANCED", "HTML": "ORA_HTML"}
    if editor not in editors:
        raise ValueError("Select Basic, Advanced Block, or HTML.")
    unique(rows, "DesignName", name)
    type_code = required(values, "TypeCode")
    if "DesignStatusCode" in values and values["DesignStatusCode"] not in {"ORA_DRAFT", "ORA_ACTIVE", "ORA_INACTIVE"}:
        raise ValueError("Unsupported template creation status.")
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%y%m%d%H%M%S") + f"{now.microsecond // 1000:03d}"
    code = codes.generate_unique_code(name, stamp, {row["MessageDesignCode"] for row in rows}, None)
    data = {key: value for key, value in values.items() if key not in {"EmailEditor", "TypeCode"}}
    data.update(MessageDesignCode=code, DesignTypeCode="ORA_EMP_CAMP_TEMPLATE_USER", DesignEditorTypeCode=editors[editor])
    result = {member: render(fields, [new_row(fields, data)])}
    child, columns, _ = metadata
    result[child] = render(columns, [new_row(columns, {
        code_field(columns): code, "DesignMetadata": "" if editor == "HTML" else LAYOUT,
        "MessageLanguage": "US", "DefaultLanguageFlag": "Y",
    })])
    child, columns, _ = types
    result[child] = render(columns, [new_row(columns, {code_field(columns): code, "TypeCode": type_code})])
    return result


def numbering(members, values):
    only(values, {"NameColumn", "ValueColumn", "GenerationMethod", "StartingValue"})
    name_column, value_column = required(values, "NameColumn"), required(values, "ValueColumn")
    if name_column == value_column:
        raise ValueError("Numbering name and value columns must differ.")
    member, fields, rows = select(members, {name_column, value_column})
    method = required(values, "GenerationMethod")
    methods = {"Automatic": "ORA_CAMP_GEN_METHOD_AUTO", "Manual": "ORA_CAMP_GEN_METHOD_MANUAL",
               "ORA_CAMP_GEN_METHOD_AUTO": "ORA_CAMP_GEN_METHOD_AUTO", "ORA_CAMP_GEN_METHOD_MANUAL": "ORA_CAMP_GEN_METHOD_MANUAL"}
    if method not in methods:
        raise ValueError("Select Automatic or Manual campaign numbering.")
    exact(rows, {name_column: "ORA_HCO_CAMP_NUM_AUTO_GEN_FLAG"})[value_column] = methods[method]
    if "StartingValue" in values:
        if re.fullmatch(r"[1-9][0-9]*", values["StartingValue"]) is None:
            raise ValueError("StartingValue must be a positive whole number.")
        exact(rows, {name_column: "ORA_HCO_CAMP_NUM_INIT_VALUE"})[value_column] = values["StartingValue"]
    else:
        exact(rows, {name_column: "ORA_HCO_CAMP_NUM_INIT_VALUE"})
    return {member: render(fields, rows)}


def sms(members, values):
    allowed = {"ProviderCode", "AccountName", "AccountDescription", "MessageMaxLength", "CommProviderId", "CommAccountType"}
    only(values, allowed)
    member, fields, rows = select(members, allowed)
    name = required(values, "AccountName")
    unique(rows, "AccountName", name)
    provider = values.get("ProviderCode") or "TWILIO"
    if provider not in {"TWILIO", "SYNIVERSE"}:
        raise ValueError("Select TWILIO or SYNIVERSE.")
    identifier = "1" if provider == "TWILIO" else "2"
    if values.get("CommProviderId") and values["CommProviderId"] != identifier:
        raise ValueError("Provider identifier conflicts with the selected provider.")
    length = values.get("MessageMaxLength") or "1600"
    if re.fullmatch(r"[0-9]+", length) is None:
        raise ValueError("MessageMaxLength must be a non-negative whole number.")
    scope = required(values, "CommAccountType")
    if scope != "ORA_HCM_COMMUNICATE":
        raise ValueError("CommAccountType must be ORA_HCM_COMMUNICATE.")
    data = {**values, "ProviderCode": provider, "CommProviderId": identifier, "MessageMaxLength": length}
    return {member: render(fields, [new_row(fields, data)])}


def link(members, operation, values):
    allowed = {"DisplayName", "ObjectType", "Action"} | ({"NewDisplayName"} if operation == "link-rename" else set())
    only(values, allowed)
    identity = {field: required(values, field) for field in ("DisplayName", "ObjectType", "Action")}
    member, fields, rows = select(members, {*identity, "StatusCode"})
    row = exact(rows, identity)
    if row["StatusCode"] != "ORA_DRAFT":
        raise ValueError("Predefined-link changes require an exact Draft record.")
    if operation == "link-rename":
        row["DisplayName"] = required(values, "NewDisplayName")
    else:
        row["StatusCode"] = "ORA_ACTIVE"
    return {member: render(fields, rows)}


def team(members, values):
    only(values, {"TeamName", "TypeCode", "StatusCode", "SubscriberCode", "DownloadFlag"})
    member, fields, rows = select(members, {"TeamName", "TeamId", "TypeCode", "StatusCode"})
    name = required(values, "TeamName")
    if name != name.strip() or "  " in name:
        raise ValueError("TeamName cannot contain extra spaces.")
    unique(rows, "TeamName", name)
    type_code = values.get("TypeCode", "ORA_CAMP_COMM_TEAM")
    if type_code not in {"ORA_CAMP_COMM_TEAM", "ORA_BU_COMM_TEAM"}:
        raise ValueError("Select a supported standard or Express Communication Team type.")
    if values.get("StatusCode", "ORA_DRAFT") != "ORA_DRAFT":
        raise ValueError("New teams must remain Draft.")
    subscriber = "EMP_EVENT" if type_code == "ORA_BU_COMM_TEAM" else ""
    if "SubscriberCode" in values and values["SubscriberCode"] != subscriber:
        raise ValueError("SubscriberCode conflicts with the selected team type.")
    data = {**values, "TypeCode": type_code, "StatusCode": "ORA_DRAFT", "TeamId": "", "SubscriberCode": subscriber}
    return {member: render(fields, [new_row(fields, data)])}


def transform_members(members, task_code, operation, values, *, target_members=None):
    if operation not in OPERATIONS:
        raise ValueError("Unsupported FSM operation.")
    if task_code != TASKS[operation.split("-", 1)[0]][1]:
        raise ValueError("Requested operation does not match the selected task.")
    if not isinstance(values, dict):
        raise ValueError("--values must be a JSON object.")
    if operation.startswith("profile-"):
        return profile(members, operation, values)
    if operation.startswith("template-"):
        return template(members, operation, values, target_members)
    if operation == "numbering-update":
        return numbering(members, values)
    if operation == "sms-create":
        return sms(members, values)
    if operation.startswith("link-"):
        return link(members, operation, values)
    return team(members, values)


def session_module():
    return sys.modules[__name__]


def request_json(value):
    def unique_object(items):
        result = {}
        for key, item in items:
            if key in result:
                raise ValueError("Duplicate request field: " + key)
            result[key] = item
        return result
    try:
        return json.loads(value, object_pairs_hook=unique_object)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def parse_args(argv=None):
    api = session_module()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_path", type=Path, help="Fresh task export, retained unchanged on disk.")
    parser.add_argument("--interactive-session", action="store_true", required=True)
    parser.add_argument("--operation", choices=OPERATIONS, required=True)
    parser.add_argument("--values", type=request_json, required=True, help="Business values as a JSON object; never approval state.")
    parser.add_argument("--target-export", type=Path, help="Fresh target export for template-filter-new only.")
    parser.add_argument("--task-context", type=Path, required=True)
    parser.add_argument("--task-name", required=True)
    parser.add_argument("--sequence", type=int, required=True)
    parser.add_argument("--run-config", type=Path, default=api.core.loader.DEFAULT_RUN_CONFIG)
    api.core.metadata.add_oauth_arguments(parser)
    selected = parser.parse_args(argv)
    expected, _ = TASKS[selected.operation.split("-", 1)[0]]
    if selected.task_name != expected or selected.sequence < 1:
        parser.error("Select the exact operation task name and a positive sequence.")
    if bool(selected.target_export) != (selected.operation == "template-filter-new"):
        parser.error("--target-export is required only for template-filter-new.")
    if not isinstance(selected.values, dict):
        parser.error("--values must contain a JSON object.")
    args = api.core.loader.parse_args([])
    vars(args).update(vars(selected))
    args.source_path = str(args.source_path)
    return api, args


def main(argv=None):
    api, args = parse_args(argv)
    def factory(current):
        target = None
        comparisons = ()
        if current.target_export:
            # Capture comparison evidence once, before any preview or approval.
            snapshot = api.core.SourceSnapshot.capture(current.target_export)
            target = api.read_fsm_members(snapshot.content, TASKS["template"][1])
            comparisons = (snapshot,)
        return api.create_fsm_candidate_session(current, lambda members, task_code:
            transform_members(members, task_code, current.operation, current.values, target_members=target),
            comparison_sources=comparisons)
    return api.core.run_session(args, factory=factory)


if __name__ == "__main__":
    raise SystemExit(main())
