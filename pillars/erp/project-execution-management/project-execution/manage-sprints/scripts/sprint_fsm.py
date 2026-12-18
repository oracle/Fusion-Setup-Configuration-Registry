"""Prepare or verify a Manage Sprints FSM archive locally."""

import argparse
import csv
import json
import os
import re
import stat
from contextlib import contextmanager
from datetime import date
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile


PARENT = "PT_PROJECT_SPRINT.csv"
TRANSLATION = "PT_PROJECT_SPRINT_TRANSLATION.csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
PARENT_HEADER = ["SprintName", "EndDate", "SprintDesc", "StartDate"]
TRANSLATION_HEADER = [
    "PT_PROJECT_SPRINT.SprintName", "Language", "SourceLang", "SprintDesc", "SprintName",
]
NAME = "SprintName"
ID = "SprintId"
START = "StartDate"
END = "EndDate"
DESCRIPTION = "Description"
EDITABLE_FIELDS = {START, END, DESCRIPTION}
SAVED_FIELDS = EDITABLE_FIELDS | {NAME, ID}


def project_path(value, supplied_root, project_root, directory):
    path = value.absolute()
    if ".." not in path.parts and path.is_relative_to(supplied_root):
        path = project_root / path.relative_to(supplied_root)
    if ".." in path.parts or (project_root / directory) not in path.parents:
        raise ValueError(f"Path must be inside the selected project's {directory} directory.")
    return path


@contextmanager
def open_project_file(path, *, create=False):
    """Open a file through directory handles without following symlinks."""
    if not (hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")
            and os.open in os.supports_dir_fd):
        raise ValueError("Secure Manage Sprints artifact I/O is unavailable on this platform.")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent = os.open(path.anchor, directory_flags)
    try:
        for part in path.parent.parts[1:]:
            child = os.open(part, directory_flags, dir_fd=parent)
            os.close(parent)
            parent = child
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL if create else os.O_RDONLY | os.O_NONBLOCK
        descriptor = os.open(path.name, flags | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        with os.fdopen(descriptor, "wb" if create else "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Manage Sprints artifacts must be regular single-link files.")
            yield stream
    finally:
        os.close(parent)


def validate_fields(record, *, saved=False):
    for field, value in record.items():
        if field == ID and not re.fullmatch(r"[1-9][0-9]{0,17}", str(value)):
            raise ValueError("SprintId must be a positive decimal ID of up to 18 digits.")
        if field == NAME and (not isinstance(value, str) or not value.strip() or len(value) > 30):
            raise ValueError("SprintName must be nonblank text of up to 30 characters.")
        if field in (START, END):
            if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                raise ValueError(f"{field} must be a calendar date in YYYY-MM-DD format.")
            try:
                date.fromisoformat(value)
            except ValueError as error:
                raise ValueError(f"{field} must be a real calendar date.") from error
        if field == DESCRIPTION and not (saved and value is None):
            if not isinstance(value, str):
                raise ValueError("Supplied Description must be text.")
            if not saved and value and not value.strip():
                raise ValueError("Supplied Description cannot contain only whitespace.")


def validate_saved_sprint(saved):
    if not isinstance(saved, dict) or saved.keys() != SAVED_FIELDS:
        raise ValueError("A saved sprint requires the independently read SprintId, SprintName, dates and nullable Description.")
    validate_fields(saved, saved=True)


def matches_saved(saved, proposed):
    return all(
        saved[field] == value or (field == DESCRIPTION and value == "" and saved[field] is None)
        for field, value in proposed.items()
    )


def effective_row(request, *, bulk=False):
    if not isinstance(request, dict) or not isinstance(request.get("sprint"), dict):
        raise ValueError("The request must contain an operation and one sprint object.")
    operation = request.get("operation")
    sprint = request["sprint"]
    allows_equal_dates = False
    already_matches = False
    if operation == "create":
        if request.keys() - {"operation", "sprint", "savedSprint"} or sprint.keys() - (EDITABLE_FIELDS | {NAME}):
            raise ValueError("Create accepts SprintName, StartDate, EndDate and optional Description.")
        missing = {NAME, START, END} - sprint.keys()
        if missing:
            raise ValueError(f"Create requires {', '.join(sorted(missing))}.")
        validate_fields(sprint)
        effective = sprint
        if "savedSprint" in request:
            saved = request["savedSprint"]
            validate_saved_sprint(saved)
            if sprint[NAME] != saved[NAME]:
                raise ValueError("The supplied SprintName must match the independently read sprint exactly.")
            already_matches = not bulk and matches_saved(saved, sprint)
            effective = saved | sprint
    elif operation == "update":
        selectors = {NAME, ID}
        saved = request.get("savedSprint")
        if set(request) != {"operation", "sprint", "savedSprint"}:
            raise ValueError("Update requires the independently read SprintId, SprintName, dates and nullable Description.")
        if sprint.keys() - SAVED_FIELDS or not selectors.intersection(sprint) or not EDITABLE_FIELDS.intersection(sprint):
            raise ValueError("Update requires a current SprintId or SprintName and at least one date or Description change.")
        validate_saved_sprint(saved)
        validate_fields(sprint)
        for key in selectors.intersection(sprint):
            if str(sprint[key]) != str(saved[key]):
                raise ValueError(f"The supplied {key} must match the independently read sprint.")
        changes = {key: sprint[key] for key in EDITABLE_FIELDS.intersection(sprint)}
        allows_equal_dates = changes.keys() == {DESCRIPTION}
        already_matches = matches_saved(saved, changes)
        effective = saved | changes
    else:
        raise ValueError("Select create or update.")

    if effective[START] > effective[END] or (effective[START] == effective[END] and not allows_equal_dates):
        raise ValueError("Start Date must be before End Date.")
    if already_matches:
        raise ValueError("The saved sprint already matches the requested fields.")
    return [
        effective[NAME],
        effective[END].replace("-", "/"),
        effective.get(DESCRIPTION) or "",
        effective[START].replace("-", "/"),
    ]


def effective_rows(request):
    if not isinstance(request, dict) or "sprints" not in request:
        return [effective_row(request)]
    if request.keys() - {"operation", "sprints", "savedSprints"} or request.get("operation") != "create":
        raise ValueError("Use sprints only for create, without sprint or savedSprint.")
    sprints = request["sprints"]
    if not isinstance(sprints, list) or not sprints:
        raise ValueError("sprints must be a non-empty list of create records.")

    saved_sprints = request.get("savedSprints", [])
    if not isinstance(saved_sprints, list):
        raise ValueError("savedSprints must be a list of verified saved sprints.")
    saved_by_name = {}
    saved_ids = set()
    for saved in saved_sprints:
        validate_saved_sprint(saved)
        sprint_id = str(saved[ID])
        if saved[NAME] in saved_by_name or sprint_id in saved_ids:
            raise ValueError("savedSprints must contain unique names and Sprint IDs.")
        saved_by_name[saved[NAME]] = saved
        saved_ids.add(sprint_id)

    rows = []
    row_by_name = {}
    for index, sprint in enumerate(sprints, 1):
        try:
            row_request = {"operation": "create", "sprint": sprint}
            if isinstance(sprint, dict) and isinstance(sprint.get(NAME), str):
                saved = saved_by_name.pop(sprint[NAME], None)
                if saved is not None:
                    row_request["savedSprint"] = saved
            row = effective_row(row_request, bulk=True)
        except ValueError as error:
            raise ValueError(f"Sprint row {index}: {error}") from error
        name_key = sprint[NAME].strip().casefold()
        if name_key in row_by_name:
            raise ValueError(f"Sprint row {index} duplicates the name in row {row_by_name[name_key]}.")
        row_by_name[name_key] = index
        rows.append(row)
    if saved_by_name:
        raise ValueError("Every savedSprints entry must match a requested SprintName exactly.")
    return rows


def archive_members(archive):
    members = {}
    for entry in archive.infolist():
        name = PurePosixPath(entry.filename).name
        parts = entry.filename.split("/")
        kind = stat.S_IFMT(entry.external_attr >> 16)
        if (
            name not in {PARENT, TRANSLATION, METADATA}
            or name in members
            or any(part in {"", ".", ".."} or "\\" in part or ":" in part for part in parts)
            or kind not in {0, stat.S_IFREG}
        ):
            raise ValueError("Expected unique, path-safe, regular Manage Sprints archive members.")
        members[name] = entry
    if members.keys() != {PARENT, TRANSLATION, METADATA}:
        raise ValueError("The archive is missing a native Manage Sprints member.")
    return members


def csv_rows(contents):
    return list(csv.reader(StringIO(contents.decode("utf-8"), newline=""), strict=True))


def check_template(template, members, environment):
    if csv_rows(template.read(members[PARENT])) != [PARENT_HEADER]:
        raise ValueError("The template must contain only the native parent header.")
    if csv_rows(template.read(members[TRANSLATION])) != [TRANSLATION_HEADER]:
        raise ValueError("The template must contain only the native translation header.")
    metadata = ElementTree.fromstring(template.read(members[METADATA]))
    migration = metadata.findall("./MigrationProcessCSVMetadataVORow")
    if len(migration) != 1 or any(
        migration[0].findtext(field, "").casefold() != value.casefold()
        for field, value in {
            "ObjectShortName": "PJT_MANAGE_SPRINTS",
            "ObjectType": "TASK",
            "ProcessType": "EXPORT",
            "ProcessStatus": "COMPLETED",
            "ProcessEnv": environment,
        }.items()
    ):
        raise ValueError("Expected completed Manage Sprints template metadata for the selected environment.")


def build_archive(template, members, rows):
    parent = StringIO(newline="")
    csv.writer(parent, quoting=csv.QUOTE_ALL, lineterminator="\n").writerows([PARENT_HEADER, *rows])
    output = BytesIO()
    with ZipFile(output, "w") as prepared:
        for name, entry in members.items():
            contents = parent.getvalue().encode("utf-8") if name == PARENT else template.read(entry)
            prepared.writestr(entry, contents)
    return output.getvalue()


def check_archive(contents, template, members, rows, expected_digest):
    if sha256(contents).hexdigest() != expected_digest:
        raise ValueError("Final archive SHA-256 does not match verified Data Loader preflight.")
    with ZipFile(BytesIO(contents)) as archive:
        final_members = archive_members(archive)
        template_paths = [entry.filename for entry in members.values()]
        if [entry.filename for entry in final_members.values()] != template_paths:
            raise ValueError("Final archive member paths or order differ from the verified template.")
        for name in (TRANSLATION, METADATA):
            if archive.read(final_members[name]) != template.read(members[name]):
                raise ValueError(f"{name} differs from the verified template.")
        if csv_rows(archive.read(final_members[PARENT])) != [PARENT_HEADER, *rows]:
            raise ValueError("The final parent CSV differs from the effective sprint request.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "verify"])
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--sha256", help="Verified Data Loader digest required for verify.")
    args = parser.parse_args()
    if not args.environment.strip():
        parser.error("--environment must identify the selected Fusion environment.")
    if args.action == "verify" and not re.fullmatch(r"[0-9a-f]{64}", args.sha256 or ""):
        parser.error("verify requires the verified Data Loader digest as --sha256.")
    try:
        supplied_root = args.project_root.absolute()
        root = supplied_root.resolve(strict=True)
        template_path = project_path(args.template, supplied_root, root, "exports")
        request_path = project_path(args.request, supplied_root, root, "artifacts")
        archive_path = project_path(args.archive, supplied_root, root, "artifacts")
        with open_project_file(request_path) as request_file:
            request = json.loads(request_file.read().decode("utf-8"))
        rows = effective_rows(request)
        with open_project_file(template_path) as template_file, ZipFile(template_file) as template:
            members = archive_members(template)
            check_template(template, members, args.environment)
            if args.action == "prepare":
                contents = build_archive(template, members, rows)
                with open_project_file(archive_path, create=True) as output:
                    output.write(contents)
            else:
                with open_project_file(archive_path) as prepared:
                    contents = prepared.read()
                check_archive(contents, template, members, rows, args.sha256)
    except (OSError, ValueError, BadZipFile, ElementTree.ParseError, csv.Error, RuntimeError) as error:
        parser.exit(1, f"Manage Sprints archive check failed: {error}\n")
    print(json.dumps({
        "action": args.action,
        "operation": request["operation"],
        "archiveSha256": sha256(contents).hexdigest(),
    }))


if __name__ == "__main__":
    main()
