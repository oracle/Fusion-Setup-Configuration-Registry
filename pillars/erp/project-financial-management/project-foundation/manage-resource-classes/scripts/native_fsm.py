"""Offline Resource Classes preservation checks. No authentication or Fusion calls.

Acquisition authenticity/freshness, privileges, terminal import evidence and real
approval remain with the invoking FSCR workflow. Without a supplied qualified date,
current eligibility remains pending the existing native FSM validation.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import os
import stat
import base64
import binascii
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import zipfile

TASK = "PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES"
SPREAD_TASK = "PJO_MANAGE_SPREAD_CURVES"
PARENT = "PJF_RESOURCE_DEFAULT.csv"
CHILD = "PJF_RESOURCE_DEFAULT_EXP_TYPE.csv"
META = "ASM_SETUP_CSV_METADATA.xml"
LINK = "PJF_RESOURCE_DEFAULT.ResourceClassId"
HEADERS = {
    PARENT: ["ResourceClassId", "EnabledFlag", "ObjectId", "ObjectType", "Name",
             "CatalogCode", "ClassificationCode", "EffectiveStartDate1", "EffectiveEndDate1", "Name2"],
    CHILD: [LINK, "ResourceClassId", "ClassificationCode", "Name", "ExpenditureTypeName", "EffectiveStartDate"],
}
SPREAD_HEADERS = ["Name", "Description", "EndDate", "Point1", "Point10", "Point2", "Point3",
                  "Point4", "Point5", "Point6", "Point7", "Point8", "Point9", "RoundingFactorCode",
                  "SpreadCurveCode", "StartDate"]
TRANSLATION_HEADERS = ["PJO_SPREAD_CURVE.Name", "Description", "Language", "Name", "SourceLang"]
CLASSES = {"Labor": "1", "Equipment": "2", "Material Items": "3", "Financial Resources": "4"}
SEEDED_SPREAD_CODE = "PRORATED_EVEN"
LIMIT = 32 * 1024 * 1024


class ContractError(ValueError):
    """Task-owned blocker; every message is static text without source values."""


@contextmanager
def original_output(path):
    """Pin every parent of a new task-owned original artifact before writing."""
    path = Path(path).absolute()
    if '..' in path.parts:
        raise ValueError('unsafe original artifact path')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptors, bindings = [], []
    fd = None
    try:
        parent = os.open(path.anchor, flags)
        descriptors.append(parent)
        for name in path.parts[1:-1]:
            child = os.open(name, flags, dir_fd=parent)
            descriptors.append(child)
            bindings.append((parent, name, child))
            parent = child
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=parent)
        for ancestor, name, child in bindings:
            linked, pinned = os.stat(name, dir_fd=ancestor, follow_symlinks=False), os.fstat(child)
            if not stat.S_ISDIR(linked.st_mode) or (linked.st_dev, linked.st_ino) != (pinned.st_dev, pinned.st_ino):
                raise ValueError('original artifact directory changed during creation')
        with os.fdopen(fd, 'wb') as stream:
            fd = None
            yield stream
    finally:
        if fd is not None:
            os.close(fd)
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def require(condition, message):
    if not condition:
        raise ContractError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def origin(value):
    require(isinstance(value, str), "Target must be an HTTPS origin")
    parsed = urlsplit(value)
    require(parsed.scheme == "https" and parsed.hostname and not parsed.username
            and not parsed.password and parsed.path in {"", "/"}
            and not parsed.query and not parsed.fragment, "Invalid target origin")
    return parsed.hostname.lower(), parsed.port or 443


def unpack(data):
    require(isinstance(data, bytes) and len(data) <= LIMIT, "ZIP exceeds size limit")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            names = [e.filename for e in entries]
            require(len(names) == len(set(names)) and sum(e.file_size for e in entries) <= LIMIT,
                    "Duplicate or oversized ZIP entries")
            require(all(n and "/" not in n and "\\" not in n and n not in {".", ".."}
                        for n in names), "Only flat ZIP members are supported")
            require(all(not e.flag_bits & 1 and not stat.S_ISLNK(e.external_attr >> 16)
                        for e in entries), "Encrypted or symlink ZIP member")
            return {e.filename: archive.read(e) for e in entries}
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise ContractError("Malformed ZIP") from exc


def metadata(raw, task, environment):
    text = raw.decode("utf-8-sig")
    require("<!DOCTYPE" not in text.upper() and "<!ENTITY" not in text.upper(), "Unsafe XML")
    root = ET.fromstring(text)
    local = lambda tag: tag.rsplit("}", 1)[-1]
    values = lambda tag: [(e.text or "").strip() for e in root.iter() if local(e.tag) == tag]
    for key, expected in (("ObjectShortName", task), ("ObjectType", "TASK"),
                          ("ProcessStatus", "COMPLETED"), ("ProcessType", "EXPORT")):
        require(values(key) == [expected], "Native export task/status mismatch")
    host, _ = origin(environment)
    env = values("ProcessEnv")
    require(len(env) == 1 and env[0].casefold() == host.split(".")[0].casefold(), "Native target mismatch")
    release = values("ProcessRelease")
    require(len(release) == 1 and release[0], "Missing native release")
    require(not any(list(e) for e in root.iter()
                    if local(e.tag) == "MigrationProcessScopeValueCSVMetadata"), "Scoped baseline is incomplete")
    # ProcessId and whitespace differ between acquisitions; compare schema fields only.
    descriptor_keys = ("BusinessObjectShortName", "XmlAttributeList", "XmlAttributeTypeList",
                       "XmlNodePath", "NodeSequence")
    schema = []
    for element in root.iter():
        if local(element.tag) != "MigrationProcessBusinessObjectCSVMetadataVORow":
            continue
        attrs = {local(child.tag): child.text or "" for child in element}
        require(all(attrs.get(key) for key in descriptor_keys), "Incomplete native schema descriptor")
        schema.append(tuple(attrs[key] for key in descriptor_keys))
    require(schema, "Missing native business-object descriptors")
    return release[0], schema


def table(raw, expected=None):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    header = next(reader, [])
    require(header and len(header) == len(set(header)), "Missing or duplicate CSV headers")
    if expected is not None:
        require(header == expected, "Native ordered headers changed")
    rows = []
    for cells in reader:
        if not cells:
            continue
        require(len(cells) == len(header), "CSV row width mismatch")
        rows.append(dict(zip(header, cells)))
    return header, rows


def resource_package(members, environment):
    require(set(members) == {PARENT, CHILD, META}, "Expected both native CSVs and ASM metadata")
    release, schema = metadata(members[META], TASK, environment)
    parent_path = "/ProjectPlanningResourceClassDefaultVO/ProjectPlanningResourceClassDefaultVORow"
    # Bind descriptors to object identity and path, not acquisition-specific
    # enumeration. Preserve the original XML bytes for the native importer.
    expected = [
        (PARENT[:-4], ",".join(HEADERS[PARENT]),
         "long,string,long,string,string,string,string,date,date,string", parent_path),
        (CHILD[:-4], "ResourceClassId,ExpenditureTypeName,ClassificationCode,EffectiveStartDate,Name",
         "long,string,string,date,string", parent_path +
         "/ProjectPlanResourceClassExpenditureType/ProjectPlanResourceClassExpenditureTypeVORow"),
    ]
    require(len(schema) == 2 and {row[4] for row in schema} == {"1", "2"},
            "Native Resource Classes descriptor sequences must be the unique pair 1 and 2")
    schema = sorted(row[:4] for row in schema)
    require(schema == sorted(expected),
            "Native Resource Classes schema changed; review current target template")
    rows = {name: table(members[name], fields)[1] for name, fields in HEADERS.items()}
    parents, children = {}, {}
    for row in rows[PARENT]:
        key = row["ResourceClassId"]
        require(key in CLASSES.values() and key not in parents, "Missing/unknown/duplicate seeded class")
        require(row["ObjectType"] == "CLASS" and re.fullmatch(r"[1-9][0-9]{0,17}", row["ObjectId"]),
                "Native seeded class identity mismatch")
        parents[key] = row
    for row in rows[CHILD]:
        key = (row["ResourceClassId"], row["Name"])
        require(key[0] in parents and key[0] == row[LINK] and key[1].strip()
                and key not in children, "Orphan, conflicting or duplicate class/unit pair")
        children[key] = row
    return {"members": members, "release": release, "schema": schema,
            "parents": parents, "children": children}


def request_values(request):
    require(isinstance(request, dict) and set(request) == {"resource_class", "spread_curve"},
            "Only resource_class and spread_curve are supported")
    require(isinstance(request["resource_class"], str) and request["resource_class"] in CLASSES,
            "Select one existing seeded class")
    require(isinstance(request["spread_curve"], str) and request["spread_curve"].strip(),
            "Spread curve must be nonblank text; clearing is held")
    return CLASSES[request["resource_class"]], request["spread_curve"]


def spread_updates(request):
    """Normalize one legacy assignment or a bounded, unambiguous batch."""
    if isinstance(request, dict) and set(request) == {"updates"}:
        rows = request["updates"]
        require(isinstance(rows, list) and 1 <= len(rows) <= len(CLASSES),
                "updates must contain one to four class assignments")
    else:
        rows = [request]
    updates, seen = [], set()
    for row in rows:
        key, curve = request_values(row)
        require(key not in seen, "Each resource class may appear only once in a spread request")
        seen.add(key)
        updates.append((key, curve))
    return updates


def current_baseline(baseline, template, environment):
    current = resource_package(baseline, environment)
    shape = resource_package(template, environment)
    require(current["release"] == shape["release"] and current["schema"] == shape["schema"],
            "Current template and populated schema differ")
    return current


def spread_rows(members, environment):
    release, _ = metadata(members[META], SPREAD_TASK, environment)
    require(set(members) == {META, "PJO_SPREAD_CURVE.csv", "PJO_SPREAD_CURVE_TRANSLATION.csv"},
            "Spread export must include both native members")
    _, rows = table(members["PJO_SPREAD_CURVE.csv"], SPREAD_HEADERS)
    _, translations = table(members["PJO_SPREAD_CURVE_TRANSLATION.csv"], TRANSLATION_HEADERS)
    names = [row["Name"] for row in rows]
    require(all(name.strip() for name in names) and len(names) == len(set(names)), "Spread parent identities incomplete/duplicate")
    translation_keys = set()
    for row in translations:
        key = (row["PJO_SPREAD_CURVE.Name"], row["Language"])
        require(key[0] in names and key[1].strip() and key not in translation_keys,
                "Orphan or duplicate spread translation")
        translation_keys.add(key)
    return release, rows


def seeded_parent(class_id, curve):
    # ProjectPlanningResourceDefaultSeedSD uses ObjectId 1 for all four classes.
    return dict.fromkeys(HEADERS[PARENT], "") | {
        "ResourceClassId": class_id, "ObjectId": "1", "ObjectType": "CLASS",
        "EnabledFlag": "Y", "Name": curve,
    }


def resolve_seeded_curve(members, environment, expected_release):
    release, rows = spread_rows(members, environment)
    require(release == expected_release, "Reference export release mismatch")
    matches = [row["Name"] for row in rows if row["SpreadCurveCode"] == SEEDED_SPREAD_CODE]
    require(len(matches) == 1, "Seeded spread curve code must resolve exactly once")
    return matches[0]


def resolve_curve(members, environment, application_date, requested, current):
    release, rows = spread_rows(members, environment)
    matches = [row for row in rows if row["Name"] == requested]
    require(len(matches) == 1, "Spread name must resolve exactly once")
    selected = matches[0]
    def parse(value):
        require(isinstance(value, str) and re.fullmatch(r"\d{4}[-/]\d{2}[-/]\d{2}", value),
                "Expected ISO or native calendar date")
        return date.fromisoformat(value.replace("/", "-"))
    start = parse(selected["StartDate"])
    end = parse(selected["EndDate"]) if selected["EndDate"] else None
    require(end is None or start <= end, "Spread dates are inconsistent")
    # A supplied date is never discarded, even for preserving/no-op intent.
    today = parse(application_date) if application_date is not None else None
    eligibility = "preserved_current" if requested == current else "deferred_to_fusion"
    if requested != current and today is not None:
        require(start <= today and (end is None or today <= end),
                "New spread selection is inactive on application database date")
        eligibility = "checked_against_supplied_date"
    return release, eligibility


def csv_bytes(name, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=HEADERS[name], lineterminator="\r\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def plan(baseline, template, spread, *, environment, application_date, request):
    updates = spread_updates(request)
    current = current_baseline(baseline, template, environment)
    selected, changed, results = [], set(), []
    class_names = {key: name for name, key in CLASSES.items()}
    for key, curve in updates:
        exported = current["parents"].get(key)
        row = dict(exported) if exported is not None else seeded_parent(key, curve)
        release, eligibility = resolve_curve(
            spread, environment, application_date, curve, exported["Name"] if exported is not None else None)
        require(release == current["release"], "Reference export release mismatch")
        noop = exported is not None and exported["Name"] == curve
        if not noop:
            row["Name"] = curve
            selected.append(row)
            changed.add(key)
        results.append({"resource_class": class_names[key], "resourceClassId": key,
                        "status": "local_noop" if noop else "change_prepared",
                        "currentEligibility": eligibility,
                        "baselineSource": "export" if exported is not None else "seeded_default"})
    # No-op groups stay out of a mixed import, including inactive current curves.
    children = [row for (parent, _), row in current["children"].items() if parent in changed]
    proposal = {META: baseline[META], PARENT: csv_bytes(PARENT, selected), CHILD: csv_bytes(CHILD, children)}
    eligibility = ("deferred_to_fusion" if any(r["currentEligibility"] == "deferred_to_fusion" for r in results)
                   else "checked_against_supplied_date" if changed else "preserved_current")
    noop = not changed
    status = ("local_noop" if noop else "locally_prepared_pending_native_validation"
              if eligibility == "deferred_to_fusion" else "locally_valid")
    return proposal, {"status": status, "taskCode": TASK,
                      "currentEligibility": eligibility,
                      "nativeEligibilityValidation": "not_required_no_write" if noop else "pending",
                      "serverValidation": "not_run", "importStatus": "not_submitted",
                      "preservedChildRows": len(children), "classResults": results,
                      "requestedClassCount": len(updates), "changedClassCount": len(changed),
                      "noopClassCount": len(updates) - len(changed), "errors": []}


def check_proposal(proposal, expected, environment):
    actual = resource_package(proposal, environment)
    wanted = resource_package(expected, environment)
    require(bool(wanted["parents"]), "All requested classes already match; no import artifact is required")
    require(proposal[META] == expected[META] and actual["parents"] == wanted["parents"]
            and actual["children"] == wanted["children"], "Proposal contains an unrequested change or missing row")


def compare_readback(readback, baseline, *, environment, request):
    updates = spread_updates(request)
    before = resource_package(baseline, environment)
    after = resource_package(readback, environment)
    require(before["release"] == after["release"] and before["schema"] == after["schema"],
            "Readback native schema changed")
    requested = dict(updates)
    require(before["parents"].keys() <= after["parents"].keys() <= before["parents"].keys() | requested.keys()
            and after["children"] == before["children"],
            "Readback class identities or preserved child rows changed")
    for key, actual in after["parents"].items():
        row = before["parents"].get(key) or seeded_parent(key, requested[key])
        require(all(actual[field] == value for field, value in row.items()
                    if not (key in requested and field == "Name")),
                "Readback contains an unrequested parent change")
    results, errors, matched_changes = [], [], 0
    class_names = {key: name for name, key in CLASSES.items()}
    for key, curve in updates:
        matches = after["parents"].get(key, {}).get("Name") == curve
        noop = before["parents"].get(key, {}).get("Name") == curve
        if matches and not noop:
            matched_changes += 1
        results.append({"resource_class": class_names[key], "resourceClassId": key,
                        "status": "local_noop" if matches and noop else
                                  "locally_matches_requested" if matches else "mismatch"})
        if not matches:
            errors.append({"resource_class": class_names[key], "code": "spread_mismatch",
                           "message": "Requested spread does not match supplied readback"})
    # Preserve the legacy single-request exception contract. Batches expose each
    # observed class result so a partial native outcome cannot look successful.
    if not (isinstance(request, dict) and set(request) == {"updates"}):
        require(not errors, "Readback differs from requested spread and complete preservation baseline")
    status = ("partial_readback" if matched_changes else "readback_mismatch") if errors else "locally_matches_readback"
    return {"status": status, "taskCode": TASK, "classResults": results, "errors": errors,
            "completion": "requires workflow-qualified independent fresh export and terminal import evidence"}


def captured_members(event):
    """Legacy capture adapter; optional on 26.10. Never reopen source labels."""
    require(isinstance(event, dict) and event.get("state") == "awaiting_task_rules"
            and isinstance(event.get("taskValidation"), dict)
            and event["taskValidation"].get("taskCode") == TASK, "Wrong Core captured task/state")
    members, sources = {}, set()
    for item in event.get("nativeSources", []):
        require(isinstance(item, dict) and item.get("taskCode") in {None, TASK}, "Wrong captured task")
        name = item.get("member")
        require(name in {PARENT, CHILD, META} and name not in members, "Unknown/duplicate captured member")
        require(isinstance(item.get("source"), str) and item["source"], "Missing captured source")
        sources.add(item["source"])
        if isinstance(item.get("text"), str) and "content" not in item:
            members[name] = item["text"].encode("utf-8")
        else:
            require(item.get("encoding") == "base64" and isinstance(item.get("content"), str)
                    and "text" not in item, "Invalid captured encoding")
            members[name] = base64.b64decode(item["content"], validate=True)
    require(len(sources) == 1 and sum(map(len, members.values())) <= LIMIT, "Invalid captured package group/size")
    return members


def archive(members):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as out:
        for name in (PARENT, CHILD, META):
            out.writestr(name, members[name])
    return buffer.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "validate", "readback"])
    for name in ("baseline", "environment", "request"):
        parser.add_argument("--" + name, required=True)
    for name in ("template", "spread", "application-date", "proposal", "output"):
        parser.add_argument("--" + name)
    parser.add_argument("--dry-run", action="store_true", help="Validate preparation without writing a ZIP")
    args = parser.parse_args(argv)
    try:
        request = json.loads(Path(args.request).read_text())
        baseline = unpack(Path(args.baseline).read_bytes())
        if args.command == "readback":
            require(args.proposal, "Readback requires an independent exported --proposal ZIP")
            result = compare_readback(unpack(Path(args.proposal).read_bytes()), baseline,
                                      environment=args.environment, request=request)
        else:
            require(args.template and args.spread, "Current template and spread export required")
            proposal, result = plan(baseline, unpack(Path(args.template).read_bytes()),
                                    unpack(Path(args.spread).read_bytes()), environment=args.environment,
                                    application_date=args.application_date, request=request)
            if args.command == "validate":
                require(args.proposal, "Offline validation requires --proposal ZIP")
                actual = unpack(Path(args.proposal).read_bytes())
                check_proposal(actual, proposal, args.environment)
            elif result["status"] != "local_noop" and not args.dry_run:
                require(args.output, "Preparation requires --output or --dry-run")
                destination = Path(args.output).absolute()
                root = Path(__file__).resolve().parents[6] / "project"
                require(destination.is_relative_to(root) and len(destination.relative_to(root).parts) >= 3
                        and destination.relative_to(root).parts[0] != "_template"
                        and destination.relative_to(root).parts[1] == "exports", "ZIP belongs in selected project exports")
                data = archive(proposal)
                with original_output(destination) as stream:
                    stream.write(data)
                result.update(artifact=str(destination), sha256=sha(data))
        print(json.dumps(result, indent=2))
        return 1 if result["errors"] else 0
    except (ContractError, OSError, ValueError, TypeError, KeyError, ET.ParseError,
            csv.Error, binascii.Error) as error:
        # ContractError messages above are reviewed task-owned literals. Never
        # echo parser/OS exception text, source values, paths or response bodies.
        reason = (str(error) if isinstance(error, ContractError) else
                  "Local contract check failed; review source artifacts and workflow evidence")
        print(json.dumps({"status": "blocked", "taskCode": TASK,
                          "failureClass": "artifact_persistence" if isinstance(error, OSError) else "input_validation",
                          "errors": [reason],
                          "serverValidation": "not_run"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
