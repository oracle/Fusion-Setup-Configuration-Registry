"""Build a local code-only FSM candidate from a current Receivables task template."""

import argparse
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo


REPO = Path(__file__).resolve().parents[6]
TASK = "AR_MANAGE_RECEIVABLES_LOOKUPS"
CONTROL = "ASM_SETUP_CSV_METADATA.xml"
TYPE = "ORA_FINANCIALS_GENERIC_LOOKUP_TYPE"
CODE = "FUN_APP_GENERIC_LOOKUP"
SERVICE = "oracle.apps.financials.commonModules.appsLookups.appsLookupService.appsLookupService"
TYPE_ROOT = "/LookupTypeGenericVO/LookupTypeGenericVORow"
CODE_ROOT = "/LookupGenericVO/LookupGenericVORow"
TYPE_KEY = ("LookupType", "ViewApplicationId")
CODE_KEY = ("LookupType", "LookupCode", "ViewApplicationId", "SetCode")
OBJECTS = {
    TYPE: ("LookupTypeGeneric1", TYPE_ROOT, ()),
    TYPE + "_TRANSLATION": (
        "LookupTypeGeneric1", TYPE_ROOT + "/LooupTypeGenericTranslation/LookupTypeGenericTranslationVORow",
        tuple(f"{TYPE}.{field}" for field in TYPE_KEY),
    ),
    CODE: ("LookupGeneric1", CODE_ROOT, ()),
    CODE + "_TRANSLATION": (
        "LookupGeneric1", CODE_ROOT + "/LookupGenericTranslation/LookupGenericTranslationVORow",
        tuple(f"{CODE}.{field}" for field in CODE_KEY),
    ),
}
REQUIRED = {"lookup_type", "view_application_id", "set_code", "lookup_code", "meaning"}
OPTIONAL = {"enabled", "display_sequence", "start_date", "end_date", "description", "tag"}
CODE_FIELDS = {*CODE_KEY, "Meaning", "EnabledFlag", "DisplaySequence", "StartDateActive",
               "EndDateActive", "Description", "Tag", "ModuleKey", "ModuleType", "ChangeSinceLastRefresh"}
CODE_FIELD_TYPES = {field: "string" for field in CODE_FIELDS}
CODE_FIELD_TYPES.update(ViewApplicationId="long", DisplaySequence="long", StartDateActive="date", EndDateActive="date")
MAX_TEMPLATE_MEMBER = 256_000
MAX_CSV_BYTES = 10_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def template_contract(template):
    """Return original XML and the ordered fields from a header-only target template."""
    with ZipFile(template) as archive:
        members = {CONTROL, *(f"{name}.csv" for name in OBJECTS)}
        require(set(archive.namelist()) == members and len(archive.namelist()) == len(members),
                "Unexpected or repeated FSM template members")
        require(all(info.file_size <= MAX_TEMPLATE_MEMBER for info in archive.infolist()),
                "FSM template member exceeds the size bound")
        control = archive.read(CONTROL)
        xml_text = control.decode("utf-8-sig")
        require("\x00" not in xml_text and "<!DOCTYPE" not in xml_text.upper(),
                "Use UTF-8 FSM metadata without a document type declaration")
        root = ElementTree.fromstring(xml_text)
        processes = root.findall("MigrationProcessCSVMetadataVORow")
        require(root.tag == "MigrationProcessCSVMetadataVO" and len(processes) == 1,
                "Expected one FSM task process")
        process = processes[0]
        require(process.findtext("ObjectType") == "TASK" and process.findtext("ObjectShortName") == TASK,
                "Template must be for Manage Receivables Lookups")
        batches = process.findall(".//MigrationProcessBatchCSVMetadataVORow")
        require(sorted(node.findtext("BatchName", "") for node in batches) == ["LookupGeneric1", "LookupTypeGeneric1"]
                and all(node.findtext("ServiceName") == SERVICE for node in batches), "Unexpected migration batches")
        nodes = process.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
        require(sorted(node.findtext("BusinessObjectShortName", "") for node in nodes) == sorted(OBJECTS),
                "Unexpected migration objects")
        headers = {}
        for node in nodes:
            name = node.findtext("BusinessObjectShortName")
            batch, path, parent_columns = OBJECTS[name]
            sequence = node.findtext("NodeSequence", "")
            require(node.findtext("BatchName") == batch and node.findtext("XmlNodePath") == path
                    and sequence.isdecimal() and int(sequence) > 0, f"Unexpected migration mapping for {name}")
            fields = node.findtext("XmlAttributeList", "").split(",")
            types = node.findtext("XmlAttributeTypeList", "").split(",")
            expected = fields + list(parent_columns)
            require(len(fields) == len(types) and all(fields) and all(types)
                    and len(expected) == len(set(expected)), f"Unexpected metadata attributes for {name}")
            if name == CODE:
                declared = dict(zip(fields, types))
                require(all(declared.get(field) == datatype for field, datatype in CODE_FIELD_TYPES.items()),
                        "Unexpected lookup-code datatypes in the template")
            csv_text = archive.read(f"{name}.csv").decode("utf-8-sig")
            rows = csv.reader(io.StringIO(csv_text, newline=""), strict=True)
            header = next(rows, [])
            require(len(header) == len(expected) and set(header) == set(expected),
                    f"Unexpected CSV columns for {name}")
            require(not any(any(row) for row in rows), "Use a header-only target template")
            headers[name] = header
        return control, headers


def text_value(value, name, limit, *, required=False):
    if value is None and not required:
        return ""
    require(isinstance(value, str) and (not required or bool(value.strip())), f"Supply {name}")
    require("\x00" not in value and len(value.encode("utf-16-le")) <= 2 * limit,
            f"{name} must fit {limit} UTF-16 units without NUL")
    return value


def fsm_date(value, name):
    if value is None:
        return ""
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value),
            f"Use YYYY-MM-DD for {name}")
    try:
        return date.fromisoformat(value).isoformat().replace("-", "/")
    except ValueError as exc:
        raise ValueError(f"{name} must be a valid calendar date") from exc


def normalize_rows(design):
    """Validate local fields, including duplicate identifiers and meanings in a batch."""
    require(isinstance(design, list) and bool(design), "Supply a nonempty array of lookup codes")
    codes, meanings, normalized = set(), set(), []
    for index, item in enumerate(design, 1):
        try:
            require(isinstance(item, dict) and REQUIRED <= item.keys() <= REQUIRED | OPTIONAL,
                    "Supply the required identity and meaning with supported optional fields")
            lookup_type = text_value(item["lookup_type"], "Lookup Type", 30, required=True)
            code = text_value(item["lookup_code"], "Lookup Code", 30, required=True)
            set_code = text_value(item["set_code"], "Reference Data Set code", 64, required=True)
            meaning = text_value(item["meaning"], "Meaning", 80, required=True)
            require(all(x == x.strip() for x in (lookup_type, code, set_code)),
                    "Confirm identifiers without surrounding whitespace")
            view = item["view_application_id"]
            require(type(view) is int and 0 <= view < 10**18, "Use a resolved integer ViewApplicationId")
            enabled = item.get("enabled", True)
            require(type(enabled) is bool, "Enabled must be true or false")
            sequence = item.get("display_sequence")
            require(sequence is None or (type(sequence) is int and abs(sequence) < 10**18),
                    "Display Sequence must be an integer of at most 18 digits")
            start = fsm_date(item.get("start_date"), "Start Date")
            end = fsm_date(item.get("end_date"), "End Date")
            require(not start or not end or start <= end, "End Date must be on or after Start Date")

            identity = (lookup_type, view, set_code)
            require((*identity, code) not in codes, "Duplicate Lookup Code in the selected type, view and set")
            require((*identity, meaning) not in meanings, "Duplicate Meaning in the selected type, view and set")
            codes.add((*identity, code))
            meanings.add((*identity, meaning))
            normalized.append({
                "LookupType": lookup_type, "LookupCode": code, "ViewApplicationId": str(view), "SetCode": set_code,
                "Meaning": meaning, "EnabledFlag": "Y" if enabled else "N",
                "DisplaySequence": "" if sequence is None else str(sequence),
                "StartDateActive": start, "EndDateActive": end,
                "Description": text_value(item.get("description"), "Description", 240),
                "Tag": text_value(item.get("tag"), "Tag", 150),
                "ModuleKey": "AR", "ModuleType": "APPLICATION", "ChangeSinceLastRefresh": "N",
            })
        except ValueError as exc:
            raise ValueError(f"Design row {index}. {exc}") from exc
    return normalized


def build_package(template, design):
    control, headers = template_contract(template)
    codes = normalize_rows(design)
    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        archive.writestr(ZipInfo(CONTROL), control, compress_type=ZIP_DEFLATED)
        for name, fields in headers.items():
            stream = io.StringIO(newline="")
            writer = csv.DictWriter(stream, fieldnames=fields, quoting=csv.QUOTE_ALL)
            writer.writeheader()
            if name == CODE:
                writer.writerows(codes)
            content = stream.getvalue().encode("utf-8")
            require(len(content) <= MAX_CSV_BYTES, f"{name} exceeds the FSM CSV size limit")
            archive.writestr(ZipInfo(f"{name}.csv"), content, compress_type=ZIP_DEFLATED)
    return output.getvalue(), len(codes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("template", type=Path)
    parser.add_argument("design", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        candidate_io = Path(__file__).resolve().with_name("receivables_candidate_zip.py")
        candidate_files = runpy.run_path(str(candidate_io))["candidate_files"]
        with candidate_files(args.template, args.design, args.output, args.project_root) as files:
            template, design, output = files
            package, count = build_package(template, json.load(design))
            output.write(package)
        print(json.dumps({"task": TASK, "lookupCodes": count, "sha256": hashlib.sha256(package).hexdigest()}))
    except (OSError, ValueError, BadZipFile, csv.Error, ElementTree.ParseError) as exc:
        parser.exit(1, f"Candidate preparation failed. {exc}\n")


if __name__ == "__main__":
    main()
