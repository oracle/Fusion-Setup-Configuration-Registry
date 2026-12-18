"""Validate workbook input and prepare or reconcile an offline FSM candidate."""

import argparse
import csv
import hashlib
import io
import json
import posixpath
import re
import sys
import zipfile
from project_paths import active_project, project_path
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from artifact_publication import publish_files, publish_json

TASK = "EXM_MANAGE_CORPORATE_CARD_TRANSACTION_SUBMISSION_POLICIES"
SETTING = "CC_TRX_AGE_LIMIT"
CSV = "EXM_ORG_SETTING.csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
HEADERS = ("BuName", "SettingCode", "CreationDate", "CreatedBy", "LastUpdateDate",
           "LastUpdatedBy", "LastUpdateLogin", "SettingValue", "SettingValueDecoded")
XML_ATTRIBUTES = (HEADERS[2:7] + ("SettingCode", "SettingValue", "BuName", "SettingValueDecoded"))
XML_TYPES = ("dateTime", "string", "dateTime", "string", "string", "string", "string", "string", "string")
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
MODE = "Enable Corporate Card Transaction Age Limit*"
DAYS = "Corporate Card Transaction Age Limit in Days‡"
SHEETS = {"All Business Units": (MODE, DAYS),
          "Business Unit Policies": ("Business Unit*", MODE, DAYS)}
REFERENCE_SHEET = "Reference Values"
MAX_DAYS = 2147483647
MAX_AGE = timedelta(hours=1)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def xml(raw):
    text = raw.decode("utf-8-sig")
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise ValueError("DTD and XML entity declarations are unsupported.")
    return ElementTree.fromstring(raw)


def archive_names(archive, *, max_members):
    files = archive.infolist()
    names = {entry.filename for entry in files}
    if (len(files) != len(names) or len(files) > max_members
            or sum(entry.file_size for entry in files) > 32_000_000
            or any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in names)):
        raise ValueError("Archive has unsafe paths, duplicate members, or excessive size.")
    return names


def fresh(value, now):
    try:
        stamp = datetime.fromisoformat(value)
        age = now - stamp
    except (TypeError, ValueError) as error:
        raise ValueError("Missing or invalid snapshot timestamp.") from error
    if not timedelta(0) <= age <= MAX_AGE:
        raise ValueError("The lookup or FSM export is stale. Refresh the target evidence.")


def export_time(metadata):
    timestamp = datetime.fromisoformat(xml(metadata).findtext(".//ProcessEndDate", ""))
    return timestamp.replace(tzinfo=timestamp.tzinfo or timezone.utc)


def open_package(raw, *, environment, template=False, now=None):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive_names(archive, max_members=2) != {CSV, METADATA}:
            raise ValueError("Expected exactly the organization-setting CSV and FSM metadata.")
        metadata = archive.read(METADATA)
        root = xml(metadata)
        package = root.findall("MigrationProcessCSVMetadataVORow")
        if root.tag != "MigrationProcessCSVMetadataVO" or len(package) != 1:
            raise ValueError("Invalid task export metadata.")
        identity = package[0]
        expected = {"ObjectShortName": TASK, "ObjectType": "TASK", "ProcessType": "EXPORT",
                    "ProcessStatus": "COMPLETED", "ProcessEnv": environment}
        if any(identity.findtext(name) != value for name, value in expected.items()):
            raise ValueError("The FSM package must be a completed exact-task export from the target.")
        release = identity.findtext("ProcessRelease")
        if not release or not re.fullmatch(r"\d+(?:\.\d+){3,5}", release):
            raise ValueError("The FSM package must identify its Fusion release.")
        if now is not None:
            fresh(export_time(metadata).isoformat(), now)
        objects = identity.findall("MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow")
        if len(objects) != 1 or any(objects[0].findtext(key) != value for key, value in {
            "BusinessObjectShortName": "EXM_ORG_SETTING",
            "XmlNodePath": "/OrgSettingVO/OrgSettingVORow",
            "NodeSequence": "1",
            "XmlAttributeList": ",".join(XML_ATTRIBUTES),
            "XmlAttributeTypeList": ",".join(XML_TYPES),
        }.items()):
            raise ValueError("The FSM object schema differs from the reviewed task contract.")
        rows = list(csv.reader(io.StringIO(archive.read(CSV).decode("utf-8-sig"), newline=""), strict=True))
    if not rows or tuple(rows[0]) != HEADERS or any(len(row) != len(HEADERS) for row in rows):
        raise ValueError("CSV headers or ordered field counts changed.")
    if template and len(rows) != 1:
        raise ValueError("The template-only package must contain just the CSV header.")
    if not template and len(rows) == 1:
        raise ValueError("An empty current export cannot establish target policy state.")
    return release, metadata, rows[1:]


def normalized_name(value):
    return value.strip().casefold()


def effective_day(value):
    if value is None:
        return None
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Lookup dates must use YYYY-MM-DD.")
    return parsed


def lookup_options(units, codes, today):
    names, identifiers = {}, set()
    for item in units:
        identifier = str(item.get("BusinessUnitId", ""))
        name, active = item.get("BusinessUnitName"), item.get("ActiveFlag")
        if (not re.fullmatch(r"[0-9]+", identifier) or int(identifier) <= 0
                or int(identifier) in identifiers or type(active) is not bool
                or not isinstance(name, str) or not name.strip()):
            raise ValueError("Malformed or duplicate financial business unit.")
        identifiers.add(int(identifier))
        if active:
            key = normalized_name(name)
            if key in names:
                raise ValueError("Duplicate active business-unit names block exact resolution.")
            names[key] = name
    choices, seen_codes, aliases = {}, set(), {}
    for item in codes:
        code, meaning, enabled = item.get("LookupCode"), item.get("Meaning"), item.get("EnabledFlag")
        start, end = effective_day(item["StartDateActive"]), effective_day(item["EndDateActive"])
        if (not isinstance(code, str) or not code or code in seen_codes or enabled not in {"Y", "N"}
                or not isinstance(meaning, str) or not meaning.strip() or (start and end and start > end)):
            raise ValueError("Invalid or duplicate age-limit lookup metadata.")
        seen_codes.add(code)
        if enabled == "N" or (start and start > today) or (end and end < today):
            continue
        if code not in {"D", "N", "Y"}:
            raise ValueError("An active age-limit lookup code has unverified policy semantics.")
        choices[code] = meaning
        for alias in {normalized_name(code), normalized_name(meaning)}:
            if aliases.setdefault(alias, code) != code:
                raise ValueError("Age-limit lookup meanings are ambiguous.")
    if not names or not ({"Y", "N"} & choices.keys()):
        raise ValueError("The target returned no available business units or global policy choices.")
    return names, choices, aliases


def references(snapshot, environment, now, baseline_sha256=None):
    if (snapshot.get("task_code") != TASK or snapshot.get("environment") != environment
            or snapshot.get("complete") is not True
            or snapshot.get("baseline_sha256") != baseline_sha256
            or not isinstance(snapshot.get("business_units"), list)
            or not isinstance(snapshot.get("enforcement_lookup"), list)):
        raise ValueError("Require complete reference evidence from the selected target, bound to this export.")
    fresh(snapshot.get("captured_at"), now)
    return lookup_options(snapshot["business_units"], snapshot["enforcement_lookup"], now.date())


def cells(raw, shared, *, policy_sheet):
    values = {}
    sheet = xml(raw)
    for cell in sheet.findall("./s:sheetData/s:row/s:c", NS):
        address = cell.get("r", "")
        match = re.fullmatch(r"([A-Z]{1,3})([1-9][0-9]{0,6})", address)
        if not match or address in values:
            raise ValueError("Invalid or repeated workbook cell address.")
        if cell.find("s:f", NS) is not None or cell.get("t") == "e":
            raise ValueError(f"Replace the workbook formula or error at {address} with a literal.")
        kind = cell.get("t", "n")
        value = cell.findtext("s:v", "", NS)
        if kind == "s":
            if not re.fullmatch(r"[0-9]+", value) or int(value) >= len(shared):
                raise ValueError("Workbook contains an invalid shared string.")
            value = shared[int(value)]
        elif kind == "inlineStr":
            value = "".join(node.text or "" for node in cell.findall("s:is//s:t", NS))
        elif kind not in {"n", "str"} and policy_sheet and value:
            raise ValueError(f"Unsupported cell type at {address}. Enter a literal text or number.")
        values[address] = (match[1], int(match[2]), value)
    return values


def read_workbook(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as book:
        names = archive_names(book, max_members=160)
        for name in names:
            if any(part in name.casefold() for part in ("vbaproject", "macrosheets/", "activex/", "externallinks", "embeddings")):
                raise ValueError("Workbook macros and external objects are unsupported.")
            if name.endswith(".rels") and any(node.get("TargetMode", "").casefold() == "external"
                                                for node in xml(book.read(name))):
                raise ValueError("Workbook contains an external relationship.")
        strings = []
        if "xl/sharedStrings.xml" in names:
            strings = ["".join(node.text or "" for node in item.findall(".//s:t", NS))
                       for item in xml(book.read("xl/sharedStrings.xml"))]
        sheets = xml(book.read("xl/workbook.xml")).findall("s:sheets/s:sheet", NS)
        expected_sheets = {*SHEETS, REFERENCE_SHEET}
        if len(sheets) != len(expected_sheets) or {sheet.get("name") for sheet in sheets} != expected_sheets:
            raise ValueError("Use the current workbook with the original three worksheet names.")
        relationships = list(xml(book.read("xl/_rels/workbook.xml.rels")))
        targets = {node.get("Id"): node.get("Target") for node in relationships
                   if node.get("Type", "").endswith("/worksheet")}
        records, seen_targets = [], set()
        for sheet in sheets:
            name = sheet.get("name")
            target = targets.get(sheet.get(REL), "")
            name_in_zip = target.lstrip("/") if target.startswith("/") else posixpath.join("xl", target)
            if not re.fullmatch(r"xl/worksheets/[^/]+\.xml", name_in_zip) or name_in_zip in seen_targets:
                raise ValueError("Invalid or repeated worksheet source.")
            seen_targets.add(name_in_zip)
            values = cells(book.read(name_in_zip), strings, policy_sheet=name in SHEETS)
            if name == REFERENCE_SHEET:
                continue
            expected = dict(zip("ABC", SHEETS[name]))
            actual = {col: value for col, row, value in values.values() if row == 4 and value}
            if actual != expected:
                raise ValueError(f"{name}: headers must match the generated workbook.")
            entries = {}
            for col, row, value in values.values():
                if row < 5 or not value.strip():
                    continue
                if col not in expected or (name == "All Business Units" and row != 5):
                    raise ValueError(f"{name} {col}{row}: populated cell outside the input area.")
                entries.setdefault(row, {})[col] = value
            for row, fields in sorted(entries.items()):
                if name == "All Business Units":
                    records.append((name, row, None, fields.get("A", ""), fields.get("B", "")))
                else:
                    records.append((name, row, fields.get("A", ""), fields.get("B", ""), fields.get("C", "")))
    return records


def existing_policies(rows):
    policies = {}
    for row in rows:
        if row[1] != SETTING:
            continue
        key = normalized_name(row[0])
        if (row[0] and not key) or key in policies:
            raise ValueError("Ambiguous policy identity in the exact-task current export.")
        if row[7] and (not re.fullmatch(r"[0-9]+", row[7]) or int(row[7]) > MAX_DAYS):
            raise ValueError("A baseline policy has an unexpected age-limit value.")
        policies[key] = row
    return policies


def whole_days(value):
    if not re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,10})?(?:[Ee][+-]?[0-9]{1,3})?", value):
        raise ValueError("Enter a nonnegative whole number of days.")
    number = Decimal(value)
    if number > MAX_DAYS or number != number.to_integral_value():
        raise ValueError("Enter a nonnegative whole number of days.")
    return str(int(number))


def changes(records, old, business_units, aliases):
    result, errors, seen = [], [], set()
    for sheet, row, unit, mode, days in records:
        try:
            key = normalized_name(unit) if unit is not None else ""
            if unit is not None and key not in business_units:
                raise ValueError("Choose one active target business unit.")
            if key in seen:
                raise ValueError("Policy scope is duplicated in the workbook.")
            seen.add(key)
            choice = aliases.get(normalized_name(mode))
            if choice is None or (unit is None and choice == "D"):
                raise ValueError("Choose an effective age-limit option for this scope.")
            if choice != "Y" and days:
                raise ValueError("Clear days for the selected age-limit option.")
            prior = old.get(key)
            if choice == "D":
                if prior is not None:
                    raise ValueError("Restore inheritance for an existing override in the Fusion setup UI.")
                continue
            value = whole_days(days) if choice == "Y" else ""
            if prior is not None and prior[7] == value:
                continue
            name = business_units[key] if key else ""
            if prior is not None and prior[0] != name:
                raise ValueError("Business-unit name changed since export. Refresh the current export.")
            result.append({"bu_name": name, "before": prior[7] if prior is not None else None,
                           "after": value, "operation": "update" if prior is not None else "create"})
        except ValueError as error:
            errors.append(f"{sheet}, row {row}: {error}")
    if errors:
        raise ValueError("\n".join(errors))
    return sorted(result, key=lambda item: normalized_name(item["bu_name"]))


def candidate_zip(metadata, plan):
    csv_text = io.StringIO(newline="")
    writer = csv.writer(csv_text, lineterminator="\r\n")
    writer.writerow(HEADERS)
    for item in plan:
        writer.writerow([item["bu_name"], SETTING, "", "", "", "", "", item["after"], item["after"]])
    target = io.BytesIO()
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in [(CSV, csv_text.getvalue().encode("utf-8")), (METADATA, metadata)]:
            member = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            archive.writestr(member, data, compress_type=zipfile.ZIP_DEFLATED)
    return target.getvalue()


def prepare(input_bytes, template_bytes, baseline_bytes, snapshot, environment, now):
    release, metadata, _ = open_package(template_bytes, environment=environment, template=True, now=now)
    baseline_release, _, rows = open_package(baseline_bytes, environment=environment, now=now)
    if release != baseline_release:
        raise ValueError("Template and current exports come from different Fusion releases.")
    baseline_sha = digest(baseline_bytes)
    names, _, aliases = references(snapshot, environment, now, baseline_sha)
    plan = changes(read_workbook(input_bytes), existing_policies(rows), names, aliases)
    candidate = candidate_zip(metadata, plan) if plan else None
    if candidate:
        _, observed_metadata, actual = open_package(candidate, environment=environment)
        expected = [[change["bu_name"], SETTING, "", "", "", "", "", change["after"], change["after"]]
                    for change in plan]
        if observed_metadata != metadata or actual != expected:
            raise ValueError("Candidate failed independent package-shape verification.")
    report = {"task_code": TASK, "environment": environment, "release": release,
              "status": "candidate_verified" if candidate else "no_changes",
              "baseline_sha256": baseline_sha, "workbook_sha256": digest(input_bytes),
              "candidate_sha256": digest(candidate) if candidate else None, "changes": plan}
    return candidate, report


def reconcile(before, after, report, environment, now):
    if (report.get("task_code") != TASK or report.get("environment") != environment
            or report.get("baseline_sha256") != digest(before) or report.get("status") != "candidate_verified"):
        raise ValueError("Reconciliation requires the exact baseline and verified candidate report.")
    before_release, before_metadata, old = open_package(before, environment=environment)
    after_release, after_metadata, new = open_package(after, environment=environment, now=now)
    if (before_release != after_release or before_release != report.get("release")
            or export_time(after_metadata) <= export_time(before_metadata)):
        raise ValueError("Reconciliation requires a fresh export from the same target release.")
    expected = {key: row[7] for key, row in existing_policies(old).items()}
    for change in report["changes"]:
        expected[normalized_name(change["bu_name"])] = change["after"]
    observed = {key: row[7] for key, row in existing_policies(new).items()}
    # A shared business-object export includes settings the candidate never owns.
    def business_rows(rows):
        return Counter((row[0], row[1], row[7], row[8]) for row in rows if row[1] != SETTING)

    policy_match = expected == observed
    unrelated_match = business_rows(old) == business_rows(new)
    return {"status": "verified" if policy_match and unrelated_match else "difference",
            "policies_match": policy_match, "unrelated_settings_match": unrelated_match,
            "after_sha256": digest(after)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    preparation = sub.add_parser("prepare")
    for name in ("workbook", "template", "baseline", "references", "candidate", "report"):
        preparation.add_argument(f"--{name}", type=Path, required=True)
    verification = sub.add_parser("reconcile")
    for name in ("baseline", "after", "report", "output"):
        verification.add_argument(f"--{name}", type=Path, required=True)
    options = sub.add_parser("workbook-options")
    options.add_argument("--references", type=Path, required=True)
    options.add_argument("--output", type=Path, required=True)
    for command in (preparation, verification, options):
        command.add_argument("--environment", required=True)
        command.add_argument("--project-id", required=True)
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    try:
        project = active_project(args.project_id)
        if args.command == "workbook-options":
            project_path(args.output, project, "artifacts")
            snapshot = project_path(args.references, project, "artifacts", existing=True)
            names, choices, _ = references(json.loads(snapshot.read_text()), args.environment, now)
            print(json.dumps({"business_units": sorted(names.values(), key=str.casefold),
                              "choices": choices}))
            return 0
        baseline = project_path(args.baseline, project, "exports", existing=True)
        if args.command == "prepare":
            workbook = project_path(args.workbook, project, "artifacts", existing=True)
            template = project_path(args.template, project, "exports", existing=True)
            snapshot = project_path(args.references, project, "artifacts", existing=True)
            candidate_path = project_path(args.candidate, project, "artifacts")
            report_path = project_path(args.report, project, "artifacts")
            if (workbook.suffix.casefold() != ".xlsx" or candidate_path == report_path
                    or candidate_path in report_path.parents or report_path in candidate_path.parents):
                raise ValueError("Use an XLSX workbook and distinct candidate and report paths.")
            candidate, report = prepare(workbook.read_bytes(), template.read_bytes(),
                                        baseline.read_bytes(), json.loads(snapshot.read_text()), args.environment, now)
            if candidate is None:
                publish_json(report_path, report)
            else:
                publish_files({candidate_path: candidate, report_path: (json.dumps(report, indent=2) + "\n").encode()})
        else:
            after = project_path(args.after, project, "exports", existing=True)
            candidate_report = project_path(args.report, project, "artifacts", existing=True)
            output = project_path(args.output, project, "artifacts")
            report = reconcile(baseline.read_bytes(), after.read_bytes(),
                               json.loads(candidate_report.read_text()), args.environment, now)
            publish_json(output, report)
        print(report["status"])
        return 2 if report["status"] == "difference" else 0
    except (KeyError, TypeError, zipfile.BadZipFile, ElementTree.ParseError, csv.Error, UnicodeError):
        print("Invalid task package, lookup evidence, or workbook structure.", file=sys.stderr)
    except OSError:
        print("Unable to read inputs or safely publish new project artifacts.", file=sys.stderr)
    except ValueError as error:
        print(error, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
