"""Publish and read the private, user-fillable Learning Audience workbook.

This intake adapter performs no Fusion calls and grants no submission approval.
Its resource bounds are local parser safeguards, not Fusion business limits.
"""
from __future__ import annotations

import csv
from datetime import date
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
from types import SimpleNamespace
import zipfile
import zlib
from xml.etree import ElementTree as ET

from user_group_intake import HEADERS, IDENTIFIER_TYPES, MEMBERS_HEADERS, parse_intake, private_path
from parent_batch import workbook
from person_resolution import normalize_reference
from user_group_validation import validate_report_name

FILENAME = "manage-user-groups-template.xlsx"
TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / FILENAME
GROUP_HEADERS = ("Group Key", *HEADERS)
PEOPLE_HEADERS = ("Group Key", *MEMBERS_HEADERS[1:])
EXTENDED_PEOPLE_HEADERS = (*PEOPLE_HEADERS, "Participant Selection Method", "Rule Details")
# Preserve the earlier eight-column format for previously downloaded workbooks.
CURRENT_PEOPLE_HEADERS = (*EXTENDED_PEOPLE_HEADERS, "Filtered List Name", "Rule Name")
ROLE_PEOPLE_HEADERS = ("Group Key", "Role", "Selection Method", "Person", "Rule Details", "Filtered List Name", "Rule Name")
DETAILS_PEOPLE_HEADERS = ("Group Key", "Role", "Selection Method", "Details", "Rule Name")
UNIFIED_PEOPLE_HEADERS = ("Group Key", "Role", "Selection Method", "Details")
MANAGER_HEADERS = ("Group Key", "Person ID", "Name", "Person Number", "Work Email", "Username")
PARTICIPANT_HEADERS = ("Group Key", "Selection Method", "Details")
FILTERED_LIST_TYPES = frozenset({"ORA_HCM_LIST", "ORA_LEARNING_RECORD_LIST"})
LIST_PERSON_KINDS = {"ORA_PERSON_LIST": "person_number", "ORA_PERSON_EMAIL_LIST": "email"}
PARTICIPANT_OPTIONS = Path(__file__).with_name("participant_options.json")
MAX_ARCHIVE_BYTES = 10 * 1024 * 1024
MAX_EXPANDED_BYTES = 50 * 1024 * 1024
MAX_ARCHIVE_PARTS = 128
MAX_ROWS = 10_001
MAX_COLUMNS = 16
MAX_CELLS = 100_000
# Local processing safeguard for list expansion, not a Fusion business limit.
MAX_EXPANDED_LIST_REFERENCES = 10_000


def participant_options():
    """Read the captured choice catalog; choice validity is not source resolution."""
    try:
        data = PARTICIPANT_OPTIONS.read_bytes()
        catalog = json.loads(data)
        if (not isinstance(catalog, dict)
                or catalog.get("lookup_type") != "ORA_WLF_ORG_PER_CRITERIA_TYPE"
                or not isinstance(catalog.get("captured_on"), str)
                or not isinstance(catalog.get("options"), list) or not catalog["options"]):
            raise ValueError
        date.fromisoformat(catalog["captured_on"])
        labels, codes = {}, set()
        for option in catalog["options"]:
            if (not isinstance(option, dict) or set(option) != {"code", "label", "description"}
                    or any(not isinstance(option.get(field), str) for field in ("code", "label", "description"))
                    or not re.fullmatch(r"[A-Z][A-Z0-9_]{0,29}", option["code"])
                    or not option["label"].strip() or option["label"] != option["label"].strip()
                    or any(ord(character) < 32 for character in option["label"])
                    or option["label"] in labels or option["code"] in codes):
                raise ValueError
            labels[option["label"]] = option
            codes.add(option["code"])
        if labels.get("Person", {}).get("code") != "ORA_PERSON":
            raise ValueError
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise ValueError("The participant selection options catalog is unavailable or invalid; restore the captured lookup catalog before reading this workbook.") from error
    return {"lookup_type": catalog["lookup_type"], "captured_on": catalog["captured_on"],
            "sha256": hashlib.sha256(data).hexdigest(), "by_label": labels}


def _private_source(path):
    source = Path(path).expanduser()
    if source.is_symlink():
        raise ValueError("Use a regular private workbook, not a symbolic link.")
    source = private_path(source)
    if not source.is_file():
        raise ValueError("Select an existing private XLSX workbook.")
    if source.suffix.casefold() != ".xlsx":
        raise ValueError("Use the XLSX Manage User Groups template.")
    return source


def _bounded_bytes(path):
    with path.open("rb") as stream:
        data = stream.read(MAX_ARCHIVE_BYTES + 1)
    if len(data) > MAX_ARCHIVE_BYTES:
        raise ValueError("Workbook exceeds the 10 MiB intake parser limit; split the intake into smaller workbooks.")
    return data


def _xml(archive, name):
    data = archive.read(name)
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("Workbook XML declarations with entities are not supported.")
    return ET.fromstring(data)


def _preflight(data, *, list_attachment=False):
    """Bound sparse cells before core's dense reader, without evaluating formulas."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        infos = archive.infolist()
        if (len(infos) > MAX_ARCHIVE_PARTS
                or sum(item.file_size for item in infos) > MAX_EXPANDED_BYTES
                or any(item.file_size > MAX_ARCHIVE_BYTES for item in infos)):
            raise ValueError("Workbook exceeds local intake parser resource limits; split the intake into smaller workbooks.")
        names = [item.filename for item in infos]
        if len(names) != len(set(names)):
            raise ValueError("Workbook contains duplicate archive parts.")
        if any(item.flag_bits & 1 for item in infos):
            raise ValueError("Encrypted workbooks are not supported.")
        for name in names:
            if name.startswith("/") or ".." in name.split("/") or "\\" in name:
                raise ValueError("Workbook contains an unsafe archive part.")
            if name.lower().endswith("vbaproject.bin") or name.startswith("xl/externalLinks/"):
                raise ValueError("Macros and external workbook links are not supported.")
            if name.endswith((".xml", ".rels")):
                _xml(archive, name)
        relationships = workbook._relationships(archive, "xl/_rels/workbook.xml.rels")
        root = _xml(archive, "xl/workbook.xml")
        shared = workbook._shared_strings(archive)
        sheets, cell_count = {}, 0
        for sheet in root.findall("x:sheets/x:sheet", workbook._NS):
            title = sheet.get("name", "")
            if list_attachment and (not title.strip() or sheets):
                raise ValueError("A list attachment must contain exactly one named worksheet.")
            if not list_attachment and (title not in {"Groups", "Members", "Manager", "Participant", "Instructions", "Examples", "Changes"} or title in sheets):
                raise ValueError("Use Groups with Manager and Participant (or legacy Members), plus optional Changes, Instructions and Examples; no duplicate sheets.")
            relation = relationships.get(sheet.get(f"{{{workbook._REL_NS}}}id", ""))
            if not relation or not relation[0].endswith("/worksheet"):
                raise ValueError("Workbook sheet has no valid worksheet relationship.")
            if relation[1] in sheets.values():
                raise ValueError("Workbook sheets must have distinct worksheet parts.")
            sheets[title] = relation[1]
            sheet_xml = _xml(archive, relation[1])
            seen = set()
            for cell in sheet_xml.findall("x:sheetData/x:row/x:c", workbook._NS):
                row, column = workbook._cell_coordinates(cell.get("r", ""))
                cell_count += 1
                if not 1 <= row <= MAX_ROWS or not 1 <= column <= MAX_COLUMNS or cell_count > MAX_CELLS:
                    raise ValueError("Workbook exceeds the intake parser limit of 10,001 rows, 16 columns per sheet, or 100,000 cells.")
                if list_attachment and column != 1:
                    raise ValueError("A list attachment must contain exactly one column.")
                if (row, column) in seen:
                    raise ValueError("Workbook contains duplicate cell coordinates.")
                seen.add((row, column))
                if cell.find("x:f", workbook._NS) is not None:
                    raise ValueError("Replace workbook formulas with literal text values before reading the intake.")
                cell_type = cell.get("t", "n")
                if cell_type == "e":
                    raise ValueError("Correct workbook error cells before reading the intake.")
                if cell_type == "s":
                    reference = cell.findtext("x:v", default="", namespaces=workbook._NS)
                    if not reference.isdigit() or int(reference) >= len(shared):
                        raise ValueError("Workbook contains an invalid shared-string reference.")
                value = workbook._cell_value(cell, shared, frozenset(), False)
                text_required = list_attachment or title in {"Manager", "Participant", "Changes"} or (title in {"Groups", "Members"} and (
                    row == 1 or column == 1 or title == "Members" and column in {3, 4, 5, 6, 7, 8}))
                if value and text_required and cell_type not in {"inlineStr", "s", "str"}:
                    if list_attachment:
                        raise ValueError(f"Attachment sheet {title}, row {row}: store every identifier and header as text; re-enter numbers from the original source to preserve all digits.")
                    raise ValueError(f"{title} row {row}: Group Key, Person, participant selection fields, and headers must be stored as text; re-enter numbers from the original source to preserve all digits.")
        if list_attachment and len(sheets) != 1:
            raise ValueError("A list attachment must contain exactly one named worksheet.")
        if not list_attachment:
            split = "Manager" in sheets or "Participant" in sheets
            if "Groups" not in sheets or (split and not {"Manager", "Participant"}.issubset(sheets)) or (not split and "Members" not in sheets):
                raise ValueError("Workbook requires Groups and both Manager and Participant sheets, or legacy Groups and Members.")
            if split and "Members" in sheets:
                raise ValueError("Do not mix Manager/Participant sheets with legacy Members; choose one layout.")


class _CapturedWorkbookSource:
    """Supply captured bytes and format to Core's bounded source reader."""

    name = 'captured-learning-audience.xlsx'
    suffix = '.xlsx'

    def __init__(self, data):
        self.content = bytes(data)

    def read_bytes(self):
        return self.content

    def __str__(self):
        return "captured XLSX workbook"


def _read(data, *, list_attachment=False):
    try:
        _preflight(data, list_attachment=list_attachment)
    except (zipfile.BadZipFile, zlib.error, ET.ParseError, KeyError, RuntimeError, NotImplementedError,
            workbook.metadata.DataLoadError, OverflowError) as error:
        raise ValueError("Unable to parse the XLSX intake; use a valid Manage User Groups template.") from error
    try:
        return workbook._read_workbook(_CapturedWorkbookSource(data))
    except (ValueError, TypeError, IndexError, RuntimeError, OverflowError, workbook.metadata.DataLoadError) as error:
        raise ValueError("Unable to parse the XLSX intake; use a valid Manage User Groups template.") from error


def _sheet_rows(sheet, headers):
    rows = sheet.rows
    numbers = getattr(sheet, 'row_numbers', ()) or range(1, len(rows) + 1)
    if (not rows or numbers[0] != 1 or tuple(rows[0][:len(headers)]) != headers
            or any(cell for cell in rows[0][len(headers):])):
        raise ValueError(f"{sheet.title} must keep its template headers in their original order.")
    result = []
    # Core's sparse reader omits empty rows and retains their physical numbers.
    for row_number, cells in zip(numbers[1:], rows[1:]):
        if not any(cell.strip() for cell in cells):
            continue
        if any(cell.strip() for cell in cells[len(headers):]):
            raise ValueError(f"{sheet.title} row {row_number}: remove populated columns outside the template.")
        values = tuple(cells[:len(headers)])
        values += ("",) * (len(headers) - len(values))
        result.append((row_number, values))
    return result


def _key(value, sheet, row):
    if not value.strip() or value != value.strip() or any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise ValueError(f"{sheet} row {row}: Group Key must be nonblank text without surrounding whitespace or control characters.")
    return value


def _member_headers(sheet):
    if sheet.rows and tuple(sheet.rows[0][:len(DETAILS_PEOPLE_HEADERS)]) == DETAILS_PEOPLE_HEADERS:
        return DETAILS_PEOPLE_HEADERS
    if sheet.rows and tuple(sheet.rows[0][:len(UNIFIED_PEOPLE_HEADERS)]) == UNIFIED_PEOPLE_HEADERS:
        return UNIFIED_PEOPLE_HEADERS
    if sheet.rows and tuple(sheet.rows[0][:len(ROLE_PEOPLE_HEADERS)]) == ROLE_PEOPLE_HEADERS:
        return ROLE_PEOPLE_HEADERS
    if sheet.rows and tuple(sheet.rows[0][:len(CURRENT_PEOPLE_HEADERS)]) == CURRENT_PEOPLE_HEADERS:
        return CURRENT_PEOPLE_HEADERS
    if sheet.rows and tuple(sheet.rows[0][:len(EXTENDED_PEOPLE_HEADERS)]) == EXTENDED_PEOPLE_HEADERS:
        return EXTENDED_PEOPLE_HEADERS
    return PEOPLE_HEADERS


def _csv(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream).writerows(rows)
    return stream.getvalue()


def _list_people(details, kind, sheet_row, *, remaining):
    """Expand explicit delimiters; retain duplicates and exact identifier text."""
    people = []
    # A CRLF is one separator. Consecutive separators, trailing separators, and
    # blank lines create empty entries and require correction, never silent loss.
    # Bound split allocation even when one small compressed cell contains a very
    # large list. A limited split leaves at most one unsplit remainder to reject.
    raw_entries = re.split(r"\r\n|[\r\n,;]", details, maxsplit=remaining) if remaining > 0 else []
    if remaining <= 0 or len(raw_entries) > remaining:
        raise ValueError(f"Members row {sheet_row}: the workbook exceeds the local processing limit of 10,000 expanded list references; split the lists across smaller workbooks.")
    for index, raw in enumerate(raw_entries, 1):
        value = raw.strip()
        if not value:
            raise ValueError(f"Members row {sheet_row}, list entry {index}: empty list entries are not allowed; remove blank lines or repeated/trailing separators.")
        if value.casefold().startswith("file:"):
            raise ValueError(f"Members row {sheet_row}: use file:<exact filename> alone, without mixing inline values.")
        try:
            people.append(normalize_reference({"kind": kind, "value": value}))
        except ValueError as error:
            label = "work email address" if kind == "email" else "person number"
            raise ValueError(f"Members row {sheet_row}, list entry {index}: invalid {label}; correct this entry before reading the workbook.") from error
    return people


def _filtered_names(value, sheet_row):
    """Expand comma-separated list names without discarding empty entries."""
    names = [entry.strip() for entry in value.split(",")]
    if (not names or any(not name or any(ord(char) < 32 or ord(char) == 127 for char in name)
                             for name in names)):
        raise ValueError(f"Members row {sheet_row}: Details must contain nonblank filtered list names separated by commas, without empty entries or control characters.")
    if len(names) > MAX_EXPANDED_LIST_REFERENCES:
        raise ValueError(f"Members row {sheet_row}: too many filtered list names; split the intake across smaller workbooks.")
    return names


def _change_resolution_inputs(changes, attachments):
    from user_group_changes import resolution_inputs
    result = {str(r["row"]): resolution_inputs(r, attachments) for r in changes}
    if sum(len(items) for items in result.values()) > MAX_EXPANDED_LIST_REFERENCES:
        raise ValueError("Too many expanded change references; split the workbook.")
    return result


def _change_filtered_inputs(changes, digest, inputs):
    return [{**item, "row_ref": f"changes-{digest}-{request['row']}-{index}",
             "parent_ref": f"changes-parent-{request['row']}", "rule_name_derived": True,
             "provenance": {"sheet": "Changes", "row": request["row"], "entry_index": index}}
            for request in changes for index, item in enumerate(inputs[str(request["row"])], 1)
            if item.get("sourceType") in FILTERED_LIST_TYPES]


def parse_spreadsheet(path, *, attachments=None):
    """Return typed and unresolved intake, linked by exact local Group Key."""
    data = _bounded_bytes(_private_source(path))
    workbook_digest = hashlib.sha256(data).hexdigest()
    sheets = {sheet.title: sheet for sheet in _read(data).sheets}
    # Changes are business requests, never creation rows. Route them before the
    # legacy create adapter so a mixed workbook cannot silently lose mutations.
    if "Changes" in sheets:
        import sys
        common = Path(__file__).resolve().parents[2] / "learning-management-common/scripts"
        if str(common) not in sys.path:
            sys.path.insert(0, str(common))
        from maintenance_intake import parse_changes
        changes = parse_changes(sheets["Changes"].rows, "user-groups")
        if changes:
            creation_rows = any(any(str(c).strip() for c in row)
                                for name in ("Groups", "Manager", "Participant", "Members")
                                if name in sheets for row in sheets[name].rows[1:])
            if creation_rows:
                raise ValueError("Submit creation and Changes rows in separate workbooks; no rows were prepared.")
            resolution_requests = _change_resolution_inputs(changes, attachments)
            return {"status": "requires_live_resolution", "source_kind": "xlsx",
                    "source_sha256": workbook_digest, "change_requests": changes,
                    "resolution_requests": resolution_requests,
                    "unresolved_participant_criteria": _change_filtered_inputs(changes, workbook_digest, resolution_requests),
                    "direct_load_supported": False, "submission_approved": False}
    locations = {}
    alternatives = {}
    if "Manager" in sheets:
        rows = [UNIFIED_PEOPLE_HEADERS]
        for row, cells in _sheet_rows(sheets["Manager"], MANAGER_HEADERS):
            supplied = [(i, value) for i, value in enumerate(cells[1:], 1) if value.strip()]
            if not supplied:
                raise ValueError(f"Manager row {row}: fill at least one of Person ID, Name, Person Number, Work Email or Username; use one person per row.")
            kinds = {1: "person_id", 2: "partial_name", 3: "person_number", 4: "email", 5: "username"}
            alternatives[row] = [normalize_reference({"kind": kinds[i], "value": value}) for i, value in supplied]
            index, value = supplied[0]
            method = "Name (full or partial)" if index == 2 else MANAGER_HEADERS[index]
            locations[len(rows) + 1] = ("Manager", row)
            rows.append((cells[0], "Manager", method, value))
        for row, cells in _sheet_rows(sheets["Participant"], PARTICIPANT_HEADERS):
            locations[len(rows) + 1] = ("Participant", row)
            rows.append((cells[0], "Participant", cells[1], cells[2]))
        sheets["Members"] = SimpleNamespace(title="Members", rows=rows)
    try:
        result = _parse_sheets(sheets, workbook_digest, attachments)
    except ValueError as error:
        def original_location(match):
            sheet, row = locations.get(int(match[1]), ("Members", int(match[1])))
            return f"{sheet} row {row}"
        raise ValueError(re.sub(r"Members row ([0-9]+)", original_location, str(error))) from error
    # Preserve physical source locations, including expanded list/rule provenance.
    def remap(value):
        if isinstance(value, dict):
            if value.get("sheet") == "Members" and value.get("row") in locations:
                value["sheet"], value["row"] = locations[value["row"]]
            for child in value.values():
                remap(child)
        elif isinstance(value, list):
            for child in value:
                remap(child)
    remap(result)
    for member in result["members"]:
        location = result["source_locations"][member["row_ref"]]
        if location["sheet"] == "Manager" and len(alternatives[location["row"]]) > 1:
            member["person"] = {"alternatives": alternatives[location["row"]]}
    return result


def _parse_sheets(sheets, workbook_digest, attachments):
    from user_group_attachments import AttachmentRegistry
    attachment_registry = AttachmentRegistry(attachments)
    groups = _sheet_rows(sheets["Groups"], GROUP_HEADERS)
    member_headers = _member_headers(sheets["Members"])
    members = _sheet_rows(sheets["Members"], member_headers)
    options = participant_options() if member_headers != PEOPLE_HEADERS else None
    keys, group_rows = {}, [HEADERS]
    for sheet_row, cells in groups:
        key = _key(cells[0], "Groups", sheet_row)
        if key in keys:
            raise ValueError(f"Groups row {sheet_row}: Group Key must be unique within this workbook.")
        if not cells[1].strip():
            raise ValueError(f"Groups row {sheet_row}: enter a Title for every populated group row.")
        keys[key] = str(len(group_rows) + 1)
        group_rows.append(cells[1:])
    member_rows, person_members, unresolved, expanded_people, list_rows = [MEMBERS_HEADERS], [], [], [], []
    filtered_list_rows = []
    analyses, report_identities = [], set()
    for sheet_row, cells in members:
        key = _key(cells[0], "Members", sheet_row)
        if key not in keys:
            raise ValueError(f"Members row {sheet_row}: Group Key must exactly match a populated row in Groups.")
        role = cells[1].strip().casefold()
        if role not in {"manager", "participant"}:
            raise ValueError(f"Members row {sheet_row}: Role must be Manager or Participant.")
        selected_method = (cells[2] if member_headers in {
            ROLE_PEOPLE_HEADERS, DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}
                           else cells[4] if member_headers != PEOPLE_HEADERS else "").strip()
        if (any(value.strip().casefold().startswith("file:") for value in cells[3:])
                and (role != "participant" or selected_method not in {
                    "Person number list", "Person work email list"})):
            raise ValueError(f"Members row {sheet_row}: file: references are supported only for Participant Person number list or Person work email list.")
        if member_headers in {DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}:
            group_key, row_role, selected_method, value = cells[:4]
            rule_name = cells[4] if member_headers == DETAILS_PEOPLE_HEADERS else (
                value if role == "participant" and selected_method in {
                    "Worker assignments filtered list", "Learning assignments filtered list"} else "")
            if role == "manager" or selected_method == "Person":
                cells = (group_key, row_role, selected_method, value, "", "", rule_name)
            elif selected_method in {"Worker assignments filtered list", "Learning assignments filtered list"}:
                cells = (group_key, row_role, selected_method, "", "", value, rule_name)
            else:
                cells = (group_key, row_role, selected_method, "", value, "", rule_name)
        role_format = member_headers in {ROLE_PEOPLE_HEADERS, DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}
        if role_format:
            selected = cells[2].strip()
            if not selected:
                raise ValueError(f"Members row {sheet_row}: choose a Selection Method for the selected Role.")
            if role == "manager":
                if selected.casefold() not in IDENTIFIER_TYPES:
                    raise ValueError(f"Members row {sheet_row}: manager Selection Method must identify the person by Name (full or partial), Person ID, Person Number, Work Email, or Username.")
                cells = (*cells[:4], "", *cells[4:])
            else:
                cells = (*cells[:2], "", cells[3], selected, *cells[4:])
        if options is not None:
            method, details = cells[4].strip(), cells[5]
            filtered_list_name, rule_name = (cells[6:8] if member_headers in {CURRENT_PEOPLE_HEADERS, ROLE_PEOPLE_HEADERS, DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}
                                             else ("", ""))
            if role == "manager" and any(value.strip() for value in cells[4:]):
                if member_headers == UNIFIED_PEOPLE_HEADERS:
                    raise ValueError(f"Members row {sheet_row}: manager rows use Selection Method and Details only.")
                if member_headers == DETAILS_PEOPLE_HEADERS:
                    raise ValueError(f"Members row {sheet_row}: manager rows use Selection Method and Details; leave Rule Name blank.")
                if member_headers == ROLE_PEOPLE_HEADERS:
                    raise ValueError(f"Members row {sheet_row}: manager rows use Selection Method and Person; leave Rule Details, Filtered List Name, and Rule Name blank.")
                raise ValueError(f"Members row {sheet_row}: manager rows use Identifier Type and Person only; leave Participant Selection Method, Rule Details, Filtered List Name, and Rule Name blank.")
            if role == "participant":
                option = options["by_label"].get(method or "Person")
                if option is None:
                    field = "Selection Method" if role_format else "Participant Selection Method"
                    raise ValueError(f"Members row {sheet_row}: choose an exact {field} from the participant lookup options.")
                is_filtered_list = option["code"] in FILTERED_LIST_TYPES
                if is_filtered_list:
                    if member_headers not in {CURRENT_PEOPLE_HEADERS, ROLE_PEOPLE_HEADERS, DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}:
                        raise ValueError(f"Members row {sheet_row}: download the latest template with Filtered List Name and Rule Name columns for filtered-list selection methods.")
                    if not filtered_list_name.strip() or not rule_name.strip():
                        raise ValueError(f"Members row {sheet_row}: {'Details (filtered list name)' if member_headers == DETAILS_PEOPLE_HEADERS else 'Filtered List Name'} and Rule Name are both required for filtered-list selection methods.")
                elif filtered_list_name.strip() or rule_name.strip():
                    if member_headers == DETAILS_PEOPLE_HEADERS:
                        raise ValueError(f"Members row {sheet_row}: leave Rule Name blank for this selection method.")
                    raise ValueError(f"Members row {sheet_row}: leave Filtered List Name and Rule Name blank for this selection method.")
                if option["code"] != "ORA_PERSON":
                    if cells[2].strip() or cells[3].strip():
                        if role_format:
                            raise ValueError(f"Members row {sheet_row}: this participant Selection Method uses the rule fields; leave Person blank.")
                        raise ValueError(f"Members row {sheet_row}: non-person participant methods use the rule fields; leave Identifier Type and Person blank.")
                    if option["code"] in LIST_PERSON_KINDS:
                        remaining = MAX_EXPANDED_LIST_REFERENCES - len(expanded_people)
                        if details.strip().casefold().startswith("file:"):
                            entries = attachment_registry.people(
                                details.strip(), LIST_PERSON_KINDS[option["code"]],
                                sheet_row=sheet_row, remaining=remaining)
                        else:
                            entries = [{"person": person} for person in _list_people(
                                details, LIST_PERSON_KINDS[option["code"]], sheet_row, remaining=remaining)]
                        list_rows.append(sheet_row)
                        for entry_index, entry in enumerate(entries, 1):
                            attachment = entry.get("attachment")
                            attachment_ref = f"-attachment-{attachment['sha256']}" if attachment else ""
                            expanded_people.append({
                                "row_ref": f"intake-list-person-{workbook_digest}-row-{sheet_row:04d}-entry-{entry_index:04d}{attachment_ref}",
                                "group_key": key, "role": "participantCriteria", "person": entry["person"],
                                "provenance": {"workbook_sha256": workbook_digest, "sheet": "Members", "row": sheet_row,
                                               "list_source_type": option["code"], "selection_method": option["label"],
                                               "entry_index": entry_index, "participant_options_sha256": options["sha256"],
                                               **({"attachment": attachment} if attachment else {})}})
                        continue
                    if option["code"] == "ORA_ANALYSIS":
                        try:
                            report_name = validate_report_name(details)
                        except ValueError as error:
                            raise ValueError(f"Members row {sheet_row}: {error}") from error
                        identity = (key, report_name)
                        if identity in report_identities:
                            raise ValueError(f"Members row {sheet_row}: duplicate exact Analysis report name within this group; remove or correct the duplicate row.")
                        report_identities.add(identity)
                        analyses.append({
                            "row_ref": f"intake-analysis-criteria-{workbook_digest}-row-{sheet_row:04d}",
                            "group_key": key, "role": "participantCriteria", "sourceType": "ORA_ANALYSIS",
                            "reportName": report_name,
                            "provenance": {"workbook_sha256": workbook_digest, "sheet": "Members",
                                           "row": sheet_row, "participant_options_sha256": options["sha256"]}})
                        continue
                    if not is_filtered_list and not details.strip():
                        raise ValueError(f"Members row {sheet_row}: Rule Details are required for this participant selection method.")
                    criterion = {"row_ref": f"intake-participant-criteria-{workbook_digest}-row-{sheet_row:04d}",
                                 "group_key": key, "role": "participantCriteria",
                                 "sourceType": option["code"], "selection_method": option["label"],
                                 "details": details, "status": "unresolved",
                                 "provenance": {"workbook_sha256": workbook_digest, "sheet": "Members",
                                                "row": sheet_row, "participant_options_sha256": options["sha256"]}}
                    if is_filtered_list:
                        names = (_filtered_names(filtered_list_name, sheet_row)
                                 if member_headers in {DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}
                                 else [filtered_list_name])
                        if len(filtered_list_rows) + len(names) > MAX_EXPANDED_LIST_REFERENCES:
                            raise ValueError(f"Members row {sheet_row}: too many filtered list names; split the intake across smaller workbooks.")
                        for entry_index, name in enumerate(names, 1):
                            item = {**criterion, "filtered_list_name": name,
                                    "rule_name": name if member_headers == UNIFIED_PEOPLE_HEADERS else rule_name}
                            if member_headers == UNIFIED_PEOPLE_HEADERS:
                                item["rule_name_derived"] = True
                            if member_headers in {DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}:
                                item["row_ref"] += f"-entry-{entry_index:04d}"
                                item["provenance"] = {**criterion["provenance"], "entry_index": entry_index}
                            unresolved.append(item)
                            filtered_list_rows.append(sheet_row)
                    else:
                        unresolved.append(criterion)
                    continue
                if details.strip():
                    if role_format:
                        raise ValueError(f"Members row {sheet_row}: Person selection uses Person; leave Rule Details blank.")
                    raise ValueError(f"Members row {sheet_row}: Person selection uses Identifier Type and Person; leave Rule Details blank.")
                if role_format:
                    person_input = cells[3]
                    if not person_input.strip() or any(ord(character) < 32 or ord(character) == 127 for character in person_input):
                        raise ValueError(f"Members row {sheet_row}: enter one nonblank Person value without control characters.")
                    unresolved.append({"row_ref": f"intake-participant-criteria-{workbook_digest}-row-{sheet_row:04d}",
                                       "group_key": key, "role": "participantCriteria",
                                       "sourceType": "ORA_PERSON", "selection_method": "Person",
                                       "person_input": person_input, "status": "identifier_kind_required",
                                       "provenance": {"workbook_sha256": workbook_digest, "sheet": "Members",
                                                      "row": sheet_row, "participant_options_sha256": options["sha256"]}})
                    continue
        kind = IDENTIFIER_TYPES.get(cells[2].strip().casefold())
        if kind is not None:
            try:
                normalize_reference({"kind": kind, "value": cells[3]})
            except ValueError as error:
                raise ValueError(f"Members row {sheet_row}: {error}") from error
        member_rows.append((keys[key], *cells[1:4]))
        person_members.append((sheet_row, cells))
    try:
        result = parse_intake(_csv(group_rows), _csv(member_rows))
    except ValueError as error:
        def location(match):
            is_member = bool(match.group(1))
            physical_rows = person_members if is_member else groups
            record_index = int(match.group(2)) - 2
            if not 0 <= record_index < len(physical_rows):
                return "Members" if is_member else "Groups"
            return f"{'Members' if is_member else 'Groups'} row {physical_rows[record_index][0]}"
        message = re.sub(r"(Members )?CSV record ([0-9]+)", location, str(error))
        raise ValueError(message) from error
    result.update(source_kind="xlsx", workbook_sha256=workbook_digest, preparation_ready=False,
                  group_key_refs={key: result["roots"][int(record) - 2]["row_ref"] for key, record in keys.items()},
                  source_locations={record["row_ref"]: {"sheet": sheet, "row": physical[0]}
                                    for sheet, records, physical_rows in (
                                        ("Groups", result["roots"], groups), ("Members", result["members"], person_members))
                                    for record, physical in zip(records, physical_rows)})
    for criterion in [*unresolved, *analyses]:
        criterion["parent_ref"] = result["group_key_refs"][criterion.pop("group_key")]
        result["source_locations"][criterion["row_ref"]] = {
            "sheet": "Members", "row": criterion["provenance"]["row"],
            **({"entry_index": criterion["provenance"]["entry_index"]}
               if "entry_index" in criterion["provenance"] else {})}
    for person in expanded_people:
        person["parent_ref"] = result["group_key_refs"][person.pop("group_key")]
        result["source_locations"][person["row_ref"]] = {
            "sheet": "Members", "row": person["provenance"]["row"], "entry_index": person["provenance"]["entry_index"],
            **({"attachment": person["provenance"]["attachment"]} if "attachment" in person["provenance"] else {})}
    result["members"].extend(expanded_people)
    result["members"].sort(key=lambda person: (result["source_locations"][person["row_ref"]]["row"],
                                               result["source_locations"][person["row_ref"]].get("entry_index", 0)))
    result["unresolved_participant_criteria"] = unresolved
    result["analysis_criteria"] = analyses
    result["input_counts"] = {"groups": len(groups), "members": len(members),
                              "member_source_rows": len(members), "direct_person_source_rows": len(person_members),
                              "list_source_rows": len(list_rows), "expanded_list_person_references": len(expanded_people),
                              "person_references": len(result["members"]), "analysis_criteria": len(analyses),
                              "unresolved_participant_criteria": len(unresolved)}
    if filtered_list_rows and member_headers in {DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}:
        result["input_counts"].update(
            filtered_list_source_rows=len(set(filtered_list_rows)),
            expanded_filtered_list_references=len(filtered_list_rows))
    unclassified_people = [criterion for criterion in unresolved if criterion["status"] == "identifier_kind_required"]
    if member_headers in {ROLE_PEOPLE_HEADERS, DETAILS_PEOPLE_HEADERS, UNIFIED_PEOPLE_HEADERS}:
        result["input_counts"]["unclassified_person_references"] = len(unclassified_people)
    result["preparation_blockers"] = ([{"code": "unresolved_participant_criteria",
                                       "row_refs": [criterion["row_ref"] for criterion in unresolved],
                                       "message": "Resolve every participant selection rule through its declared source contract before constructing the final load; do not drop these rows."}]
                                     if unresolved else [])
    if unclassified_people:
        result["preparation_blockers"].append({
            "code": "identifier_kind_required", "row_refs": [criterion["row_ref"] for criterion in unclassified_people],
            "message": "Establish each participant Person input's explicit identifier kind before using the typed person resolver; do not guess person ID versus number, name versus username, or reinterpret email as username."})
    if unresolved:
        result["status"] = "intake_requires_resolution"
    from user_group_followup import intake_participant_choices
    result["participant_choices"] = intake_participant_choices(result)
    if options is not None:
        result["participant_options"] = {key: options[key] for key in ("lookup_type", "captured_on", "sha256")}
    return result


def write_spreadsheet(output_dir, *, dry_run=False):
    """Atomically publish a mode-600 copy of the blank bundled workbook."""
    selected = Path(output_dir).expanduser()
    if selected.is_symlink():
        raise ValueError("Choose a private directory, not a symbolic link.")
    directory = private_path(selected)
    destination = directory / FILENAME
    if directory.exists() and not directory.is_dir():
        raise ValueError("Choose a directory for the intake spreadsheet.")
    if destination.exists() or destination.is_symlink():
        raise ValueError("Intake spreadsheet already exists; choose a new directory instead of overwriting it.")
    if TEMPLATE.is_symlink() or not TEMPLATE.is_file():
        raise ValueError("The bundled Manage User Groups spreadsheet template is unavailable.")
    data = _bounded_bytes(TEMPLATE)
    sheets = {sheet.title: sheet for sheet in _read(data).sheets}
    headers = {"Groups": GROUP_HEADERS}
    if "Manager" in sheets:
        headers.update(Manager=MANAGER_HEADERS, Participant=PARTICIPANT_HEADERS)
        options = participant_options()
    else:
        headers["Members"] = _member_headers(sheets["Members"])
        options = participant_options() if headers["Members"] != PEOPLE_HEADERS else None
    if "Changes" in sheets:
        import sys
        common = Path(__file__).resolve().parents[2] / "learning-management-common/scripts"
        if str(common) not in sys.path:
            sys.path.insert(0, str(common))
        from maintenance_intake import GROUP_HEADERS as CHANGE_HEADERS
        headers["Changes"] = CHANGE_HEADERS
    if any(_sheet_rows(sheets[name], columns) for name, columns in headers.items()):
        raise ValueError("The bundled intake template must contain no example or customer data rows on input sheets.")
    result = {"status": "dry_run" if dry_run else "created", "file": str(destination),
              "artifact_type": "pm_intake_source", "source_kind": "xlsx",
              "direct_load_supported": False, "submission_approved": False,
              "sha256": hashlib.sha256(data).hexdigest(),
              "sheets": {name: list(columns) for name, columns in headers.items()}}
    if options is not None:
        result["participant_options"] = {key: options[key] for key in ("lookup_type", "captured_on", "sha256")}
    if dry_run:
        return result
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    staging = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=directory, delete=False) as stream:
            staging = Path(stream.name)
            os.chmod(staging, 0o600)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(staging, destination)
    finally:
        if staging is not None:
            staging.unlink(missing_ok=True)
    return result
