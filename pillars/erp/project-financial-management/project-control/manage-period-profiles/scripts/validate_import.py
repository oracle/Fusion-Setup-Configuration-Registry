#!/usr/bin/env python3
"""Offline native period-profile checks; no network, defaults, approval or writes."""
from __future__ import annotations
import argparse
import base64
import csv
from datetime import datetime
import io
import json
from pathlib import Path
from artifact_io import PlanningEvidence, read_private_bytes, read_private_text
import re
import stat
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import zipfile

TASK = "PJO_MANAGE_PERIOD_PROFILES"
META = "ASM_SETUP_CSV_METADATA.xml"
PARENT = "PJO_PERIOD_PROFILE.csv"
DETAIL = "PJO_PERIOD_PROFILE_DETAIL.csv"
TRANSLATION = "PJO_PERIOD_PROFILE_TRANSLATION.csv"
LINK = "PJO_PERIOD_PROFILE.Name"
FIELDS = {
    PARENT: {
        "Name",
        "Description",
        "EndDate",
        "PreDefinedFlag",
        "StartDate",
        "TimePhaseCode",
    },
    DETAIL: {LINK, "FromAnchorPosition", "AnchorPeriodFlag", "NumOfPeriods"},
    TRANSLATION: {LINK, "Description", "Language", "Name", "SourceLang"},
}
MEMBERS = {META, *FIELDS}
XML_PATHS = {
    PARENT: "/PeriodProfileVO/PeriodProfileVORow",
    DETAIL: "/PeriodProfileVO/PeriodProfileVORow/PeriodProfileDetail/PeriodProfileDetailVORow",
    TRANSLATION: "/PeriodProfileVO/PeriodProfileVORow/PeriodProfileTranslation/PeriodProfileTranslationVORow",
}
LIMIT = 32 * 1024 * 1024
from calendar_lookup import resolve as resolve_calendar, CalendarLookupError


class ContractError(ValueError):
    """Messages identify fields/rows, never supplied business values."""


def require(condition, message):
    if not condition:
        raise ContractError(message)


def check_calendar_choice(choice, native_code, calendar_lookup=None, *, environment=None):
    try:
        return resolve_calendar(choice, calendar_lookup, environment=environment, native_code=native_code)
    except CalendarLookupError as exc:
        raise ContractError(str(exc)) from None


def environment_code(environment):
    require(
        isinstance(environment, str) and bool(environment.strip()),
        "ENVIRONMENT_REQUIRED",
    )
    if "://" in environment:
        parsed = urlsplit(environment)
        require(
            parsed.scheme == "https"
            and parsed.hostname
            and not parsed.username
            and not parsed.password
            and parsed.path in ("", "/")
            and not parsed.query
            and not parsed.fragment,
            "ENVIRONMENT_MUST_BE_HTTPS_ORIGIN",
        )
        return parsed.hostname.split(".")[0].casefold()
    require(
        bool(re.fullmatch(r"[A-Za-z0-9_-]+", environment)), "INVALID_ENVIRONMENT_CODE"
    )
    return environment.casefold()


def parse_members(members, *, environment):
    require(set(members) == MEMBERS, "NATIVE_MEMBER_SET_MISMATCH")
    require(
        all(isinstance(v, bytes) for v in members.values()),
        "NATIVE_CONTENT_MUST_BE_BYTES",
    )
    require(sum(map(len, members.values())) <= LIMIT, "PACKAGE_SIZE_LIMIT")
    xml = members[META]
    require(
        b"\x00" not in xml
        and b"<!DOCTYPE" not in xml.upper()
        and b"<!ENTITY" not in xml.upper(),
        "UNSAFE_XML_DECLARATION",
    )
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise ContractError("INVALID_ASM_XML") from exc
    processes = root.findall("./MigrationProcessCSVMetadataVORow")
    require(len(processes) == 1, "ASM_PROCESS_CARDINALITY")
    process = processes[0]
    expected = {
        "ObjectShortName": TASK,
        "ObjectType": "TASK",
        "ProcessType": "EXPORT",
        "ProcessStatus": "COMPLETED",
        "CreatedByFlow": "TASK_CSV_SERVICE",
    }
    for field, value in expected.items():
        require(len(process.findall(field)) == 1, "AMBIGUOUS_ASM_FIELD")
        require(process.findtext(field) == value, "ASM_" + field.upper() + "_MISMATCH")
    require(len(process.findall("ProcessEnv")) == 1, "AMBIGUOUS_ASM_ENVIRONMENT")
    require(
        (process.findtext("ProcessEnv") or "").casefold()
        == environment_code(environment),
        "ASM_ENVIRONMENT_MISMATCH",
    )
    for field in ("ProcessRelease", "ProcessDate", "ProcessEndDate"):
        require(
            len(process.findall(field)) == 1
            and bool((process.findtext(field) or "").strip()),
            "ASM_" + field.upper() + "_REQUIRED",
        )
    # A filtered export cannot establish global absence or preservation.
    for tag in (
        "MigrationProcessScopeValueCSVMetadata",
        "MigrationProcessBatchCSVMetadata",
    ):
        for item in process.findall(tag):
            require(
                not list(item) and not (item.text or "").strip(),
                "FILTERED_BASELINE_UNSUPPORTED",
            )
    registrations = process.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
    require(len(registrations) == 3, "ASM_BUSINESS_OBJECT_CARDINALITY")
    by_name = {item.findtext("BusinessObjectShortName"): item for item in registrations}
    require(
        len(by_name) == 3 and set(by_name) == {Path(n).stem for n in FIELDS},
        "ASM_BUSINESS_OBJECT_MISMATCH",
    )
    headers, tables = {}, {}
    for member, fields in FIELDS.items():
        definition = by_name[Path(member).stem]
        require(
            definition.findtext("XmlNodePath") == XML_PATHS[member],
            "ASM_NODE_PATH_MISMATCH: " + member,
        )
        attrs = (definition.findtext("XmlAttributeList") or "").split(",")
        types = (definition.findtext("XmlAttributeTypeList") or "").split(",")
        require(
            len(attrs) == len(set(attrs)) and set(attrs) == fields - {LINK},
            "ASM_ATTRIBUTE_MISMATCH: " + member,
        )
        require(len(types) == len(attrs), "ASM_TYPE_CARDINALITY: " + member)
        expected_types = {
            "StartDate": "date",
            "EndDate": "date",
            "FromAnchorPosition": "long",
            "NumOfPeriods": "decimal",
        }
        require(
            all(
                kind == expected_types.get(attr, "string")
                for attr, kind in zip(attrs, types)
            ),
            "ASM_TYPE_MISMATCH: " + member,
        )
        try:
            rows = list(
                csv.reader(
                    io.StringIO(members[member].decode("utf-8-sig"), newline=""),
                    strict=True,
                )
            )
        except (UnicodeError, csv.Error) as exc:
            raise ContractError("INVALID_UTF8_CSV: " + member) from exc
        require(bool(rows), "MISSING_CSV_HEADER: " + member)
        header = rows[0]
        require(
            len(header) == len(set(header)) and set(header) == fields,
            "CSV_HEADER_MISMATCH: " + member,
        )
        require(
            all(len(row) == len(header) for row in rows[1:]), "CSV_ROW_WIDTH: " + member
        )
        headers[member] = header
        tables[member] = [dict(zip(header, row)) for row in rows[1:]]
    package = {
        "members": members,
        "headers": headers,
        "tables": tables,
        "release": process.findtext("ProcessRelease"),
        "environment": environment,
    }
    validate_relationships(package)
    return package


def read_archive(content, *, environment):
    require(isinstance(content, bytes) and len(content) <= LIMIT, "ARCHIVE_SIZE_LIMIT")
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            entries = archive.infolist()
            require(
                len(entries) == len(MEMBERS)
                and {x.filename for x in entries} == MEMBERS,
                "UNSAFE_OR_DUPLICATE_ZIP_MEMBERS",
            )
            require(sum(x.file_size for x in entries) <= LIMIT, "EXPANDED_SIZE_LIMIT")
            for entry in entries:
                require(
                    not entry.flag_bits & 1
                    and not stat.S_ISLNK(entry.external_attr >> 16)
                    and not entry.is_dir(),
                    "ENCRYPTED_OR_LINK_MEMBER_UNSUPPORTED",
                )
            members = {entry.filename: archive.read(entry) for entry in entries}
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError) as exc:
        raise ContractError("INVALID_ZIP_OR_CRC") from exc
    return parse_members(members, environment=environment)


def validate_relationships(package):
    tables = package["tables"]
    names = [row["Name"] for row in tables[PARENT]]
    require(
        all(name.strip() for name in names) and len(names) == len(set(names)),
        "EMPTY_OR_DUPLICATE_PARENT_NAME",
    )
    parents = set(names)
    coverage = {}
    for member, key in ((DETAIL, "FromAnchorPosition"), (TRANSLATION, "Language")):
        seen = set()
        covered = set()
        for row in tables[member]:
            require(row[LINK] in parents, "ORPHAN_CHILD: " + member)
            identity = (row[LINK], row[key])
            require(
                bool(row[key].strip()) and identity not in seen,
                "EMPTY_OR_DUPLICATE_CHILD_KEY: " + member,
            )
            seen.add(identity)
            covered.add(row[LINK])
        coverage[member] = covered
    require(coverage[DETAIL] == parents, "MISSING_PROFILE_DETAILS")
    require(coverage[TRANSLATION] == parents, "MISSING_PROFILE_TRANSLATION")


def digits(value, *, signed=False):
    require(
        isinstance(value, str)
        and bool(re.fullmatch(r"-?[0-9]+" if signed else r"[0-9]+", value)),
        "INVALID_INTEGER",
    )
    return int(value)


def check_new_profile(package):
    tables = package["tables"]
    require(len(tables[PARENT]) == 1, "CREATE_REQUIRES_ONE_NEW_PROFILE")
    parent = tables[PARENT][0]
    require(bool(parent["Name"].strip()) and len(parent["Name"]) <= 240, "INVALID_NAME")
    require(len(parent["Description"]) <= 2000, "INVALID_DESCRIPTION")
    require(parent["PreDefinedFlag"] == "N", "SEEDED_PROFILE_UNSUPPORTED")
    require(parent["TimePhaseCode"] in {"G", "P"}, "INVALID_CALENDAR_CODE")
    parsed = []
    for field in ("StartDate", "EndDate"):
        value = parent[field]
        if field == "EndDate" and value == "":
            continue
        require(
            bool(re.fullmatch(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", value)),
            "INVALID_" + field.upper(),
        )
        try:
            parsed.append(datetime.strptime(value, "%Y/%m/%d").date())
        except ValueError as exc:
            raise ContractError("INVALID_" + field.upper()) from exc
    require(len(parsed) == 1 or parsed[0] <= parsed[1], "END_DATE_BEFORE_START_DATE")
    details = tables[DETAIL]
    positions = [digits(row["FromAnchorPosition"], signed=True) for row in details]
    require(len(positions) == len(set(positions)), "DUPLICATE_NUMERIC_GROUP_POSITION")
    require(
        positions == sorted(positions)
        and positions[0] == -99999
        and positions[-1] == 99999,
        "GROUP_ORDER_OR_BOUNDARIES",
    )
    ordinary = []
    for row, position in zip(details, positions):
        count = digits(row["NumOfPeriods"])
        require(row["AnchorPeriodFlag"] in {"Y", "N"}, "INVALID_ANCHOR_FLAG")
        if position in {-99999, 99999}:
            require(
                count == 0 and row["AnchorPeriodFlag"] == "N", "INVALID_BOUNDARY_TOTAL"
            )
        else:
            require(
                -99999 < position < 99999 and count > 0,
                "ORDINARY_GROUP_MUST_BE_POSITIVE",
            )
            ordinary.append(position)
    require(
        bool(ordinary)
        and ordinary == list(range(ordinary[0], ordinary[-1] + 1))
        and 0 in ordinary,
        "NONCONTIGUOUS_GROUP_POSITIONS",
    )
    anchors = [
        position
        for row, position in zip(details, positions)
        if row["AnchorPeriodFlag"] == "Y"
    ]
    require(anchors == [0], "EXACTLY_ONE_CURRENT_GROUP_AT_ZERO")
    # Bounded source-language creation, not arbitrary added translations.
    translations = tables[TRANSLATION]
    require(len(translations) == 1, "ONE_SOURCE_LANGUAGE_TRANSLATION_REQUIRED")
    translation = translations[0]
    require(
        translation["Language"] == translation["SourceLang"]
        and 0 < len(translation["Language"]) <= 4
        and bool(translation["Language"].strip()),
        "INVALID_SELF_SOURCE_LANGUAGE",
    )
    require(
        translation["Name"] == parent["Name"]
        and translation["Description"] == parent["Description"],
        "SOURCE_TRANSLATION_MUST_MATCH_HEADER",
    )
    return parent


def profile_packages(package):
    """Partition native rows by exact parent; relative group keys are parent-local."""
    validate_relationships(package)
    parents = package["tables"][PARENT]
    require(bool(parents), "CREATE_REQUIRES_NEW_PROFILES")
    normalized = [row["Name"].strip().casefold() for row in parents]
    require(len(set(normalized)) == len(normalized), "AMBIGUOUS_PROPOSED_PROFILE_NAME")
    children = {
        member: {parent["Name"]: [] for parent in parents}
        for member in (DETAIL, TRANSLATION)
    }
    for member in children:
        for row in package["tables"][member]:
            children[member][row[LINK]].append(row)
    return [
        dict(
            package,
            tables={
                PARENT: [parent],
                **{
                    member: children[member][parent["Name"]]
                    for member in (DETAIL, TRANSLATION)
                },
            },
        )
        for parent in parents
    ]


def check_new_profiles(package, calendar_choice, calendar_lookup=None):
    profiles = profile_packages(package)
    names = [profile["tables"][PARENT][0]["Name"] for profile in profiles]
    if isinstance(calendar_choice, dict):
        require(
            set(calendar_choice) == set(names), "CALENDAR_CHOICES_PROFILE_SET_MISMATCH"
        )
        choices = [calendar_choice[name] for name in names]
    else:
        require(len(profiles) == 1, "PER_PROFILE_CALENDAR_CHOICES_REQUIRED")
        choices = [calendar_choice]
    calendars = []
    for index, (profile, choice) in enumerate(zip(profiles, choices), start=1):
        try:
            parent = check_new_profile(profile)
            calendars.append(check_calendar_choice(choice, parent["TimePhaseCode"], calendar_lookup))
        except ContractError as exc:
            raise ContractError(f"PROFILE_{index}: {exc}") from exc
    return calendars


def check_baseline(proposal, baseline, template=None):
    require(proposal["release"] == baseline["release"], "BASELINE_RELEASE_MISMATCH")
    if template is not None:
        require(
            proposal["members"][META] == template["members"][META],
            "TEMPLATE_METADATA_CHANGED",
        )
        require(
            proposal["headers"] == template["headers"] == baseline["headers"],
            "NATIVE_HEADER_ORDER_MISMATCH",
        )
    else:
        require(
            proposal["headers"] == baseline["headers"], "BASELINE_HEADER_ORDER_MISMATCH"
        )
    normalize = lambda value: value.strip().casefold()
    existing_names = [row["Name"] for row in baseline["tables"][PARENT]]
    existing_names += [row["Name"] for row in baseline["tables"][TRANSLATION]]
    existing = {normalize(value) for value in existing_names}
    languages = {
        (row["Language"], row["SourceLang"]) for row in baseline["tables"][TRANSLATION]
    }
    for index, profile in enumerate(profile_packages(proposal), start=1):
        try:
            name = profile["tables"][PARENT][0]["Name"]
            require(
                normalize(name) not in existing, "EXISTING_OR_AMBIGUOUS_PROFILE_NAME"
            )
            for row in profile["tables"][TRANSLATION]:
                require(
                    (row["Language"], row["SourceLang"]) in languages
                    and row["Language"] == row["SourceLang"],
                    "SOURCE_LANGUAGE_PAIR_NOT_DEMONSTRATED",
                )
        except ContractError as exc:
            raise ContractError(f"PROFILE_{index}: {exc}") from exc


def captured_package(event, *, environment):
    require(
        isinstance(event, dict) and event.get("state") == "awaiting_task_rules",
        "CAPTURED_SESSION_STATE_REQUIRED",
    )
    plan = event.get("taskValidation")
    require(
        isinstance(plan, dict) and plan.get("taskCode") == TASK,
        "CAPTURED_TASK_IDENTITY_MISMATCH",
    )
    sources = event.get("nativeSources")
    require(
        isinstance(sources, list) and bool(sources), "CAPTURED_NATIVE_SOURCES_REQUIRED"
    )
    members, source_names = {}, set()
    for item in sources:
        require(isinstance(item, dict), "INVALID_CAPTURED_MEMBER")
        member = item.get("member")
        require(
            member in MEMBERS and member not in members, "CAPTURED_MEMBER_SET_MISMATCH"
        )
        require(
            isinstance(item.get("source"), str) and bool(item["source"]),
            "CAPTURED_SOURCE_IDENTITY_REQUIRED",
        )
        source_names.add(item["source"])
        if isinstance(item.get("text"), str) and "content" not in item:
            content = item["text"].encode("utf-8")
        else:
            require(
                item.get("encoding") == "base64"
                and isinstance(item.get("content"), str)
                and "text" not in item,
                "CAPTURED_ENCODING_UNSUPPORTED",
            )
            try:
                content = base64.b64decode(item["content"], validate=True)
            except (ValueError, TypeError) as exc:
                raise ContractError("INVALID_CAPTURED_BASE64") from exc
        require(len(content) <= LIMIT, "CAPTURED_MEMBER_SIZE_LIMIT")
        members[member] = content
    require(len(source_names) == 1, "MULTIPLE_CAPTURED_NATIVE_SOURCES")
    return parse_members(members, environment=environment)


def validate_package(package, *, calendar_choice, baseline=None, template=None, calendar_lookup=None):
    from calendar_lookup import checked_rows
    try:
        checked_rows(calendar_lookup, package.get("environment"))
    except CalendarLookupError as exc:
        raise ContractError(str(exc)) from None
    calendars = check_new_profiles(package, calendar_choice, calendar_lookup)
    if template is not None:
        require(
            all(not rows for rows in template["tables"].values()),
            "TEMPLATE_MUST_BE_HEADER_ONLY",
        )
        require(
            package["members"][META] == template["members"][META],
            "TEMPLATE_METADATA_CHANGED",
        )
        require(
            package["headers"] == template["headers"], "NATIVE_HEADER_ORDER_MISMATCH"
        )
    if baseline is not None:
        check_baseline(package, baseline, template)
    return {
        "taskCode": TASK,
        "localValidation": "passed",
        "operation": "create",
        **({"calendarChoice": calendars[0]} if len(calendars) == 1 else {}),
        "profileCount": len(calendars),
        "calendarChoices": [
            dict(profileIndex=index, **calendar)
            for index, calendar in enumerate(calendars, start=1)
        ],
        "referenceValidation": (
            "checked_against_supplied_baseline" if baseline is not None else "deferred"
        ),
        "deferredChecks": [
            "Owning workflow must establish current complete populated-export acquisition and freshness, target privileges and active task context.",
            "Independent post-import export must verify requested state and every preexisting parent/child; stored offsets are not exported.",
        ],
        "serverValidation": "not_run",
        "approval": "owned_by_core_data_loader",
        "changes": [],
    }


def validate_captured(event, *, environment, calendar_choice, calendar_lookup=None):
    """Validate a legacy offline fixture, not an event provided by current Core."""
    from calendar_lookup import checked_rows
    checked_rows(calendar_lookup, environment)
    package = captured_package(event, environment=environment)
    result = validate_package(package, calendar_choice=calendar_choice, calendar_lookup=calendar_lookup)
    result["workflowOwnedChecks"] = [
        "Verify the active project, selected target, privileges and current complete baseline/template evidence.",
        "Evaluate actual ordered task rules on the final immutable archive before public Task Hook preview and approval.",
        "On an explicit verification request, inspect terminal row results and independent complete readback/preservation.",
    ]
    return result


def failure_class(exc):
    if isinstance(exc, OSError):
        return "artifact_persistence"
    code = str(exc) if isinstance(exc, (ContractError, CalendarLookupError)) else ""
    if code.startswith(
        (
            "CALENDAR_LOOKUP_TARGET",
            "ASM_",
            "CSV_HEADER",
            "NATIVE_",
            "CURRENT_NATIVE_",
            "BASELINE_RELEASE",
            "TEMPLATE_METADATA",
        )
    ):
        return "catalog_or_metadata_mismatch"
    if code.startswith("OUTPUT_"):
        return "artifact_persistence"
    return "input_validation"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--archive", type=Path, help="Offline pre-capture ZIP validation only."
    )
    source.add_argument(
        "--captured-session",
        help="Legacy offline fixture JSON, or - for stdin; current Core does not supply this event. Execution uses archive mode and evaluate_task_rules.py.",
    )
    parser.add_argument(
        "--environment",
        required=True,
        help="Selected HTTPS origin or exact native ProcessEnv code.",
    )
    choices = parser.add_mutually_exclusive_group(required=True)
    choices.add_argument(
        "--calendar-choice",
        help="Retained user-selected calendar label or explicit G/P; never synthesize from the package code.",
    )
    choices.add_argument(
        "--calendar-choices-json",
        help="JSON object mapping every exact profile Name to its retained calendar choice.",
    )
    parser.add_argument(
        "--baseline", type=Path, help="Offline pre-capture reference check only."
    )
    parser.add_argument(
        "--template", type=Path, help="Offline pre-capture metadata/header check only."
    )
    parser.add_argument("--calendar-lookup", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        with PlanningEvidence(args.project_root, "PJO_MANAGE_PERIOD_PROFILES") as evidence:
            snapshots = evidence.snapshot({'archive': args.archive, 'baseline': args.baseline, 'calendar_lookup': args.calendar_lookup, 'template': args.template, 'captured_session': args.captured_session if args.captured_session != '-' else None})
            lookup = json.loads(snapshots['calendar_lookup'].decode('utf-8'))
            from calendar_lookup import checked_rows
            checked_rows(lookup, args.environment)
            calendar_choice = (
                json.loads(args.calendar_choices_json)
                if args.calendar_choices_json is not None
                else args.calendar_choice
            )
            if args.calendar_choices_json is not None:
                require(
                    isinstance(calendar_choice, dict), "CALENDAR_CHOICES_OBJECT_REQUIRED"
                )
            require(
                not args.captured_session or not (args.baseline or args.template),
                "RUNTIME_SOURCE_REOPENING_UNSUPPORTED",
            )
            if args.captured_session:
                event = json.loads(
                    sys.stdin.read()
                    if args.captured_session == "-"
                    else snapshots['captured_session'].decode('utf-8')
                )
                if isinstance(event, dict) and "event" in event:
                    event = event["event"]
                result = validate_captured(
                    event,
                    environment=args.environment,
                    calendar_choice=calendar_choice,
                    calendar_lookup=lookup,
                )
            else:
                package = read_archive(
                    snapshots['archive'], environment=args.environment
                )
            baseline = (
                read_archive(snapshots['baseline'], environment=args.environment)
                if args.baseline
                else None
            )
            template = (
                read_archive(snapshots['template'], environment=args.environment)
                if args.template
                else None
            )
            if not args.captured_session:
                result = validate_package(
                    package,
                    calendar_choice=calendar_choice,
                    calendar_lookup=lookup,
                    baseline=baseline,
                    template=template,
                )
    except (
        ContractError,
        OSError,
        ValueError,
        TypeError,
        OverflowError,
        KeyError,
    ) as exc:
        message = (
            str(exc)
            if isinstance(exc, (ContractError, CalendarLookupError))
            else "INPUT_OR_ARTIFACT_READ_FAILURE"
        )
        print(
            json.dumps(
                {
                    "taskCode": TASK,
                    "localValidation": "blocked",
                    "failureClass": failure_class(exc),
                    "issues": [message],
                    "changes": [],
                }
            )
        )
        return 1
    print(json.dumps(result, indent=2))
    return 1 if result.get("executionValidation") == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
