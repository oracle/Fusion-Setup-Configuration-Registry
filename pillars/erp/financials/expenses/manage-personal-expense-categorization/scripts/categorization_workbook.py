"""Generate a reference-backed workbook or prepare a local FSM preview."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

import fsm_task_adapter as adapter

HERE = Path(__file__).resolve().parent

TASK = "ORA_EXM_MANAGE_PERSONAL_EXPENSE"
ENTITY = "ORA_EXM_PERSONAL_EXPENSE"
SHEETS = {
    "Merchant Category Codes": "ORA_EXM_MCC_CODES",
    "Card Expense Types": "EXM_CARD_EXPENSE_TYPE",
}
FLAG_TYPE = "EXM_YES_NO"
LOOKUP_TYPES = (*SHEETS.values(), FLAG_TYPE)
ROOT = "/fscmRestApi/resources/11.13.18.05/standardLookups"
UNSAFE_TEXT = re.compile(r"(?:[a-z][a-z0-9+.-]*://|\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b)", re.I)


def collect(get):
    """Read every page before exposing choices to the workbook or preflight."""
    lists = {}
    for lookup_type in LOOKUP_TYPES:
        offset = 0
        seen = set()
        options = []
        while True:
            page = get(f"{ROOT}/{lookup_type}/child/lookupCodes", {
                "onlyData": "true", "fields": "LookupCode,Meaning,EnabledFlag",
                "orderBy": "LookupCode:asc", "limit": "500", "offset": str(offset),
            })
            items = page.get("items") if isinstance(page, dict) else None
            if (not isinstance(items, list) or len(items) > 500 or
                    type(page.get("hasMore")) is not bool or
                    page.get("offset") != offset or page.get("count") != len(items) or
                    (page["hasMore"] and not items)):
                raise ValueError(f"{lookup_type} returned incomplete lookup paging.")
            for row in items:
                if not isinstance(row, dict):
                    raise ValueError(f"{lookup_type} returned an invalid lookup row.")
                code, meaning, enabled = (row.get(key) for key in ("LookupCode", "Meaning", "EnabledFlag"))
                if (not isinstance(code, str) or not code or len(code) > 30 or
                        code != code.strip() or code in seen or not isinstance(meaning, str) or
                        enabled not in ("Y", "N") or re.search(r"[\x00-\x1f]", code) or
                        code.startswith("=") or UNSAFE_TEXT.search(code)):
                    raise ValueError(f"{lookup_type} returned invalid or ambiguous lookup data.")
                seen.add(code)
                if enabled == "Y":
                    if lookup_type == FLAG_TYPE and code not in ("Y", "N"):
                        raise ValueError(f"{FLAG_TYPE} returned an unsupported enabled choice.")
                    if UNSAFE_TEXT.search(meaning) or meaning.lstrip().startswith("="):
                        meaning = ""
                    options.append({"code": code, "meaning": meaning})
            if not page["hasMore"]:
                break
            offset += len(items)
            if offset >= 50_000:
                raise ValueError(f"{lookup_type} exceeded the supported lookup page limit.")
        if not options:
            raise ValueError(f"{lookup_type} has no enabled choices.")
        lists[lookup_type] = options
    return lists


def read_destination(repository, profile, environment):
    sys.path.insert(0, str(repository / "core/auth/fusion-oauth-authentication/scripts"))
    sys.path.insert(0, str(repository / "core/fusion-api/rest-api-client/scripts"))
    import fusion_auth as auth
    import rest_client_common as rest

    profile_hash = hashlib.sha256(profile.read_bytes()).digest()
    props = auth.read_properties(profile)
    origin = urlsplit(props.get("restBaseUrl", ""))
    if (props.get("environment") != environment or origin.scheme != "https" or
            not origin.hostname or origin.username or origin.password or origin.port not in (None, 443) or
            origin.path not in ("", "/") or origin.query or origin.fragment):
        raise ValueError("The selected environment and Fusion HTTPS profile must match.")

    try:
        if hashlib.sha256(profile.read_bytes()).digest() != profile_hash:
            raise ValueError("The Fusion profile changed during intake.")
        token = auth.load_cached_access_token(props, auth.token_cache_path(props, "auto"))
        if not token:
            raise ValueError("No current session.")
        bound = auth.BoundAccessToken(token, auth.request_context(props))
    except (ValueError, RuntimeError, OSError):
        raise ValueError("Fusion lookup authentication is unavailable. Resolve the project's authenticated session.") from None

    def get(endpoint, query):
        if hashlib.sha256(profile.read_bytes()).digest() != profile_hash:
            raise ValueError("The Fusion profile changed during lookup collection.")
        try:
            content, _, status = rest.request_bytes(
                props, rest.build_url(props, endpoint, query), method="GET",
                access_token=bound, headers={}, json_body=None, timeout=60,
            )
        except auth.FusionHttpError as error:
            raise ValueError(f"Fusion lookup GET failed with HTTP {error.status_code}. Check the approved session.") from None
        except (ValueError, RuntimeError, OSError):
            raise ValueError("Fusion lookup GET failed. Check the selected environment and connectivity.") from None
        if status != 200:
            raise ValueError(f"Fusion lookup GET failed with HTTP {status}.")
        return json.loads(content)

    lists = collect(get)
    if hashlib.sha256(profile.read_bytes()).digest() != profile_hash:
        raise ValueError("The Fusion profile changed during lookup collection.")
    return lists


def workbook_rows(path):
    from workbook_runtime import read_package

    if path.suffix.lower() != ".xlsx" or path.stat().st_size > 32 * 1024**2:
        raise ValueError("Supply a supported .xlsx workbook.")
    workbook = read_package(base64.b64encode(path.read_bytes()), reject_external=True)
    try:
        if set(workbook.sheetnames) != {*SHEETS, "Lookup Choices"}:
            raise ValueError("Use the generated workbook with both input sheets and Lookup Choices.")
        for name, lookup_type in SHEETS.items():
            sheet = workbook[name]
            if sheet.max_row > 50_004 or sheet.max_column > 2:
                raise ValueError(f"{name} contains unsupported columns or exceeds the row limit.")
            if [sheet.cell(4, col).value for col in (1, 2)] != ["Lookup Code*", "Personal*"]:
                raise ValueError(f"{name} has unexpected headers on row 4.")
            for code, flag in sheet.iter_rows(min_row=5, max_col=2):
                if code.value is None and flag.value is None:
                    continue
                location = f"{name} row {code.row}"
                if any(cell.data_type != "s" or not isinstance(cell.value, str) or
                       not cell.value or cell.value != cell.value.strip() for cell in (code, flag)):
                    raise ValueError(f"{location}: enter both a literal lookup code and a Personal choice.")
                yield location, lookup_type, code.value, flag.value
    finally:
        workbook.close()


def operations(records, lists, existing):
    choices = {type_: {row["code"] for row in rows} for type_, rows in lists.items()}
    seen = set()
    result = []
    for location, lookup_type, code, flag in records:
        key = (lookup_type, code)
        if key in seen:
            raise ValueError(f"{location}: the lookup code appears more than once on this sheet.")
        seen.add(key)
        if code not in choices[lookup_type]:
            raise ValueError(f"{location}: the lookup code is missing or disabled. Refresh the workbook choices.")
        if flag not in choices[FLAG_TYPE]:
            raise ValueError(f"{location}: the Personal choice is missing or disabled.")
        prior = existing.get(key)
        if (prior is None and flag == "N") or (prior is not None and prior["PersonalFlag"] == flag):
            continue
        result.append({"entity": ENTITY, "action": "create" if prior is None else "update",
                       "targetKey": {"LookupType": lookup_type, "LookupCode": code},
                       "values": {"PersonalFlag": flag}})
    return result


def project_path(project, path, folders):
    path = path.absolute()
    if (".." in path.parts or any(part.is_symlink() for part in (path, *path.parents)) or
            not any(project / folder in path.parents for folder in folders)):
        raise ValueError("Select a local path in the indicated project folder.")
    return path


def workbook_operations(lists):
    reference = "Lookup Choices"
    header = {"fill": "#D0D0D0", "font": {"name": "Arial", "size": 11, "bold": True}, "rowHeight": 23}
    title = {"fill": "#595959", "font": {"name": "Arial", "size": 11, "bold": True, "color": "#FFFFFF"},
             "rowHeight": 24}
    operations = []
    for name in (*SHEETS, reference):
        last_column = "F" if name == reference else "B"
        operations.extend([
            (name, "sheet"), (name, "grid", False), (name, "tab", "#595959"),
            (name, "freeze", "row", 4),
            (name, "merge", f"A1:{last_column}1"),
            (name, "values", "A1", [[name]]),
            (name, "format", f"A1:{last_column}1", title),
            (name, "merge", f"A2:{last_column}2"),
            (name, "format", f"A4:{last_column}4", header),
        ])
    operations.extend([
        (reference, "values", "A2", [["Use the descriptions here to choose a code on the input sheets."]]),
        (reference, "values", "A4:F4", [["Merchant Code", "Meaning", "Card Expense Code", "Meaning", "Personal Code", "Meaning"]]),
    ])
    for lookup_type, code_column, meaning_column in zip(LOOKUP_TYPES, "ACE", "BDF", strict=True):
        options = lists[lookup_type]
        code_range = f"{code_column}5:{code_column}{4 + len(options)}"
        operations.extend([
            (reference, "format", code_column, {"columnWidth": 25}),
            (reference, "format", meaning_column, {"columnWidth": 48}),
            (reference, "number", code_range, "@"),
            (reference, "values", code_range, [[item["code"]] for item in options]),
            (reference, "values", f"{meaning_column}5:{meaning_column}{4 + len(options)}",
             [[item["meaning"]] for item in options]),
        ])
    for (name, lookup_type), source_column in zip(SHEETS.items(), "AC", strict=True):
        last_row = 4 + max(500, len(lists[lookup_type]))
        grid = f"A5:B{last_row}"
        operations.extend([
            (name, "merge", "A3:B3"),
            (name, "values", "A2", [["Enter one row per classification. Use Lookup Choices to find descriptions."]]),
            (name, "values", "A3", [["Select Y to mark a code personal or N to clear it. Both fields are required."]]),
            (name, "values", "A4:B4", [["Lookup Code*", "Personal*"]]),
            (name, "format", "A", {"columnWidth": 61}),
            (name, "format", "B", {"columnWidth": 19}),
            (name, "format", grid, {"borders": {"preset": "all", "style": "thin", "color": "#D9D9D9"}}),
            (name, "number", grid, "@"),
        ])
        for target, source, count in (("A", source_column, len(lists[lookup_type])), ("B", "E", len(lists[FLAG_TYPE]))):
            formula = f"""INDIRECT("'Lookup Choices'!${source}$5:${source}${count + 4}")"""
            operations.append((name, "validation", f"{target}5:{target}{last_row}", {
                "rule": {"type": "list", "formula1": formula},
                "errorAlert": {"style": "stop", "title": "Choose a lookup value", "message": "Select a value from the list."},
            }))
    return operations


def write_workbook(args, lists, output):
    from artifact_publication import publish_files
    from workbook_runtime import build, previews

    workbook = build(workbook_operations(lists))["workbook"]
    files = {output: base64.b64decode(workbook)}
    if args.preview:
        selections = [{"sheetName": name, "range": "A1:B12"} for name in SHEETS]
        selections.append({"sheetName": "Lookup Choices", "range": "A1:F12"})
        for selection, png in zip(selections, previews({"workbook": workbook, "requests": selections}), strict=True):
            name = selection["sheetName"].replace(" ", "-")
            files[output.with_name(f"{output.stem}-preview-{name}.png")] = base64.b64decode(png)
    publish_files(files)


def prepare(args, project, output, lists):
    from artifact_publication import publish_files, publish_json

    contract = adapter._load_contract(HERE.parent / "e2e-adapter.json")
    template_path = project_path(project, args.template, ("exports",))
    baseline_path = project_path(project, args.baseline, ("exports",))
    template = adapter._read_package(template_path, contract)
    baseline = adapter._read_package(baseline_path, contract)
    adapter._validate_source_pair(contract, template, baseline)
    if baseline.metadata["ProcessEnv"].casefold() != args.environment.casefold():
        raise ValueError("FSM exports do not match the selected environment.")
    entity = contract["package"]["entities"][0]
    records = list(workbook_rows(args.input))
    existing = adapter._row_index(baseline, entity)
    changes = operations(records, lists, existing)
    evidence = {"taskCode": TASK, "environment": args.environment,
                "workbookRows": len(records), "changeCount": len(changes),
                "lookupCounts": {key: len(value) for key, value in lists.items()},
                "templateSha256": template.archive_sha256, "baselineSha256": baseline.archive_sha256}
    if not changes:
        publish_json(output / "preview.json", {**evidence, "status": "NO_OP"})
        return
    if not existing and any(change["action"] == "create" for change in changes):
        raise ValueError("A header-only current export cannot establish that a classification is absent.")

    blueprint = adapter._normalized_blueprint(contract, {"operations": changes})
    adapter._validate_blueprint(contract, blueprint, baseline)
    requirements = adapter._requirements(contract, blueprint)
    with TemporaryDirectory() as directory:
        temp = Path(directory).resolve()
        bp, req, candidate = (temp / name for name in ("blueprint.json", "requirements.json", "candidate.zip"))
        bp.write_text(json.dumps(blueprint), encoding="utf-8")
        req.write_text(json.dumps(requirements), encoding="utf-8")
        result = adapter.build_candidate(contract, template_path, baseline_path, bp, req, candidate)
        if not candidate.is_file():
            raise ValueError(f"FSM candidate generation ended with status {result['status']}.")
        package = candidate.read_bytes()
        review = {**evidence, "status": "PREPARED",
                  "candidateSha256": hashlib.sha256(package).hexdigest(),
                  "operations": changes,
                  "requiresLiveNoQualification": any(c["values"]["PersonalFlag"] == "N" for c in changes)}
        publish_files({
            output / "candidate.zip": package, output / "blueprint.json": bp.read_bytes(),
            output / "requirements.json": req.read_bytes(),
            output / "preview.json": json.dumps(review, indent=2).encode(),
        })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    for command in ("workbook", "prepare"):
        sub = subcommands.add_parser(command)
        sub.add_argument("--project", required=True, type=Path)
        sub.add_argument("--properties", required=True, type=Path)
        sub.add_argument("--environment", required=True)
        sub.add_argument("--output", required=True, type=Path)
    workbook = subcommands.choices["workbook"]
    workbook.add_argument("--preview", action="store_true")
    for flag in ("input", "template", "baseline"):
        subcommands.choices["prepare"].add_argument(f"--{flag}", required=True, type=Path)
    args = parser.parse_args()
    try:
        repository = HERE.parents[5]
        sys.path.insert(0, str(HERE.parents[1] / "scripts"))
        sys.path.insert(0, str(repository / "core/project-mgmt/artifact-registry-manager/scripts"))
        from project_artifact_paths import validate_artifact_path

        project = args.project.absolute()
        output = validate_artifact_path(args.output, project)
        if args.command == "workbook" and output.suffix.lower() != ".xlsx":
            raise ValueError("Use a new output path. Workbook outputs must end in .xlsx.")
        lists = read_destination(repository, args.properties, args.environment)
        validate_artifact_path(output, project)
        if args.command == "workbook":
            write_workbook(args, lists, output)
        else:
            prepare(args, project, output, lists)
    except (ValueError, OSError, adapter.AdapterError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.command} completed in the project workspace.")


if __name__ == "__main__":
    main()
