#!/usr/bin/env python3
"""Prepare new period profiles in one FSM package from approved native exports; never submit."""
from __future__ import annotations
import argparse
from artifact_io import PlanningEvidence, write_private_bytes, read_private_bytes, read_private_text
import csv
import io
import json
from pathlib import Path
import zipfile
from language_lookup import OMITTED, fingerprint, resolve as resolve_language, LanguageLookupError
from validate_import import (
    ContractError,
    DETAIL,
    FIELDS,
    LINK,
    META,
    PARENT,
    TRANSLATION,
    check_calendar_choice,
    failure_class,
    read_archive,
    require,
    validate_package,
)


def create_requests(request):
    require(isinstance(request, dict), "REQUEST_SHAPE_MISMATCH")
    if set(request) == {"profiles"}:
        profiles = request["profiles"]
        require(
            isinstance(profiles, list) and bool(profiles), "NONEMPTY_PROFILES_REQUIRED"
        )
    else:
        profiles = [request]
    for index, item in enumerate(profiles, start=1):
        require(
            isinstance(item, dict)
            and {"operation", "header", "groups", "calendar_choice"} <= set(item)
            <= {"operation", "header", "groups", "source_language", "calendar_choice"},
            f"PROFILE_{index}: REQUEST_SHAPE_MISMATCH",
        )
    return profiles


def calendar_choices(request):
    profiles = create_requests(request)
    if "profiles" not in request:
        return profiles[0]["calendar_choice"]
    # Called after profile validation; collisions must not be hidden by dict construction.
    names = [item["header"]["Name"] for item in profiles]
    require(
        len(set(name.strip().casefold() for name in names)) == len(names),
        "AMBIGUOUS_PROPOSED_PROFILE_NAME",
    )
    return {name: item["calendar_choice"] for name, item in zip(names, profiles)}


def profile_rows(request, calendar_lookup=None):
    require(
        isinstance(request, dict)
        and set(request)
        == {"operation", "header", "groups", "source_language", "calendar_choice"},
        "REQUEST_SHAPE_MISMATCH",
    )
    require(request["operation"] == "create", "ONLY_CREATE_SUPPORTED")
    header = request["header"]
    require(
        isinstance(header, dict)
        and {"Name", "StartDate"} <= set(header)
        and set(header) <= FIELDS[PARENT] - {"PreDefinedFlag"},
        "HEADER_FIELDS_MISMATCH",
    )
    require(
        all(isinstance(value, str) for value in header.values()),
        "HEADER_VALUES_MUST_BE_TEXT",
    )
    calendar = check_calendar_choice(request["calendar_choice"], header.get("TimePhaseCode"), calendar_lookup)
    header = dict(header, TimePhaseCode=calendar["code"])
    header = dict({"Description": "", "EndDate": ""}, **header, PreDefinedFlag="N")
    language = request["source_language"]
    require(isinstance(language, str), "SOURCE_LANGUAGE_MUST_BE_TEXT")
    groups = request["groups"]
    require(isinstance(groups, list) and bool(groups), "GROUPS_REQUIRED")
    for group in groups:
        require(
            isinstance(group, dict) and set(group) == {"NumOfPeriods", "current"},
            "GROUP_FIELDS_MISMATCH",
        )
        require(
            type(group["NumOfPeriods"]) is int
            and group["NumOfPeriods"] > 0
            and type(group["current"]) is bool,
            "POSITIVE_INTEGER_COUNT_AND_BOOLEAN_CURRENT_REQUIRED",
        )
    anchor_indexes = [i for i, group in enumerate(groups) if group["current"]]
    require(len(anchor_indexes) == 1, "EXACTLY_ONE_CURRENT_GROUP_REQUIRED")
    anchor = anchor_indexes[0]
    require(
        -99999 < -anchor and len(groups) - 1 - anchor < 99999,
        "GROUP_POSITION_COLLIDES_WITH_BOUNDARY",
    )
    details = [
        {
            LINK: header["Name"],
            "FromAnchorPosition": "-99999",
            "AnchorPeriodFlag": "N",
            "NumOfPeriods": "0",
        }
    ]
    details.extend(
        {
            LINK: header["Name"],
            "FromAnchorPosition": str(i - anchor),
            "AnchorPeriodFlag": "Y" if group["current"] else "N",
            "NumOfPeriods": str(group["NumOfPeriods"]),
        }
        for i, group in enumerate(groups)
    )
    details.append(
        {
            LINK: header["Name"],
            "FromAnchorPosition": "99999",
            "AnchorPeriodFlag": "N",
            "NumOfPeriods": "0",
        }
    )
    return {
        PARENT: [header],
        DETAIL: details,
        TRANSLATION: [
            {
                LINK: header["Name"],
                "Name": header["Name"],
                "Description": header["Description"],
                "Language": language,
                "SourceLang": language,
            }
        ],
    }


def resolve_languages(request, language_lookup=None, *, environment):
    resolutions = []
    for index, item in enumerate(create_requests(request), start=1):
        try:
            resolutions.append(dict(profileIndex=index, **resolve_language(
                item.get('source_language', OMITTED), language_lookup, environment=environment)))
        except LanguageLookupError as exc:
            raise ContractError(f"PROFILE_{index}: {exc}") from None
    return resolutions


def prepare(template_content, baseline_content, request, *, environment, calendar_lookup=None,
            language_lookup=None):
    from calendar_lookup import checked_rows
    try:
        checked_rows(calendar_lookup, environment)
    except ValueError as exc:
        raise ContractError(str(exc)) from None
    template = read_archive(template_content, environment=environment)
    baseline = read_archive(baseline_content, environment=environment)
    require(
        all(not rows for rows in template["tables"].values()),
        "TEMPLATE_MUST_BE_HEADER_ONLY",
    )
    require(
        template["headers"] == baseline["headers"]
        and template["release"] == baseline["release"],
        "CURRENT_NATIVE_SCHEMA_MISMATCH",
    )
    requests = create_requests(request)
    languages = resolve_languages(request, language_lookup, environment=environment)
    tables = {member: [] for member in FIELDS}
    for index, item in enumerate(requests, start=1):
        try:
            # Normalize a working copy; the retained user request is immutable.
            rows = profile_rows(dict(item, source_language=languages[index-1]['code']), calendar_lookup)
            for member in FIELDS:
                tables[member].extend(rows[member])
        except ContractError as exc:
            raise ContractError(f"PROFILE_{index}: {exc}") from exc
    members = {META: template["members"][META]}
    for member in FIELDS:
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(
            stream, fieldnames=template["headers"][member], lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(tables[member])
        members[member] = stream.getvalue().encode("utf-8")
    content = io.BytesIO()
    with zipfile.ZipFile(content, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for member in [META, *FIELDS]:
            info = zipfile.ZipInfo(member, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            archive.writestr(info, members[member])
    data = content.getvalue()
    package = read_archive(data, environment=environment)
    report = validate_package(
        package,
        calendar_choice=calendar_choices(request),
        calendar_lookup=calendar_lookup,
        baseline=baseline,
        template=template,
    )
    report["preparedRows"] = {member: len(rows) for member, rows in tables.items()}
    report["sourceLanguages"] = languages
    report["requestSha256"] = fingerprint(request)
    report["preservation"] = (
        "Package contains only absent new parents; no preexisting parent/child is included for mutation. Later readback must compare every baseline row."
    )
    return data, report


def output_path(output, project_root):
    """Validate the selected workspace and a new artifact before reading setup inputs."""
    project = Path(project_root).absolute()
    output = Path(output).absolute()
    require(project.resolve() == project, "OUTPUT_SYMLINK_PATH")
    require(
        ".." not in project.parts and ".." not in output.parts, "OUTPUT_PATH_TRAVERSAL"
    )
    require(
        project.parent.name == "project" and project.name != "_template",
        "OUTPUT_PROJECT_REQUIRED",
    )
    require(project.is_dir(), "OUTPUT_PROJECT_REQUIRED")
    require(
        not project.is_symlink() and not project.parent.is_symlink(),
        "OUTPUT_SYMLINK_PATH",
    )
    state = project / "state/project-state.json"
    require(
        not state.is_symlink() and not state.parent.is_symlink(), "OUTPUT_SYMLINK_PATH"
    )
    require(
        json.loads(read_private_text(state)).get("project_id") == project.name,
        "OUTPUT_PROJECT_IDENTITY_MISMATCH",
    )
    canonical_project = project.resolve()
    artifacts = canonical_project / "artifacts"
    require(
        artifacts.is_dir() and not artifacts.is_symlink(),
        "OUTPUT_ARTIFACT_DIRECTORY_REQUIRED",
    )
    try:
        relative = output.resolve().relative_to(artifacts)
    except ValueError:
        raise ContractError("OUTPUT_OUTSIDE_PROJECT_ARTIFACTS") from None
    require(
        bool(relative.parts) and output.suffix.lower() == ".zip", "OUTPUT_ZIP_REQUIRED"
    )
    for part in (output, *output.parents):
        require(not part.is_symlink(), "OUTPUT_SYMLINK_PATH")
        if part.resolve() == canonical_project:
            break
    require(not output.exists(), "OUTPUT_ALREADY_EXISTS")
    require(output.parent.is_dir(), "OUTPUT_ARTIFACT_DIRECTORY_REQUIRED")
    return output.resolve()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument(
        "--project-root",
        type=Path,
        required=True,
        help="Selected existing project workspace; output must be a new ZIP under its artifacts directory.",
    )
    parser.add_argument("--environment", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and prepare in memory without writing the output ZIP.",
    )
    parser.add_argument("--calendar-lookup", type=Path, required=True)
    parser.add_argument("--language-lookup", type=Path,
                        help="Fresh target catalog; required for omitted language or a business-language label.")
    args = parser.parse_args()
    try:
        with PlanningEvidence(args.project_root, "PJO_MANAGE_PERIOD_PROFILES") as evidence:
            snapshots = evidence.snapshot({'baseline': args.baseline, 'calendar_lookup': args.calendar_lookup, 'language_lookup': args.language_lookup, 'request': args.request, 'template': args.template})
            output = evidence.output(args.output)
            require(
                args.output.resolve()
                not in {p.resolve() for p in [args.template, args.baseline, args.request]},
                "OUTPUT_CONFLICTS_WITH_INPUT",
            )
            request = json.loads(snapshots['request'].decode('utf-8'))
            data, report = prepare(
                snapshots['template'],
                snapshots['baseline'],
                request,
                environment=args.environment,
                calendar_lookup=json.loads(snapshots['calendar_lookup'].decode('utf-8')),
                language_lookup=json.loads(snapshots['language_lookup'].decode('utf-8')) if args.language_lookup else None,
            )
            if not args.dry_run:
                evidence.write(output, data)
            report["outputWritten"] = not args.dry_run
            print(json.dumps(report, indent=2))
            return 0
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
            if isinstance(exc, ContractError)
            else "INPUT_OR_ARTIFACT_PERSISTENCE_FAILURE"
        )
        print(
            json.dumps(
                {
                    "localValidation": "blocked",
                    "failureClass": failure_class(exc),
                    "issues": [message],
                    "changes": [],
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
