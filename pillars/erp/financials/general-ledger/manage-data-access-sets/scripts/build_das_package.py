#!/usr/bin/env python3
"""Build a minimal DAS delta from its branch-selected FSM package; never call Fusion."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import date

TASK = "GL_MANAGE_DATA_ACCESS_SETS"
PARENT = "GL_ACCESS_SET_DEF.csv"
CHILD = "ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv"
META = "ASM_SETUP_CSV_METADATA.xml"
WHO = {"CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin"}
HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def known_headers():
    result = {PARENT: [], CHILD: []}
    for line in (HERE.parent / "ora-resource/ora_defaulting_rules.md").read_text().splitlines():
        if line.startswith("| "):
            field = line.split("|")[1].strip()
            for name in result:
                prefix = name + ":"
                if field.startswith(prefix):
                    result[name].append(field[len(prefix):])
    require(len(result.get(PARENT, [])) == 46 and len(result.get(CHILD, [])) == 37,
            "Maintained field mapping is incomplete; requalify the schema")
    return result


def read_template(path, environment):
    expected = known_headers()
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        require(len(members) == 3 and {m.filename for m in members} == {PARENT, CHILD, META},
                "Source export must contain exactly the two DAS CSVs and metadata at ZIP root")
        for member in members:
            require(not member.flag_bits & 1 and not stat.S_ISLNK(member.external_attr >> 16),
                    "Encrypted or symbolic-link ZIP member is unsupported")
            require(member.file_size <= 5_000_000, "Unexpected template member size")
        meta = archive.read(META)
        require(b"<!DOCTYPE" not in meta.upper() and b"<!ENTITY" not in meta.upper(),
                "Metadata declarations are unsupported")
        tree = ET.fromstring(meta)
        rows = tree.findall("./MigrationProcessCSVMetadataVORow")
        require(len(rows) == 1, "Expected one metadata process")
        row = rows[0]
        for field, value in {"ObjectShortName": TASK, "ObjectType": "TASK", "ProcessType": "EXPORT",
                             "ProcessStatus": "COMPLETED", "ProcessEnv": environment}.items():
            require(row.findtext(field) == value, f"Metadata {field} does not match selected contract")
        headers, source_row_counts, existing_names = {}, {}, set()
        for name in (PARENT, CHILD):
            data = list(csv.reader(io.StringIO(archive.read(name).decode("utf-8-sig"))))
            require(data, f"{name}: missing CSV header")
            require(data[0] == expected[name], f"{name}: target headers differ from qualified contract")
            headers[name] = data[0]
            require(all(len(r) == len(data[0]) for r in data[1:]),
                    f"{name}: malformed source CSV row width")
            source_row_counts[name] = len(data) - 1
            if name == PARENT:
                existing_names = {r[data[0].index("Name")] for r in data[1:]}
        objects = row.findall("./MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow")
        by_code = {o.findtext("BusinessObjectShortName"): o for o in objects}
        require(len(objects) == 2 and set(by_code) == {PARENT[:-4], CHILD[:-4]},
                "Metadata business objects differ")
        for name in (PARENT, CHILD):
            attrs = by_code[name[:-4]].findtext("XmlAttributeList", "").split(",")
            required = set(headers[name]) - {"GL_ACCESS_SET_DEF.Name"}
            require(len(attrs) == len(required) and set(attrs) == required,
                    f"{name}: metadata attribute contract differs")
            node = by_code[name[:-4]]
            types = node.findtext("XmlAttributeTypeList", "").split(",")
            expected_types = []
            for attr in attrs:
                value_type = "string"
                if attr in {"StructureInstanceNumber", "ChartOfAccountStructIdTrans"}:
                    value_type = "long"
                elif attr == "BooleanAllSegmentValueTrans":
                    value_type = "boolean"
                elif attr in {"StartDate", "EndDate"}:
                    value_type = "date"
                elif attr in {"LastUpdateDate", "CreationDate"} or attr.startswith("AttributeDate"):
                    value_type = "dateTime"
                elif attr.startswith("AttributeNumber"):
                    value_type = "decimal"
                expected_types.append(value_type)
            require(types == expected_types, f"{name}: metadata field types differ")
            expected_path = "/DataAccessSetVO/DataAccessSetVORow"
            if name == CHILD:
                expected_path += "/DataAccessSetNormAssign/DataAccessSetNormAssignVORow"
            require(node.findtext("XmlNodePath") == expected_path
                    and node.findtext("NodeSequence") == ("1" if name == PARENT else "2")
                    and node.findtext("BatchName") == "DataAccessSet",
                    f"{name}: metadata hierarchy differs")
        batches = row.findall("./MigrationProcessBatchCSVMetadata/MigrationProcessBatchCSVMetadataVORow")
        require(len(batches) == 1 and batches[0].findtext("BatchName") == "DataAccessSet"
                and batches[0].findtext("ServiceName") ==
                "oracle.apps.financials.generalLedger.sharedSetup.dataAccessSets.dataAccessSetsService.DataAccessSetsService",
                "Metadata service differs")
        return headers, meta, row.findtext("ProcessRelease", ""), source_row_counts, existing_names


def text_row(value, allowed, label):
    require(isinstance(value, dict), f"{label}: expected an object")
    require(set(value) <= set(allowed), f"{label}: unknown CSV fields")
    require(all(isinstance(v, str) for v in value.values()), f"{label}: CSV values must be text")
    require(all("\x00" not in v for v in value.values()), f"{label}: NUL characters are invalid")
    require(all(not value.get(w) for w in WHO), f"{label}: audit fields must be empty on create")
    return {k: value.get(k, "") for k in allowed}


def validate_rows(plan, headers):
    require(isinstance(plan, dict) and set(plan) == {"environment", "sets"},
            "Plan requires only environment and sets")
    require(isinstance(plan["environment"], str) and plan["environment"].strip(), "Environment required")
    require(isinstance(plan["sets"], list) and plan["sets"], "At least one new DAS required")
    parents, children, names = [], [], set()
    for pos, item in enumerate(plan["sets"], 1):
        label = f"Set {pos}"
        require(isinstance(item, dict) and set(item) == {"mode", "header", "assignments"},
                f"{label}: requires mode, header and assignments")
        mode = item["mode"]
        require(isinstance(mode, str) and mode in {"explicit", "implicit-for-ledger"}, f"{label}: invalid mode")
        parent = text_row(item["header"], headers[PARENT], label)
        name = parent["Name"]
        require(name.strip() and len(name) <= 30 and name not in names, f"{label}: invalid/duplicate Name")
        names.add(name)
        require(len(parent["Description"]) <= 240, f"{label}: Description exceeds 240 characters")
        for key in ("PeriodSetName", "UserPeriodSetName", "StructureInstanceCode", "StructureInstanceNumber"):
            require(parent[key].strip(), f"{label}: missing resolved {key}")
        require(parent["StructureInstanceNumber"].isascii() and parent["StructureInstanceNumber"].isdigit()
                and int(parent["StructureInstanceNumber"]) > 0, f"{label}: invalid CoA number")
        require(len(parent["PeriodSetName"]) <= 15, f"{label}: internal calendar name too long")
        require(parent["ApplicationShortName"] == "GL" and parent["KeyFlexfieldCode"] == "GL#",
                f"{label}: invalid accounting flexfield discriminator")
        security = parent["SecuritySegmentCode"]
        require(security in {"F", "B", "M"} and parent["EnabledFlag"] in {"Y", "N"},
                f"{label}: invalid security/enabled code")
        require(parent["AutomaticallyCreatedFlag"] == ("Y" if mode == "implicit-for-ledger" else "N"),
                f"{label}: mode and automatically-created flag conflict")
        require(parent["Name1"] == parent["DefaultLedgerName"], f"{label}: default ledger aliases disagree")
        require((not parent["SecuredSegValueSetCode"]) if security == "F" else bool(parent["SecuredSegValueSetCode"]),
                f"{label}: secured value set conflicts with security type")
        require(isinstance(item["assignments"], list), f"{label}: assignments must be an array")
        if mode == "implicit-for-ledger":
            require(security == "F" and parent["EnabledFlag"] == "Y" and parent["Name1"] == name,
                    f"{label}: implicit fixed fields conflict")
            require(not item["assignments"], f"{label}: implicit definition must have no manual children")
        else:
            require(item["assignments"], f"{label}: explicit DAS needs assignments")
        seen, ledger_names, period_types = set(), set(), set()
        for index, value in enumerate(item["assignments"], 1):
            row_label = f"{label} assignment {index}"
            child = text_row(value, headers[CHILD], row_label)
            require(child["GL_ACCESS_SET_DEF.Name"] == name and child["Name"].strip(),
                    f"{row_label}: parent/ledger linkage missing or conflicting")
            ledger_names.add(child["Name"])
            require(child["AccessPrivilegeCode"] in {"R", "B"}, f"{row_label}: explicit privilege required")
            all_values, kind = child["AllSegmentValueFlag"], child["SegmentValueTypeCode"]
            require(all_values in {"Y", "N"} and kind in {"S", "C"}, f"{row_label}: invalid restriction codes")
            require(child["BooleanAllSegmentValueTrans"] == ("true" if all_values == "Y" else "false"),
                    f"{row_label}: boolean/all-values mismatch")
            require(child["StatusCode"] == "I", f"{row_label}: new assignments require status I")
            require(child["ChartOfAccountStructIdTrans"] == parent["StructureInstanceNumber"]
                    and child["PeriodSetNameTrans"] == parent["PeriodSetName"]
                    and child["AccountedPeriodTypeTrans"].strip(), f"{row_label}: parent dimensions disagree")
            period_types.add(child["AccountedPeriodTypeTrans"])
            require(len(period_types) == 1, f"{row_label}: mixed accounted period types")
            if security == "F":
                require(all_values == "Y", f"{row_label}: full ledger cannot be restricted")
            if all_values == "Y":
                require(kind == "S" and not any(child[k] for k in ("SegmentValue", "TreeCode", "TreeCode1", "TreeVersionName")),
                        f"{row_label}: all values cannot carry restrictions")
            else:
                require(child["SegmentValue"].strip() and len(child["SegmentValue"]) <= 25,
                        f"{row_label}: segment value missing/too long")
                if kind == "C":
                    require(child["TreeCode"] and child["TreeCode1"] == child["TreeCode"] and child["TreeVersionName"],
                            f"{row_label}: parent needs consistent tree and version")
                    require(len(child["TreeCode"]) <= 30 and len(child["TreeVersionName"]) <= 80,
                            f"{row_label}: hierarchy name too long")
                else:
                    require(not any(child[k] for k in ("TreeCode", "TreeCode1", "TreeVersionName")),
                            f"{row_label}: single value cannot carry a tree")
            dates = []
            for key in ("StartDate", "EndDate"):
                v = child[key]
                if v:
                    parsed = date.fromisoformat(v)
                    require(parsed.isoformat() == v, f"{row_label}: dates require YYYY-MM-DD")
                    dates.append(parsed)
            require(len(dates) < 2 or dates[0] <= dates[1], f"{row_label}: reversed dates")
            key = tuple(child[k] for k in ("Name", "AllSegmentValueFlag", "SegmentValueTypeCode", "SegmentValue", "TreeCode", "TreeVersionName"))
            require(key not in seen, f"{row_label}: duplicate or conflicting access scope")
            seen.add(key)
            children.append(child)
        if mode == "explicit" and parent["Name1"]:
            require(parent["Name1"] in ledger_names, f"{label}: default ledger is not explicitly assigned")
        parents.append(parent)
    return parents, children


def build(template, plan):
    require(isinstance(plan, dict), "Plan must be an object")
    headers, meta, release, source_counts, existing_names = read_template(template, plan.get("environment"))
    parents, children = validate_rows(plan, headers)
    require(not existing_names.intersection(row["Name"] for row in parents),
            "Plan includes an existing DAS name from the source export; exclude identical groups or resolve conflicts")
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, rows in ((PARENT, parents), (CHILD, children)):
            buffer = io.StringIO(newline="")
            writer = csv.DictWriter(buffer, fieldnames=headers[name], lineterminator="\r\n")
            writer.writeheader()
            writer.writerows(rows)
            archive.writestr(name, buffer.getvalue().encode("utf-8"))
        archive.writestr(META, meta)
    data = out.getvalue()
    return data, {"status": "locally_validated", "task_code": TASK, "environment": plan["environment"],
                  "template_release": release, "parent_rows": len(parents), "assignment_rows": len(children),
                  "source_data_rows_discarded": source_counts,
                  "source_sha256": hashlib.sha256(Path(template).read_bytes()).hexdigest(),
                  "sha256": hashlib.sha256(data).hexdigest(), "external_operations": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-export", "--template", dest="template", required=True, type=Path,
                        help="Branch-selected DAS template or populated export; preserve headers/metadata and discard existing data rows")
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        project = args.project_root.resolve()
        repo = HERE.parents[5]
        require(project.parent == repo / "project" and project.name != "_template"
                and (project / "state/project-state.json").is_file(), "Select an initialized project workspace")
        for source in (args.template.resolve(), args.plan.resolve()):
            require(project in source.parents and source.is_file(), "Sources must be regular files in the selected project")
        require(args.dry_run or args.output is not None, "--output is required unless --dry-run")
        destination = args.output.resolve() if args.output else None
        if destination:
            require(any(base in destination.parents for base in (project / "artifacts", project / "exports")),
                    "Output must be under selected project artifacts or exports")
            require(destination.suffix == ".zip" and not destination.exists(), "Choose a new .zip output path")
        data, result = build(args.template, json.loads(args.plan.read_text()))
        if not args.dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(data)
            except BaseException:
                destination.unlink(missing_ok=True)
                raise
            result["output"] = str(destination)
        result["dry_run"] = args.dry_run
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(json.dumps({"status": "failed", "stage": "local_package", "message": str(exc), "external_operations": 0}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
