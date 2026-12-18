"""Build an offline FSM CREATE package from a current task template and reviewed inputs."""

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
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile



TASK = "AR_MANAGE_STANDARD_MESSAGES"
CONTROL = "ASM_SETUP_CSV_METADATA.xml"
PARENT = "AR_STANDARD_MESSAGE"
TRANSLATION = "AR_STANDARD_MESSAGE_TRANSLATION"
PARENT_KEY = f"{PARENT}.Name"
ROOT = "/StandardTextVO/StandardTextVORow"
PATHS = {PARENT: ROOT, TRANSLATION: f"{ROOT}/StandardTextTranslation/StandardTextTranslationVORow"}
SERVICE = ("oracle.apps.financials.receivables.collectionSetup.standardMessages."
           "standardMessageService.StandardMessageService")
AUDIT = {"CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin"}
MESSAGE_LIMIT = 2_000
PARENT_FIELDS = {"Name", "TextUseType", "StartDate", "EndDate", "Text", "TextType", "AttributeCategory"}
PARENT_FIELDS.update(f"Attribute{i}" for i in range(1, 16))
FIELDS = {PARENT: PARENT_FIELDS, TRANSLATION: {"Text", "Language", "SourceLang"}}
REQUIRED = {"name", "type_code", "from_date", "message"}
OPTIONAL = {"to_date", "import_language", "translations"}
MAX_TEMPLATE_MEMBER_BYTES = 256_000
MAX_IMPORT_CSV_BYTES = 10_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def template_contract(template):
    """Read the control XML and full CSV headers from a header-only target template."""
    with ZipFile(template) as archive:
        members = [CONTROL, *(f"{entity}.csv" for entity in PATHS)]
        require(sorted(archive.namelist()) == sorted(members),
                "Unexpected or duplicate template members")
        require(all(info.file_size <= MAX_TEMPLATE_MEMBER_BYTES for info in archive.infolist()),
                "Template member is too large")
        control = archive.read(CONTROL)
        root = ElementTree.fromstring(control)
        processes = root.findall("MigrationProcessCSVMetadataVORow")
        require(root.tag == "MigrationProcessCSVMetadataVO" and len(processes) == 1,
                "Expected exactly one FSM task process")
        process = processes[0]
        for field, expected in (("ObjectType", "TASK"), ("ObjectShortName", TASK)):
            require(process.findtext(field) == expected, f"Unexpected control metadata {field}")

        batches = process.findall(".//MigrationProcessBatchCSVMetadataVORow")
        require(len(batches) == 1 and batches[0].findtext("BatchName") == "StandardText"
                and batches[0].findtext("ServiceName") == SERVICE, "Unexpected FSM service or batch")
        objects = process.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
        require(sorted(obj.findtext("BusinessObjectShortName", "") for obj in objects) == sorted(PATHS),
                "Unexpected FSM business objects")

        columns = {}
        for obj in objects:
            entity = obj.findtext("BusinessObjectShortName")
            require(obj.findtext("XmlNodePath") == PATHS[entity] and obj.findtext("BatchName") == "StandardText"
                    and obj.findtext("NodeSequence") == "1", f"Unexpected path, sequence or batch for {entity}")
            attributes = obj.findtext("XmlAttributeList", "").split(",")
            types = obj.findtext("XmlAttributeTypeList", "").split(",")
            expected = FIELDS[entity] | AUDIT
            require(len(attributes) == len(types) == len(expected) and set(attributes) == expected
                    and all(types), f"Unexpected XML attributes for {entity}")
            if entity == TRANSLATION:
                expected |= {PARENT_KEY}
            csv_data = archive.read(f"{entity}.csv").decode("utf-8-sig")
            rows = csv.reader(io.StringIO(csv_data, newline=""), strict=True)
            header = next(rows, [])
            require(len(header) == len(expected) and set(header) == expected,
                    f"Unexpected CSV header for {entity}")
            require(not any(any(row) for row in rows), "Use a header-only target template")
            columns[entity] = header
    return control, columns


def required_text(value, label, limit):
    require(isinstance(value, str) and bool(value.strip()), f"{label} is required")
    require(len(value.encode("utf-16-le")) <= 2 * limit and "\x00" not in value,
            f"{label} must fit {limit} UTF-16 code units without NUL")
    return value


def fsm_date(value, label):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value),
            f"Use YYYY-MM-DD for {label}")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"{label} must be a valid calendar date") from error
    return parsed.isoformat().replace("-", "/")


def language_code(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Z0-9]{1,4}", value),
            "Use a resolved Oracle language code")
    return value


def build_rows(design):
    require(isinstance(design, list) and bool(design), "Supply a nonempty array of messages")
    parent_rows, translation_rows = [], []
    identities = set()
    for index, item in enumerate(design, 1):
        try:
            require(isinstance(item, dict) and REQUIRED <= item.keys() <= REQUIRED | OPTIONAL,
                    "Provide name, type_code, from_date and message and use supported optional fields")
            name = required_text(item["name"], "Name", 30)
            require(name == name.strip(), "Name must have no surrounding whitespace")
            require(name not in identities, "Duplicate Name in the design")
            identities.add(name)
            type_code = required_text(item["type_code"], "TextUseType", 15)
            require(type_code == type_code.strip(), "Use the exact target Type code")
            start = fsm_date(item["from_date"], "From Date")
            end = fsm_date(item["to_date"], "To Date") if "to_date" in item else ""
            require(not end or end >= start, "To Date precedes From Date")
            parent_rows.append({"Name": name, "TextUseType": type_code, "StartDate": start,
                                "EndDate": end, "Text": required_text(item["message"], "Message", MESSAGE_LIMIT)})

            children = item.get("translations", [])
            require(isinstance(children, list), "Translations must be an array")
            languages = {language_code(item.get("import_language"))} if children else set()
            for child in children:
                require(isinstance(child, dict) and child.keys() == {"language", "message"},
                        "A translation requires language and message")
                language = language_code(child["language"])
                require(language not in languages, "Repeated or import language in translations")
                languages.add(language)
                translation_rows.append({PARENT_KEY: name, "Language": language, "SourceLang": language,
                                         "Text": required_text(child["message"], "Translation message", MESSAGE_LIMIT)})
        except (TypeError, ValueError) as error:
            raise ValueError(f"Design row {index}. {error}") from error
    return {PARENT: parent_rows, TRANSLATION: translation_rows}


def build_package(template, design):
    control, columns = template_contract(template)
    rows = build_rows(design)
    output = io.BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr(CONTROL, control)
        for entity, header in columns.items():
            stream = io.StringIO(newline="")
            writer = csv.DictWriter(stream, fieldnames=header, quoting=csv.QUOTE_ALL)
            writer.writeheader()
            writer.writerows(rows[entity])
            contents = stream.getvalue().encode("utf-8")
            require(len(contents) <= MAX_IMPORT_CSV_BYTES, f"{entity} exceeds the FSM CSV size limit")
            archive.writestr(f"{entity}.csv", contents)
    return output.getvalue(), {entity: len(records) for entity, records in rows.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("template", type=Path)
    parser.add_argument("design", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        candidate_io = (Path(__file__).resolve().parents[2]
                        / "manage-receivables-lookups/scripts/receivables_candidate_zip.py")
        candidate_files = runpy.run_path(str(candidate_io))["candidate_files"]
        with candidate_files(args.template, args.design, args.destination, args.project_root) as files:
            template, design, output = files
            data, counts = build_package(template, json.load(design))
            output.write(data)
        print(json.dumps({"task": TASK, "rowCounts": counts, "sha256": hashlib.sha256(data).hexdigest()}))
    except (OSError, ValueError, BadZipFile, csv.Error, ElementTree.ParseError) as error:
        parser.exit(1, f"Package preparation failed. {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
