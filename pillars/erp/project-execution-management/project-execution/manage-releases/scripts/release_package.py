"""Prepare FSM candidates and verify release changes using local exports."""

import argparse
from collections import Counter
from contextlib import contextmanager
import csv
from dataclasses import asdict, dataclass, replace
from difflib import SequenceMatcher
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile


TASK_CODE = "PJT_MANAGE_RELEASES"
BASE = "PJT_PROJECT_RELEASE.csv"
TRANSLATIONS = "PJT_PROJECT_RELEASE_TRANSLATION.csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
HEADERS = {
    BASE: ("ReleaseName", "ReleaseDesc", "ReleaseNum"),
    TRANSLATIONS: ("PJT_PROJECT_RELEASE.ReleaseName", "Language", "ReleaseDesc", "ReleaseName", "SourceLang"),
}
MEMBERS = (*HEADERS, METADATA)
MEMBER_LIMIT = 10 * 1024 * 1024
ARCHIVE_LIMIT = 32 * 1024 * 1024
NAME_LIMIT = 50
NUMBER_LIMIT = 30
DESCRIPTION_LIMIT = 1000


@dataclass(frozen=True)
class Release:
    name: str
    description: str
    number: str


@dataclass(frozen=True)
class Translation:
    parent: str
    language: str
    description: str
    name: str
    source_language: str


@dataclass(frozen=True)
class Snapshot:
    members: dict[str, bytes]
    releases: list[Release]
    translations: list[Translation]
    sha256: str
    process_environment: str


def project_path(path, project_root, directory):
    path = path.absolute()
    if ".." in path.parts or (project_root / directory) not in path.parents:
        raise ValueError(f"Path must be inside the selected project's {directory} directory.")
    return path


@contextmanager
def open_project_file(path, *, create=False):
    """Open a project file without following links in the path."""
    if not (hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")
            and os.open in os.supports_dir_fd):
        raise ValueError("Secure Manage Releases artifact I/O is unavailable on this platform.")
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
                raise ValueError("Manage Releases files must be regular single-link files.")
            yield stream
    finally:
        os.close(parent)


def read_request_object(path):
    with open_project_file(path) as source:
        return json.loads(source.read().decode("utf-8"))


def validate_text(field, value, limit=None, *, optional=False):
    if not isinstance(value, str) or "\0" in value:
        raise ValueError(f"{field} must be text.")
    if not optional and not value.strip():
        raise ValueError(f"Enter a {field}.")
    if limit is not None and len(value) > limit:
        raise ValueError(f"{field} has {len(value)} characters. The maximum is {limit}.")
    return value


def number_key(number):
    return number.strip().upper()


def names_conflict(left, right):
    left_trimmed = left.strip()
    right_trimmed = right.strip()
    return left_trimmed == right_trimmed or (
        left_trimmed.casefold() == right_trimmed.casefold() and left.casefold() != right.casefold()
    )


def read_request(path, *, for_readback=False):
    request = read_request_object(path)
    if isinstance(request, list):
        raise ValueError("Use a create-batch request with a releases list for multiple new releases. Submit updates separately.")
    if isinstance(request, dict) and request.get("operation") == "create-batch":
        if request.keys() != {"operation", "releases"} or not isinstance(request["releases"], list) or not request["releases"]:
            raise ValueError("A create-batch request requires a nonempty releases list and accepts only new releases.")
        return {
            "operation": "create-batch",
            "releases": read_batch_rows(request["releases"], for_readback=for_readback),
        }
    return read_single_request(request, for_readback=for_readback)


def read_single_request(request, *, for_readback=False):
    if not isinstance(request, dict) or request.get("operation") not in ("create", "update"):
        raise ValueError("Select a release create or update operation.")
    operation = request["operation"]
    fields = {
        "create": {"operation", "number", "name", "description"},
        "update": {"operation", "current_name", "current_number", "number", "description"},
    }
    if operation == "update" and "name" in request:
        raise ValueError("FSM matches by saved Name. Use the assisted rename workflow to change it.")
    if request.keys() - fields[operation]:
        raise ValueError("Use only the supported fields for the selected release operation.")

    if operation == "create":
        validate_text("release Name", request.get("name", ""), None if for_readback else NAME_LIMIT)
        request.setdefault("number", "")
        request.setdefault("description", "")
    else:
        if "current_name" not in request and "current_number" not in request:
            raise ValueError("Is the current release identifier its saved Name or its saved Number?")
        if "number" not in request and "description" not in request:
            raise ValueError("Specify the new Number, new Description or explicit Description clear.")
        if "current_name" in request:
            validate_text("current release Name", request["current_name"], NAME_LIMIT)

    for field, label, limit in (
        ("number", "release Number", None if for_readback else NUMBER_LIMIT),
        ("current_number", "current release Number", NUMBER_LIMIT),
    ):
        if field in request:
            value = request[field]
            request[field] = validate_text(label, number_key(value) if isinstance(value, str) else value, limit)
    if "description" in request:
        validate_text("Description", request["description"], None if for_readback else DESCRIPTION_LIMIT, optional=True)
    return request


def read_batch_rows(rows, *, for_readback=False):
    seen_names = {}
    seen_numbers = {}
    releases = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or row.keys() - {"name", "number", "description"}:
            raise ValueError(f"Batch row {index}: enter Name, Number and optional Description for a new release. Submit updates separately.")
        try:
            release = read_single_request({"operation": "create", **row}, for_readback=for_readback)
        except ValueError as error:
            raise ValueError(f"Batch row {index}: {error}") from error
        name = release["name"]
        key = name if for_readback else name.strip().casefold()
        number = release["number"]
        matches = seen_names.setdefault(key, [])
        conflict = next((row for row, saved in matches if for_readback or names_conflict(name, saved)), None)
        if conflict is not None:
            raise ValueError(
                f"Batch row {index}: release Name conflicts with batch row {conflict}. "
                "Use distinct Names. For a case-only difference, keep surrounding spaces identical."
            )
        if number in seen_numbers:
            raise ValueError(f"Batch row {index}: release Number conflicts with batch row {seen_numbers[number]}.")
        matches.append((index, name))
        seen_numbers[number] = index
        releases.append(release)
    return releases


def read_rename_request(path):
    request = read_request_object(path)
    if not isinstance(request, dict) or request.get("operation") != "rename":
        raise ValueError("Select the assisted release rename operation.")
    if request.keys() - {"operation", "current_name", "current_number", "new_name"}:
        raise ValueError("An assisted rename accepts current release selectors and a new Name only.")
    validate_text("new release Name", request.get("new_name", ""), NAME_LIMIT)
    if "current_name" not in request and "current_number" not in request:
        raise ValueError("Is the current release identifier its saved Name or its saved Number?")
    if "current_name" in request:
        validate_text("current release Name", request["current_name"], NAME_LIMIT)
    if "current_number" in request:
        number = request["current_number"]
        request["current_number"] = validate_text("current release Number", number_key(number) if isinstance(number, str) else number, NUMBER_LIMIT)
    return request


def read_rows(data, member):
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if tuple(next(reader, ())) != HEADERS[member]:
        raise ValueError(f"Unexpected header in {member}.")
    fields = ((NAME_LIMIT, False), (DESCRIPTION_LIMIT, True), (NUMBER_LIMIT, False))
    if member == TRANSLATIONS:
        fields = ((NAME_LIMIT, False), (4, False), (DESCRIPTION_LIMIT, True), (NAME_LIMIT, False), (4, False))
    rows = []
    for index, row in enumerate(reader, start=2):
        if len(row) != len(fields):
            raise ValueError(f"Unexpected column count in {member}, record {index}.")
        for column, value, (limit, optional) in zip(HEADERS[member], row, fields):
            validate_text(f"{column} in {member}, record {index}", value, limit, optional=optional)
        rows.append(row)
    return rows


def validate_metadata(data, environment):
    xml = data.decode("utf-8-sig")
    if "<!DOCTYPE" in xml or "<!ENTITY" in xml:
        raise ValueError("The FSM metadata contains a document type or entity declaration.")
    root = ElementTree.fromstring(xml)
    processes = root.findall("./MigrationProcessCSVMetadataVORow")
    if root.tag != "MigrationProcessCSVMetadataVO" or len(processes) != 1:
        raise ValueError("Expected one FSM task process row in the metadata.")
    process, = processes
    expected = {"ObjectType": "TASK", "ObjectShortName": TASK_CODE, "ProcessType": "EXPORT", "ProcessStatus": "COMPLETED"}
    for field, value in expected.items():
        if process.findtext(field) != value:
            raise ValueError(f"Unexpected FSM metadata {field} for {TASK_CODE}.")
    process_environment = (process.findtext("ProcessEnv") or "").strip()
    if not process_environment:
        raise ValueError("The FSM metadata has no ProcessEnv.")
    if environment is not None and process_environment.casefold() != environment.casefold():
        raise ValueError("The FSM metadata environment does not match the verified native export.")

    definitions = process.findall("./MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow")
    attributes = {
        f"{definition.findtext('BusinessObjectShortName')}.csv": (definition.findtext("XmlAttributeList") or "").split(",")
        for definition in definitions
    }
    if len(definitions) != len(HEADERS) or attributes.keys() != HEADERS.keys():
        raise ValueError("The FSM metadata must define the two Project Release CSV members.")
    for member, columns in HEADERS.items():
        native_attributes = [column for column in columns if "." not in column]
        if sorted(attributes[member]) != sorted(native_attributes):
            raise ValueError(f"Unexpected FSM metadata attribute list for {member}.")
    return process_environment


def read_package(path, environment, sha256=None):
    with open_project_file(path) as source:
        data = source.read(ARCHIVE_LIMIT + 1)
    if len(data) > ARCHIVE_LIMIT:
        raise ValueError("The release ZIP exceeds the archive size limit.")
    digest = hashlib.sha256(data).hexdigest()
    if sha256 is not None and digest != sha256.lower():
        raise ValueError("The release ZIP does not match the retained SHA-256.")

    with ZipFile(io.BytesIO(data)) as archive:
        if len(archive.infolist()) != len(MEMBERS) or set(archive.namelist()) != set(MEMBERS):
            raise ValueError("Include both native CSV members and ASM_SETUP_CSV_METADATA.xml at the ZIP root exactly once.")
        members = {}
        for info in archive.infolist():
            file_type = stat.S_IFMT(info.external_attr >> 16)
            if file_type not in (0, stat.S_IFREG) or info.file_size > MEMBER_LIMIT:
                raise ValueError(f"Unsupported member type or size for {info.filename}.")
            members[info.filename] = archive.read(info)

    process_environment = validate_metadata(members[METADATA], environment)
    releases = [Release(*row) for row in read_rows(members[BASE], BASE)]
    translations = [Translation(*row) for row in read_rows(members[TRANSLATIONS], TRANSLATIONS)]
    names = Counter(row.name for row in releases)
    translated = set()
    for index, row in enumerate(translations, start=2):
        key = (row.parent, row.language)
        if names[row.parent] != 1 or key in translated:
            raise ValueError(f"Unresolved parent or duplicate language in {TRANSLATIONS}, record {index}.")
        translated.add(key)
    return Snapshot(members, releases, translations, digest, process_environment)


def find_saved_release(request, baseline):
    matches = [
        row for row in baseline.releases
        if request.get("current_name", row.name) == row.name
        and request.get("current_number", number_key(row.number)) == number_key(row.number)
    ]
    if len(matches) == 1:
        return matches[0]
    if matches:
        raise ValueError(
            "More than one saved release matches the supplied selection. "
            "Enter the exact saved Name and Number together. "
            "If both still match multiple releases, review the duplicate saved releases before continuing."
        )

    current_name = request.get("current_name")
    current_number = request.get("current_number")
    missing_name = current_name is not None and not any(row.name == current_name for row in baseline.releases)
    missing_number = current_number is not None and not any(
        number_key(row.number) == current_number for row in baseline.releases
    )
    if missing_name and missing_number:
        raise ValueError(
            "Neither the supplied Name nor the supplied Number matches a saved release. "
            "Check the saved Name with exact case and spacing. Verify the saved Number."
        )
    if missing_name:
        raise ValueError("No saved release matches the supplied Name. Check the saved Name with exact case and spacing.")
    if missing_number:
        raise ValueError("No saved release matches the supplied Number. Check the saved Number.")
    raise ValueError(
        "The supplied Name and Number match different saved releases. "
        "Enter the saved Name and Number for the same release."
    )


def suggest_update(request, baseline):
    if request["operation"] != "update":
        raise ValueError("Release suggestions are available for updates.")

    try:
        saved = find_saved_release(request, baseline)
    except ValueError as error:
        reason = str(error)
    else:
        return {"status": "exact_match", "name": saved.name, "number": saved.number}

    name = request.get("current_name", "").strip().casefold()
    number = request.get("current_number")
    ranked = []
    if name and number is None:
        ranked = sorted({(row.name, row.number) for row in baseline.releases
                         if row.name.strip().casefold() == name})
    if not ranked:
        candidates = {}
        for row in baseline.releases:
            similarity = SequenceMatcher(None, name, row.name.strip().casefold()).ratio() if name else 0
            number_match = number == number_key(row.number)
            if number_match or similarity >= 0.72:
                candidates[row.name, row.number] = (number_match or similarity == 1, similarity)
        ranked = sorted(candidates, key=lambda pair: (-candidates[pair][0], -candidates[pair][1], pair))
    return {
        "status": "confirmation_required" if ranked else "no_suggestions",
        "reason": reason,
        "candidates": [{"name": name, "number": number} for name, number in ranked[:5]],
        "candidate_count": len(ranked),
        "baseline_sha256": baseline.sha256,
    }


def plan_change(request, baseline, *, exact_names=False):
    previous = None
    if request["operation"] == "create":
        desired = Release(request["name"], request["description"], request["number"])
    else:
        previous = find_saved_release(request, baseline)
        desired = Release(previous.name, request.get("description", previous.description), request.get("number", previous.number))

    # Readback of previously submitted batches still uses the exact saved Names.
    name_matches = [
        row for row in baseline.releases
        if row is not previous and (row.name == desired.name if exact_names else names_conflict(row.name, desired.name))
    ]
    number_matches = [
        row for row in baseline.releases
        if row is not previous and number_key(row.number) == number_key(desired.number)
    ]
    if previous is None and name_matches == number_matches == [desired]:
        return desired, desired, {}
    translated_match = False
    if previous is None:
        if exact_names:
            translated_match = any(row.name == desired.name for row in baseline.translations)
        else:
            # A translation that repeats its parent Name is covered by the base-row check.
            translated_match = any(
                row.name != row.parent and row.name.strip().casefold() == desired.name.strip().casefold()
                for row in baseline.translations
            )
    if name_matches or translated_match or number_matches:
        if previous is not None and any(row.name != previous.name for row in name_matches):
            raise ValueError(
                "Release Name conflicts with an existing release whose surrounding spaces differ. "
                "Have the setup owner resolve the saved Name conflict before updating through FSM."
            )
        conflicts = (("Name", name_matches or translated_match), ("Number", number_matches))
        fields = " and ".join(label for label, conflict in conflicts if conflict)
        raise ValueError(f"Release {fields} conflicts with an existing release. Resolve it before preparing the import.")
    if previous is None:
        return previous, desired, {}

    target_translations = {row.language: row for row in baseline.translations if row.parent == previous.name}
    if previous.description == desired.description or not target_translations:
        return previous, desired, target_translations
    sources = {row.source_language for row in target_translations.values()}
    if sources - target_translations.keys():
        raise ValueError("A source-language row is missing. Review the release translations before changing the Description.")
    if len(sources) != 1:
        raise ValueError("The release uses multiple source languages. Review the release translations before changing the Description.")
    if any(row.description != previous.description for row in target_translations.values()):
        raise ValueError(
            "A localized Description differs from the base Description. "
            "Review the localized text before changing it."
        )
    expected = {
        language: Translation(row.parent, language, desired.description, row.name, row.source_language)
        for language, row in target_translations.items()
    }
    return previous, desired, expected


def plan_rename(request, baseline):
    previous = find_saved_release(request, baseline)
    if sum(number_key(row.number) == number_key(previous.number) for row in baseline.releases) != 1:
        raise ValueError("The saved release Number must be unique to verify a rename.")
    desired = replace(previous, name=request["new_name"])
    before_languages = {row.language: row for row in baseline.translations if row.parent == previous.name}
    if desired == previous:
        return previous, desired, before_languages, before_languages

    name_key = desired.name.strip().casefold()
    base_collision = any(row is not previous and row.name.strip().casefold() == name_key for row in baseline.releases)
    translation_collision = any(
        row.parent != previous.name and row.name.strip().casefold() == name_key for row in baseline.translations
    )
    if base_collision or translation_collision:
        raise ValueError("The proposed Name conflicts with another release or its translated Name.")

    expected_languages = {}
    for language, row in before_languages.items():
        source = before_languages.get(row.source_language)
        if source is None or source.source_language != source.language:
            raise ValueError("The saved release has an unresolved translation source language.")
        if row.name == previous.name and source.name != previous.name:
            raise ValueError("The saved release has ambiguous source linkage for a translated Name.")
        translated_name = desired.name if row.name == previous.name else row.name
        expected_languages[language] = replace(row, parent=desired.name, name=translated_name)
    return previous, desired, before_languages, expected_languages


def run_rename(args):
    request = read_rename_request(args.request)
    baseline = read_package(args.baseline, args.environment, args.baseline_sha256)
    previous, desired, before_languages, expected_languages = plan_rename(request, baseline)
    if previous == desired:
        if args.command == "verify-rename":
            raise ValueError("An already matching Name has no rename handoff to verify.")
        return {"status": "already_matches", "release": asdict(previous)}

    result = {
        "status": "PENDING",
        "before": asdict(previous),
        "after": asdict(desired),
        "before_language_rows": [asdict(before_languages[key]) for key in sorted(before_languages)],
        "expected_language_rows": [asdict(expected_languages[key]) for key in sorted(expected_languages)],
        "baseline_sha256": baseline.sha256,
    }
    if args.command == "verify-rename":
        after = read_package(args.after, args.environment, args.after_sha256)
        if any(row.name == previous.name for row in after.releases):
            raise ValueError("The original release Name is still present in the saved-state export.")
        verify_saved_change(after, previous, desired, expected_languages)
        result.update(status="VERIFIED", sha256=after.sha256)
    return result


def native_header(snapshot, member):
    return snapshot.members[member].splitlines(keepends=True)[0]


def write_candidate(path, baseline, releases):
    header = native_header(baseline, BASE)
    header_text = header.rstrip(b"\r\n")
    line_ending = header[len(header_text):] or b"\n"
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, quoting=csv.QUOTE_ALL, lineterminator=line_ending.decode("ascii"))
    writer.writerows((release.name, release.description, release.number) for release in releases)
    base = header_text + line_ending + stream.getvalue().encode("utf-8")
    if len(base) > MEMBER_LIMIT:
        raise ValueError(f"The planned release rows exceed the size limit for {BASE}.")
    contents = io.BytesIO()
    with ZipFile(contents, "w", compression=ZIP_DEFLATED) as candidate:
        candidate.writestr(BASE, base)
        candidate.writestr(TRANSLATIONS, native_header(baseline, TRANSLATIONS))
        candidate.writestr(METADATA, baseline.members[METADATA])
    with open_project_file(path, create=True) as destination:
        destination.write(contents.getbuffer())


def verify_saved_change(snapshot, previous, desired, expected_translations):
    matching = [row for row in snapshot.releases if row.name == desired.name]
    if matching != [desired] or sum(number_key(row.number) == number_key(desired.number) for row in snapshot.releases) != 1:
        raise ValueError("Saved-state export does not show one exact release with the requested Number and Description.")
    if previous is not None:
        observed = {row.language: row for row in snapshot.translations if row.parent == desired.name}
        if observed != expected_translations:
            raise ValueError("Saved-state export differs from the expected language rows for this release.")


def check_candidate(args, baseline, releases):
    if args.command == "prepare":
        write_candidate(args.archive, baseline, releases)
    expected_digest = None if args.command == "prepare" else args.sha256
    candidate = read_package(args.archive, args.environment, expected_digest)
    if (candidate.releases != releases
            or candidate.members[TRANSLATIONS] != native_header(baseline, TRANSLATIONS)
            or candidate.members[METADATA] != baseline.members[METADATA]):
        raise ValueError("The candidate must contain only the planned release rows in request order, the native translation header and unchanged baseline metadata.")
    return candidate.sha256


def recheck_submission(args, request, baseline):
    fresh = read_package(args.fresh, args.environment, args.fresh_sha256)
    if fresh.sha256 == baseline.sha256:
        raise ValueError("Use a fresh populated export for the submission recheck.")

    batch = request["operation"] == "create-batch"
    requests = request["releases"] if batch else [request]
    releases = []
    for index, row in enumerate(requests, start=1):
        try:
            before, approved, _ = plan_change(row, baseline)
            current, planned, _ = plan_change(row, fresh)
            if before == approved:
                raise ValueError("The approved baseline does not support an import candidate.")
            if row["operation"] == "create" and current is not None:
                raise ValueError("The release Name or Number is now in use.")
            if before != current or approved != planned:
                raise ValueError("The saved release differs from the approved baseline.")
            if before is not None:
                before_languages = {item for item in baseline.translations if item.parent == before.name}
                current_languages = {item for item in fresh.translations if item.parent == before.name}
                if before_languages != current_languages:
                    raise ValueError("The saved release language rows differ from the approved baseline.")
        except ValueError as error:
            if batch:
                raise ValueError(f"Batch row {index}: {error}") from error
            raise
        releases.append(approved)
    return {
        "status": "valid",
        "baseline_sha256": baseline.sha256,
        "fresh_sha256": fresh.sha256,
        "sha256": check_candidate(args, baseline, releases),
    }


def run_create_batch(args, requests, baseline):
    releases = []
    for index, request in enumerate(requests, start=1):
        try:
            previous, desired, _ = plan_change(request, baseline, exact_names=args.command == "verify")
        except ValueError as error:
            raise ValueError(f"Batch row {index}: {error} No import package was prepared.") from error
        if previous is not None:
            raise ValueError(f"Batch row {index}: the release already has the requested values. Remove that row and revalidate the batch before preparing an import.")
        releases.append(desired)

    if args.command == "verify":
        after = read_package(args.after, args.environment, args.after_sha256)
        rows = []
        for index, (request, desired) in enumerate(zip(requests, releases), start=1):
            # The create collision policy also distinguishes an absent row from
            # a saved row that occupies either key with different values.
            try:
                saved, _, _ = plan_change(request, after, exact_names=True)
            except ValueError as error:
                outcome = {"status": "conflict", "message": str(error)}
            else:
                outcome = {"status": "saved" if saved else "missing"}
            rows.append({"row": index, "release": asdict(desired), **outcome})
        complete = all(row["status"] == "saved" for row in rows)
        return {"status": "created" if complete else "PENDING", "rows": rows, "sha256": after.sha256}

    return {
        "status": "prepared" if args.command == "prepare" else "valid",
        "rows": [{"row": index, "release": asdict(row)} for index, row in enumerate(releases, start=1)],
        "sha256": check_candidate(args, baseline, releases),
    }


def run(args):
    if args.command == "inspect":
        package = read_package(args.archive, args.environment, args.sha256)
        if args.mode == "template" and (package.releases or package.translations):
            raise ValueError("A native template must have zero data rows in both CSV members.")
        return {
            "status": "VERIFIED",
            "base_row_count": len(package.releases),
            "translation_row_count": len(package.translations),
            "sha256": package.sha256,
            "process_environment": package.process_environment,
        }

    if args.command in ("plan-rename", "verify-rename"):
        return run_rename(args)

    # Past submissions can still be reconciled using their original requests.
    request = read_request(args.request, for_readback=args.command == "verify")
    if args.command == "validate-request":
        return {"status": "valid"}
    baseline = read_package(args.baseline, args.environment, args.baseline_sha256)
    if args.command == "suggest-update":
        return suggest_update(request, baseline)
    if args.command == "recheck-submission":
        return recheck_submission(args, request, baseline)
    if request["operation"] == "create-batch":
        return run_create_batch(args, request["releases"], baseline)
    previous, desired, expected_translations = plan_change(request, baseline)
    if previous == desired:
        if request["operation"] == "create":
            raise ValueError("A release with this Name and Number already exists. Enter a unique Name and Number.")
        if args.command != "prepare":
            raise ValueError("An already matching release has no import or readback handoff.")
        return {"status": "already_matches", "release": asdict(desired)}

    if args.command == "verify":
        after = read_package(args.after, args.environment, args.after_sha256)
        verify_saved_change(after, previous, desired, expected_translations)
        return {"status": "updated" if previous else "created", "release": asdict(desired), "sha256": after.sha256}

    return {
        "status": "prepared" if args.command == "prepare" else "valid",
        "before": asdict(previous) if previous else None,
        "after": asdict(desired),
        "languages": sorted(expected_translations),
        "sha256": check_candidate(args, baseline, [desired]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True,
                        help="Absolute root of the selected project, supplied by its workflow.")
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect")
    inspect.add_argument("--archive", type=Path, required=True)
    inspect.add_argument("--sha256", required=True)
    inspect.add_argument("--mode", choices=("template", "populated"), required=True)
    inspect.add_argument("--environment", help="Expected ProcessEnv in a previously verified native export.")
    commands.add_parser("validate-request").add_argument("--request", type=Path, required=True)
    for name in ("suggest-update", "prepare", "check-candidate", "recheck-submission", "verify", "plan-rename", "verify-rename"):
        command = commands.add_parser(name)
        command.add_argument("--environment", required=True, help="The verified baseline's native ProcessEnv.")
        command.add_argument("--baseline", type=Path, required=True)
        command.add_argument("--baseline-sha256", required=True)
        command.add_argument("--request", type=Path, required=True)
        if name in ("verify", "verify-rename"):
            command.add_argument("--after", type=Path, required=True)
            command.add_argument("--after-sha256", required=True)
        if name in ("prepare", "check-candidate", "recheck-submission"):
            command.add_argument("--archive", type=Path, required=True)
        if name in ("check-candidate", "recheck-submission"):
            command.add_argument("--sha256", required=True, help="Data Loader's verified archive SHA-256.")
        if name == "recheck-submission":
            command.add_argument("--fresh", type=Path, required=True)
            command.add_argument("--fresh-sha256", required=True)

    try:
        args = parser.parse_args()
        root = args.project_root
        if not root.is_absolute() or ".." in root.parts or root == Path(root.anchor):
            raise ValueError("Supply the absolute root of the selected project.")
        for field in ("request", "archive", "baseline", "after", "fresh"):
            path = getattr(args, field, None)
            if path is not None:
                directory = "artifacts" if field == "request" or (field == "archive" and args.command != "inspect") else "exports"
                setattr(args, field, project_path(path, root, directory))
        result = run(args)
    except (BadZipFile, csv.Error, ElementTree.ParseError, OSError, RuntimeError, ValueError) as error:
        print(json.dumps({"status": "blocked", "message": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
