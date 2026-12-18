"""Prepare local Manage Milestones candidates and compare lookup snapshots."""

import argparse
from contextlib import contextmanager
import csv
from datetime import date, datetime
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import re
from secrets import token_hex
import stat
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo


TASK = "PJT_MANAGE_MILESTONES"
LOOKUP = "PJT_REQMT_MILESTONE"
RELEASE = "11.13.27.04.0"
PARENT_OBJECT = "FND_APP_STANDARD_LOOKUP"
CODE_OBJECT = "ORA_FND_APP_STANDARD_LOOKUP_CODE"
PARENT_CSV = PARENT_OBJECT + ".csv"
CODE_CSV = CODE_OBJECT + ".csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
PARENT_KEY = PARENT_OBJECT + ".LookupType"
PARENT_FIELDS = (
    "LookupType", "Meaning", "Description", "CreatedBy", "CreationDate",
    "LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin", "ModuleId",
    "CustomizationLevel", "RestAccessSecured",
)
BOSS_FIELDS = (
    "BossAppPackageName", "BossAppPackageVersion", "BossModuleName", "BossIdentifier",
)
PARENT_HEADER = PARENT_FIELDS + BOSS_FIELDS
CODE_FIELDS = (
    "LookupCode", "Meaning", "Description", "EnabledFlag", "StartDateActive",
    "EndDateActive", "DisplaySequence", "Tag",
)
CODE_HEADER = (PARENT_KEY,) + CODE_FIELDS[:-1] + (
    "CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin", "Tag",
)
CREATION_FIELDS = ("CreatedBy", "CreationDate")
DATE_FIELDS = ("StartDateActive", "EndDateActive")
REQUEST_FIELDS = {
    "meaning": "Meaning", "description": "Description", "enabled": "EnabledFlag",
    "start_date": "StartDateActive", "end_date": "EndDateActive",
    "display_sequence": "DisplaySequence", "tag": "Tag",
}
ROOT_NODE = "/StandardLookupType1VO/StandardLookupType1VORow"
LOOKUP_SERVICE = "oracle.apps.fnd.applcore.lookups.webservice.LookupWS"
EXPORT_DIR = Path("exports/project-execution-management/project-execution/manage-milestones")


class MilestoneError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def require(condition, code, message):
    if not condition:
        raise MilestoneError(code, message)


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def iso_date(value):
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def saved_sequence(value):
    if isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,19}", value):
        value = int(value)
    require(value is None or (type(value) is int and -(2**63) <= value < 2**63),
            "MILESTONE_LOOKUP_UNVERIFIED", "A saved Display Sequence is outside the native long format.")
    return value


def request_values(request):
    invalid = "MILESTONE_INVALID_INPUT"
    unsupported = "MILESTONE_UNSUPPORTED_INPUT"
    require(isinstance(request, dict), invalid, "Use an object for the milestone request.")
    operation = request.get("operation")
    require(operation in ("create", "update"), unsupported, "Choose create or update.")
    allowed = {"operation", "code", "lookup_type", *REQUEST_FIELDS}
    if operation == "update":
        allowed.add("clear_description")
    extra = sorted(request.keys() - allowed)
    require(not extra, unsupported, "Unsupported request fields: " + ", ".join(extra))
    require(request.get("lookup_type", LOOKUP) == LOOKUP, invalid, f"Use lookup type {LOOKUP}.")
    require(nonblank(request.get("code")), invalid, "Supply one exact milestone code.")
    values = {"LookupCode": request["code"]}
    for field, column in REQUEST_FIELDS.items():
        if field not in request:
            continue
        value = request[field]
        if field == "enabled":
            require(isinstance(value, str) or type(value) is bool, invalid,
                    "Supply Enabled as text or a Boolean.")
            if type(value) is bool:
                value = "Y" if value else "N"
        elif field == "display_sequence":
            require(value is None or type(value) in (str, int), invalid,
                    "Supply Display Sequence as text, an integer, or null.")
            if isinstance(value, str) and re.fullmatch(r"[+-]?[0-9]{1,19}", value):
                value = int(value)
        else:
            require(value is None or isinstance(value, str), invalid,
                    f"Supply {field} as text or null.")
            if column in DATE_FIELDS and value and re.fullmatch(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", value):
                value = "-".join(value.split("/"))
        values[column] = None if value == "" and field != "enabled" else value
    if operation == "create":
        values.setdefault("EnabledFlag", "Y")
        values.setdefault("Meaning", None)
    else:
        if "clear_description" in request:
            require(request["clear_description"] is True and "Description" not in values, invalid,
                    "Use clear_description=true by itself for the Description field.")
            values["Description"] = None
        require(len(values) > 1, invalid, "Supply at least one milestone field to change.")
    return operation, values


def read_snapshot(document, environment):
    unverified = "MILESTONE_LOOKUP_UNVERIFIED"
    parent_error = "MILESTONE_PARENT_UNVERIFIED"
    require(isinstance(document, dict) and nonblank(environment) and
            document.get("environment") == environment, unverified,
            "The lookup snapshot must identify the selected environment.")
    response = document.get("parent")
    require(isinstance(response, dict) and response.get("hasMore") is False, parent_error,
            "The exact parent read is incomplete.")
    items = response.get("items")
    require(isinstance(items, list) and len(items) == 1 and isinstance(items[0], dict)
            and response.get("count") == 1, parent_error, "Resolve one exact delivered parent.")
    parent = items[0]
    require(
        set(PARENT_FIELDS) <= parent.keys() and parent["LookupType"] == LOOKUP
        and parent["CustomizationLevel"] == "U" and parent["RestAccessSecured"] == "AUTH"
        and nonblank(parent["Meaning"]) and nonblank(parent["ModuleId"]), parent_error,
        "The delivered User-level lookup or required parent fields could not be verified.",
    )
    parent = {key: parent.get(key) for key in PARENT_HEADER}
    require(all(value is None or isinstance(value, (str, int)) for value in parent.values()),
            parent_error, "A parent field has an unexpected representation.")

    pages = document.get("pages")
    require(isinstance(pages, list) and pages, unverified, "Supply all code collection pages.")
    offset = 0
    code_rows = {}
    for index, page in enumerate(pages):
        require(isinstance(page, dict), unverified, "A code collection page is malformed.")
        rows = page.get("items")
        more = index < len(pages) - 1
        require(
            isinstance(rows, list) and page.get("hasMore") is more and page.get("offset") == offset
            and page.get("count") == len(rows) and (not more or rows), unverified,
            "Code collection paging is incomplete or out of order.",
        )
        for row in rows:
            require(isinstance(row, dict) and set(CODE_FIELDS + CREATION_FIELDS) <= row.keys(),
                    unverified, "A saved code row is missing fields required for preservation.")
            code = row["LookupCode"]
            require(nonblank(code) and code not in code_rows, unverified,
                    "The saved code collection contains an ambiguous identity.")
            require(
                nonblank(row["Meaning"]) and row["EnabledFlag"] in ("Y", "N")
                and all(row[field] is None or iso_date(row[field]) for field in DATE_FIELDS)
                and all(row[field] is None or isinstance(row[field], str)
                        for field in ("Description", "Tag", *CREATION_FIELDS)),
                unverified, "A saved code field has an unexpected representation.",
            )
            saved = {key: row[key] for key in CODE_FIELDS + CREATION_FIELDS}
            saved["DisplaySequence"] = saved_sequence(saved["DisplaySequence"])
            code_rows[code] = saved
        offset += len(rows)
    return parent, code_rows


def plan(operation, values, saved):
    code = values["LookupCode"]
    current = saved.get(code)
    if current is not None and all(current[field] == value for field, value in values.items()):
        return "ALREADY_MATCHES", current, current
    if operation == "create":
        require(current is None, "MILESTONE_CODE_CONFLICT",
                f"Lookup code {code!r} already exists with different intended values. "
                "Request an explicit update to change the saved milestone.")
        return "PLANNED", None, values
    require(current is not None, "MILESTONE_CODE_NOT_FOUND",
            "The exact code was absent from the complete lookup result.")
    return "PLANNED", current, {**current, **values}


def plan_bulk_create(request, saved):
    invalid = "MILESTONE_INVALID_INPUT"
    require(request.keys() <= {"operation", "lookup_type", "rows"}, "MILESTONE_UNSUPPORTED_INPUT",
            "Bulk create accepts only lookup_type and rows.")
    require(request.get("lookup_type", LOOKUP) == LOOKUP, invalid, f"Use lookup type {LOOKUP}.")
    rows = request.get("rows")
    require(isinstance(rows, list) and rows, invalid, "Supply a nonempty list of milestone rows.")
    intended = {}
    first_row_by_code = {}
    new_rows = {}
    already_matches = []
    for index, row in enumerate(rows, 1):
        require(isinstance(row, dict) and "operation" not in row, invalid,
                f"Row {index} must contain create fields without an operation.")
        try:
            _, values = request_values({"operation": "create", **row})
            values = {field: values.get(field) for field in CODE_FIELDS}
            code = values["LookupCode"]
            if code in first_row_by_code:
                raise MilestoneError(
                    "MILESTONE_CODE_CONFLICT",
                    f"Lookup code {code!r} repeats row {first_row_by_code[code]}. "
                    "Keep one intended row for this code or give the other milestone a unique code, "
                    "then retry the batch.",
                )
        except MilestoneError as error:
            raise MilestoneError(error.code, f"Row {index}: {error}") from error
        intended[code] = values
        first_row_by_code[code] = index
    for code, values in intended.items():
        try:
            state, _, _ = plan("create", values, saved)
        except MilestoneError as error:
            raise MilestoneError(error.code, f"Row {first_row_by_code[code]}: {error}") from error
        if state == "ALREADY_MATCHES":
            already_matches.append(code)
        else:
            new_rows[code] = values
    return intended, new_rows, already_matches


def compare(intended_by_code, before, after, *, bulk=False):
    old_parent, old_codes = before
    new_parent, new_codes = after
    issues = [
        {"scope": "parent", "field": field} for field in PARENT_HEADER
        if old_parent[field] != new_parent[field]
    ]
    if {k: v for k, v in old_codes.items() if k not in intended_by_code} != {
        k: v for k, v in new_codes.items() if k not in intended_by_code
    }:
        issues.append({"scope": "sibling_codes", "issue": "Saved sibling state differs."})
    for code, intended in intended_by_code.items():
        current = new_codes.get(code)
        identity = {"scope": "code", "code": code} if bulk else {"scope": "code"}
        if current is None:
            issues.append({**identity, "issue": "The intended code is missing."})
        else:
            issues.extend({**identity, "field": field} for field, value in intended.items()
                          if current[field] != value)
    return {"status": "RECONCILE" if issues else "MATCHED", "issues": issues}


def read_template(source, expected_digest, environment):
    invalid = "MILESTONE_TEMPLATE_INVALID"
    contents = source.read(1_000_001)
    require(len(contents) <= 1_000_000, invalid, "The header-only template is too large.")
    require(sha256(contents).hexdigest() == expected_digest, invalid,
            "The template differs from the completed export digest.")
    with ZipFile(BytesIO(contents)) as archive:
        require(sorted(archive.namelist()) == sorted((PARENT_CSV, CODE_CSV, METADATA)), invalid,
                "The template must contain the exact parent, code and metadata members.")
        require(sum(member.file_size for member in archive.infolist()) <= 1_000_000, invalid,
                "The expanded header-only template is too large.")
        for member, fields in ((PARENT_CSV, PARENT_HEADER), (CODE_CSV, CODE_HEADER)):
            rows = list(csv.reader(StringIO(archive.read(member).decode("utf-8-sig"), newline=""), strict=True))
            require(rows == [list(fields)], invalid, f"{member} must carry the exact header only.")
        metadata = archive.read(METADATA)
    require(b"<!DOCTYPE" not in metadata and b"<!ENTITY" not in metadata, invalid,
            "Unexpected XML declarations in native metadata.")
    document = ElementTree.fromstring(metadata)
    process = document.findall("MigrationProcessCSVMetadataVORow")
    require(document.tag == "MigrationProcessCSVMetadataVO" and len(process) == 1, invalid,
            "Expected a single native migration process.")
    process = process[0]
    expected_process = {
        "ObjectShortName": TASK, "ObjectType": "TASK", "CreatedByFlow": "TASK_CSV_SERVICE",
        "ProcessType": "EXPORT", "ProcessStatus": "COMPLETED", "ProcessRelease": RELEASE,
    }
    require(all(process.findtext(field) == value for field, value in expected_process.items())
            and process.findtext("ProcessEnv", "").casefold() == environment.casefold(),
            invalid, "Native template task, mode, terminal status, build or environment differs.")
    verify_mapping(process)
    return metadata


def verify_mapping(process):
    invalid = "MILESTONE_TEMPLATE_INVALID"
    nodes = process.findall("MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow")
    batches = process.findall("MigrationProcessBatchCSVMetadata/MigrationProcessBatchCSVMetadataVORow")
    scopes = process.findall("MigrationProcessScopeValueCSVMetadata/MigrationProcessScopeValueCSVMetadataVORow")
    require(len(nodes) == 2 and len(batches) == 1 and len(scopes) == 2, invalid,
            "Expected two native objects, one migration batch and two fixed scope attributes.")
    batch = batches[0]
    batch_name = batch.findtext("BatchName")
    require(nonblank(batch_name) and batch.findtext("ImportSequence") == "0"
            and batch.findtext("ServiceName") == LOOKUP_SERVICE,
            invalid, "The native migration batch differs from the reviewed contract.")
    mapping = (
        (PARENT_OBJECT, PARENT_HEADER, ROOT_NODE, "1",
         "string,string,string,string,dateTime,string,dateTime,string,string,string,string,string,string,string,string"),
        (CODE_OBJECT, CODE_HEADER[1:], ROOT_NODE + "/Lookup1VO/Lookup1VORow", "2",
         "string,string,string,string,date,date,long,string,dateTime,string,dateTime,string,string"),
    )
    for node, (name, fields, path, sequence, types) in zip(nodes, mapping):
        expected = {
            "BusinessObjectShortName": name, "XmlAttributeList": ",".join(fields),
            "XmlAttributeTypeList": types, "XmlNodePath": path, "NodeSequence": sequence,
            "BatchName": batch_name,
        }
        require(all(node.findtext(field) == value for field, value in expected.items()),
                invalid, "The native field mapping or parent-child order differs.")
    actual = {
        (scope.findtext("BusinessObjectShortName"), scope.findtext("ScopeValueBoAttributeId"),
         scope.findtext("ScopeValueBoAttributeValue"), scope.findtext("ScopeValueBoAttributeValueCode"))
        for scope in scopes
    }
    require(actual == {(PARENT_OBJECT, "mode", "edit", "edit"),
                          (PARENT_OBJECT, "lookupType", LOOKUP, LOOKUP)}, invalid,
            "The template does not identify the fixed lookup in edit mode.")
    objects = process.findall(
        "MigrationProcessMigrationObjectCSVMetadata/MigrationProcessMigrationObjectCSVMetadataVORow"
    )
    require(len(objects) == 1 and objects[0].findtext("BusinessObjectShortName") == PARENT_OBJECT
            and objects[0].findtext("MigrateFlag") == "Y"
            and objects[0].findtext("IncludeExternalDataFlag") == "Y", invalid,
            "The template does not identify the reviewed migration object.")


def csv_content(header, rows):
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=header)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def package_bytes(metadata, parent, intended_rows):
    parent_row = dict(parent)
    for key in ("CreationDate", "LastUpdateDate"):
        value = parent_row[key]
        if value is not None:
            try:
                iso_value = value[:-1] + "+00:00" if value.endswith("Z") else value
                parent_row[key] = datetime.fromisoformat(iso_value).strftime("%Y/%m/%d %H:%M:%S.%f")[:-3]
            except (AttributeError, ValueError) as error:
                raise MilestoneError("MILESTONE_PARENT_UNVERIFIED",
                                     f"The parent {key} could not be serialized.") from error
    code_rows = []
    for intended in intended_rows:
        code_row = {field: intended.get(field) for field in CODE_FIELDS}
        for field in DATE_FIELDS:
            value = code_row[field]
            if value and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                code_row[field] = "/".join(value.split("-"))
        code_row[PARENT_KEY] = LOOKUP
        code_rows.append(code_row)
    code_csv = csv_content(CODE_HEADER, code_rows)
    require(len(code_csv) <= 10_000_000, "MILESTONE_INVALID_INPUT",
            "The lookup code CSV exceeds the FSM 10 MB file limit.")
    output = BytesIO()
    members = (
        (PARENT_CSV, csv_content(PARENT_HEADER, [parent_row])),
        (CODE_CSV, code_csv),
        (METADATA, metadata),
    )
    with ZipFile(output, "w") as archive:
        for name, content in members:
            archive.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
    return output.getvalue()


@contextmanager
def directory_handle(anchor, parts):
    directory = os.dup(anchor)
    try:
        for part in parts:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        yield directory
    finally:
        os.close(directory)


class ProjectArtifacts:
    """Read and publish files relative to the opened project directory."""

    def __init__(self, root, directory):
        self.root = root
        self.directory = directory

    def relative_path(self, value, *, output=False):
        path = Path(value).absolute()
        require(".." not in path.parts and path.is_relative_to(self.root),
                "MILESTONE_ARTIFACT_PATH", "Keep the artifact in the selected project directory.")
        relative = path.relative_to(self.root)
        require(relative.parts and (not output or EXPORT_DIR in relative.parents),
                "MILESTONE_ARTIFACT_PATH", "Use an existing project file or a new task export file.")
        return relative

    @contextmanager
    def open_input(self, value):
        path = self.relative_path(value)
        with directory_handle(self.directory, path.parent.parts) as directory:
            descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                                 dir_fd=directory)
            with os.fdopen(descriptor, "rb") as source:
                info = os.fstat(source.fileno())
                require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                        "MILESTONE_ARTIFACT_PATH", "Use a regular project file with a single link.")
                yield source

    def read_json(self, value):
        with self.open_input(value) as source:
            return json.load(source)

    def publish_archive(self, value, contents):
        path = self.relative_path(value, output=True)
        with directory_handle(self.directory, path.parent.parts) as directory:
            temporary = f".milestones-{token_hex(16)}.tmp"
            descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                 0o600, dir_fd=directory)
            try:
                with os.fdopen(descriptor, "wb") as destination:
                    destination.write(contents)
                os.link(temporary, path.name, src_dir_fd=directory, dst_dir_fd=directory,
                        follow_symlinks=False)
            finally:
                os.unlink(temporary, dir_fd=directory)
        return self.root / path


@contextmanager
def project_artifacts(value):
    root = Path(value).absolute()
    require(root != root.parent and ".." not in root.parts,
            "MILESTONE_ARTIFACT_PATH", "Select the canonical path of the active project directory.")
    require(hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")
            and {os.open, os.link, os.unlink} <= os.supports_dir_fd
            and os.link in os.supports_follow_symlinks,
            "MILESTONE_ARTIFACT_PATH", "Secure milestone artifact I/O is unavailable on this platform.")
    anchor = os.open(root.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with directory_handle(anchor, root.parts[1:]) as directory:
            yield ProjectArtifacts(root, directory)
    finally:
        os.close(anchor)


def recheck_saved_state(baseline, fresh, operation, approved_rows):
    before_parent, before_codes = baseline
    fresh_parent, fresh_codes = fresh
    changed = [f"lookup type {field}" for field in PARENT_HEADER
               if before_parent[field] != fresh_parent[field]]
    for index, (code, intended) in enumerate(approved_rows.items(), start=1):
        label = f"row {index} milestone code" if operation == "bulk_create" else "milestone code"
        before_code = before_codes.get(code)
        fresh_code = fresh_codes.get(code)
        if before_code is None:
            if fresh_code is not None:
                changed.append(f"{label} is no longer absent")
        elif fresh_code is None:
            changed.append(f"{label} is no longer present")
        else:
            expected = before_code if operation == "update" else intended
            changed.extend(f"{label} {field}" for field, value in expected.items()
                           if fresh_code[field] != value)
    require(not changed, "MILESTONE_BASELINE_CHANGED",
            "Saved state differs from the approved baseline. Changes: " + ", ".join(changed) + ".")


def command(args, artifacts):
    request = artifacts.read_json(args.request)
    recheck = args.action == "recheck-submission"
    bulk = isinstance(request, dict) and request.get("operation") == "bulk_create"
    operation, values = ("bulk_create", None) if bulk else request_values(request)
    with artifacts.open_input(args.baseline) as source:
        baseline_identity = os.fstat(source.fileno())
        baseline = read_snapshot(json.load(source), args.environment)
    result = {"task": TASK, "lookup_type": LOOKUP, "environment": args.environment}
    if bulk:
        approved_rows, new_rows, already_matches = plan_bulk_create(request, baseline[1])
        state = "PLANNED" if new_rows else "ALREADY_MATCHES"
        result.update(operation=operation, codes=list(approved_rows), status=state,
                      already_matches=already_matches)
        if not recheck:
            result["planned"] = list(new_rows.values())
    else:
        state, current, intended = plan(operation, values, baseline[1])
        code = values["LookupCode"]
        new_rows = {code: intended}
        approved_rows = new_rows
        result.update(operation=operation, code=code, status=state)
    if args.action == "verify":
        after = read_snapshot(artifacts.read_json(args.after), args.environment)
        return {**result, **compare(new_rows, baseline, after, bulk=bulk)}
    if not bulk and not recheck:
        result.update(before=current, planned=intended)
    if args.action == "check" or recheck:
        require(state == "PLANNED", "MILESTONE_CANDIDATE_INVALID",
                "Matching saved rows do not require a load candidate.")
    if recheck:
        with artifacts.open_input(args.fresh) as source:
            require(not os.path.samestat(os.fstat(source.fileno()), baseline_identity),
                    "MILESTONE_LOOKUP_UNVERIFIED",
                    "Provide separately acquired lookup evidence for the submission recheck.")
            fresh = read_snapshot(json.load(source), args.environment)
        recheck_saved_state(baseline, fresh, operation, approved_rows)
    if args.action in ("prepare", "check", "recheck-submission") and state == "PLANNED":
        try:
            with artifacts.open_input(args.template) as source:
                metadata = read_template(source, args.template_sha256, args.environment)
        except (BadZipFile, ElementTree.ParseError, UnicodeError, csv.Error) as error:
            raise MilestoneError("MILESTONE_TEMPLATE_INVALID", "The native template is malformed.") from error
        payload = package_bytes(metadata, baseline[0], new_rows.values())
        digest = sha256(payload).hexdigest()
        if args.action != "prepare":
            with artifacts.open_input(args.archive) as source:
                require(digest == args.archive_sha256 and source.read(len(payload) + 1) == payload,
                        "MILESTONE_CANDIDATE_INVALID",
                        "The final archive differs from the planned row or Data Loader digest.")
            return {**result, "status": "RECHECKED" if recheck else "CHECKED",
                    "archive": str(artifacts.root / artifacts.relative_path(args.archive)), "sha256": digest}
        output = artifacts.publish_archive(args.output, payload)
        result.update(status="PREPARED", archive=str(output), sha256=digest)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--environment", required=True)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("preview", "prepare", "check", "recheck-submission", "verify"):
        action = actions.add_parser(name)
        action.add_argument("--request", required=True)
        action.add_argument("--baseline", required=True)
    for name in ("prepare", "check", "recheck-submission"):
        actions.choices[name].add_argument("--template", required=True)
        actions.choices[name].add_argument("--template-sha256", required=True)
    actions.choices["prepare"].add_argument("--output", required=True)
    for name in ("check", "recheck-submission"):
        actions.choices[name].add_argument("--archive", required=True)
        actions.choices[name].add_argument("--archive-sha256", required=True)
    actions.choices["recheck-submission"].add_argument("--fresh", required=True)
    actions.choices["verify"].add_argument("--after", required=True)
    args = parser.parse_args()
    try:
        with project_artifacts(args.project_root) as artifacts:
            result = command(args, artifacts)
    except MilestoneError as error:
        result = {"status": "BLOCKED", "code": error.code, "message": str(error)}
    except (json.JSONDecodeError, UnicodeError):
        result = {"status": "BLOCKED", "code": "MILESTONE_INVALID_INPUT",
                  "message": "A request or lookup evidence file contains invalid JSON."}
    except OSError:
        result = {"status": "BLOCKED", "code": "MILESTONE_ARTIFACT_PATH",
                  "message": "An artifact could not be read or a new candidate could not be written."}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result["status"] in ("BLOCKED", "RECONCILE"))


if __name__ == "__main__":
    raise SystemExit(main())
