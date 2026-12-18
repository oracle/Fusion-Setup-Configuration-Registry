"""Offline qualification of a single SSP profile header MinimumLineCount change."""

import argparse
import csv
import hashlib
import io
import json
import os
import runpy
import stat
import re
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

export_evidence = runpy.run_path(str(Path(__file__).with_name("export_evidence.py")))
verify_export = export_evidence["verify_export"]
require_completed_export = export_evidence["require_completed_export"]


TASK = "ORA_VRM_MANAGE_REVENUE_PRICE_PROFILES"
HEADER = "ORA_VRM_FAIR_MARKET_VALUE_TEMPLATE.csv"
CHILDREN = (
    "ORA_VRM_FAIR_MARKET_VALUE_TEMPLATE_ASSIGN.csv",
    "ORA_VRM_FAIR_MV_TEMPLATE_PRICE_ASSIGNMENT.csv",
    "ORA_VRM_FAIR_MARKET_VALUE_TEMPLATE_TRANSLATION.csv",
)
CSV_FILES = (HEADER, *CHILDREN)
META = "ASM_SETUP_CSV_METADATA.xml"
FIELD = "MinimumLineCount"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_package(path):
    with ZipFile(path) as archive:
        require(sorted(archive.namelist()) == sorted((*CSV_FILES, META)), "Unexpected or duplicate package members")
        metadata = archive.read(META)
        root = ElementTree.fromstring(metadata)
        require(root.findtext(".//ObjectShortName") == TASK, "Wrong FSM task")
        require_completed_export(root.findtext(".//ProcessType"), root.findtext(".//ProcessStatus"))
        tables = {}
        for name in CSV_FILES:
            with archive.open(name) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.reader(stream, strict=True))
            require(rows and rows[0] and len(set(rows[0])) == len(rows[0]), f"Invalid header in {name}")
            require(all(len(row) == len(rows[0]) for row in rows), f"Invalid row width in {name}")
            tables[name] = rows
    return metadata, tables


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream, quoting=csv.QUOTE_ALL, lineterminator="\n").writerows(rows)
    return stream.getvalue().encode("utf-8")


def expected_tables(plan, baseline, template, direction):
    require(plan["task"] == TASK, "Wrong task in design")
    require(hashlib.sha256(baseline.read_bytes()).hexdigest() == plan["baseline_sha256"], "Baseline hash mismatch")
    metadata, original = read_package(baseline)
    template_metadata, shape = read_package(template)
    baseline_identity = export_metadata(metadata)
    template_identity = export_metadata(template_metadata)
    for field in ("ProcessEnv", "ProcessRelease"):
        value = baseline_identity[field]
        require(value.strip() and value == template_identity[field],
                f"Template and baseline require matching, nonempty {field}")
    for name in CSV_FILES:
        require(shape[name] == [original[name][0]], f"Template mismatch in {name}")
    require(set(plan["forward"]) == set(plan["rollback"]) == {FIELD}, "Unexpected field in design")
    old, new = plan["forward"][FIELD]
    require(str(old) != str(new) and plan["rollback"][FIELD] == [new, old], "Invalid reverse change")
    require(all(re.fullmatch(r"[1-9][0-9]{0,17}", str(v)) for v in (old, new)), "Invalid positive integer")
    columns, *rows = original[HEADER]
    index = columns.index("Name")
    matches = [r for r in rows if r[index] == plan["profile"]]
    require(len(matches) == 1, "Missing or ambiguous profile")
    target = matches[0].copy()
    require(target[columns.index(FIELD)] == str(old), "Unexpected baseline value")
    for name in CHILDREN:
        cols, *children = original[name]
        parent = cols.index(HEADER[:-4] + ".Name")
        children = [list(zip(cols, row)) for row in children if row[parent] == plan["profile"]]
        digest = hashlib.sha256(json.dumps(sorted(children), ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        require(len(children) == plan["child_counts"][name]
                and digest == plan["child_multiset_sha256"][name], f"Child baseline mismatch in {name}")
    target[columns.index(FIELD)] = str(new if direction == "forward" else old)
    candidate = {name: [original[name][0]] for name in CSV_FILES}
    candidate[HEADER].append(target)
    return metadata, original, candidate


def export_metadata(raw):
    root = ElementTree.fromstring(raw)
    return {field: root.findtext(".//" + field, "") for field in
            ("ProcessEnv", "ProcessRelease", "ProcessType", "ProcessStatus", "ESSRequestId")}


def run(args):
    plan = json.loads(args.design.read_text(encoding="utf-8-sig"))
    metadata, original, expected = expected_tables(plan, args.baseline, args.template, args.direction)
    current_path = getattr(args, "current", None)
    if args.direction == "rollback":
        require(current_path is not None, "Rollback requires a fresh post-forward current export")
        current_meta, current = read_package(current_path)
        verify_export(export_metadata(metadata), export_metadata(current_meta),
                      getattr(args, "expected_current_request", None))
        require(all(current[name][0] == original[name][0] for name in CSV_FILES), "Current export schema mismatch")
        cols, *rows = current[HEADER]
        targets = [row for row in rows if row[cols.index("Name")] == plan["profile"]]
        require(len(targets) == 1, "Missing or ambiguous current profile")
        current_row = targets[0].copy()
        require(current_row[cols.index(FIELD)] == str(plan["forward"][FIELD][1]), "Forward value changed")
        current_row[cols.index(FIELD)] = str(plan["forward"][FIELD][0])
        expected[HEADER][1] = current_row
        metadata = current_meta
    if args.command == "build":
        parent = args.baseline.absolute().parent
        root = getattr(args, "workspace_root", None) or next(
            (path for path in (parent, *parent.parents) if path.parent.name == "project"), parent
        )
        require(root.is_dir() and args.package.resolve().is_relative_to(root.resolve()),
                "Candidate must be inside the project workspace")
        require(args.package.resolve() not in {p.resolve() for p in (args.design, args.baseline, args.template, current_path) if p is not None},
                "Candidate overlaps an input")
        for part in (args.package, *args.package.parents):
            if os.name == "nt" and part.name:
                require(":" not in part.name and not part.is_reserved() and not part.name.endswith((" ", ".")),
                        "Invalid candidate path")
            require(part.name != "..", "Candidate path contains traversal")
            if part.exists() or part.is_symlink():
                info = part.lstat()
                require(not stat.S_ISLNK(info.st_mode) and not
                        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                        "Linked candidate path")
        buffer = io.BytesIO()
        with ZipFile(buffer, "w") as archive:
            for name in (*CSV_FILES, META):
                content = metadata if name == META else csv_bytes(expected[name])
                archive.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
        if args.package.exists():
            require(args.package.read_bytes() == buffer.getvalue(), "Output already exists with different bytes")
        else:
            with args.package.open("xb") as output:
                output.write(buffer.getvalue())
    observed_meta, observed = read_package(args.package)
    if args.command == "reconcile":
        verify_export(export_metadata(metadata), export_metadata(observed_meta),
                      getattr(args, "expected_export_request", None))
        for name in CSV_FILES:
            cols, *rows = original[name]
            if name == HEADER and args.direction == "forward":
                rows = [expected[name][1] if r[cols.index("Name")] == plan["profile"] else r for r in rows]
            require(cols == observed[name][0] and Counter(map(tuple, rows)) == Counter(map(tuple, observed[name][1:])),
                    f"Export differs from intended state in {name}")
    else:
        require(metadata == observed_meta, "Candidate metadata changed")
        require(observed == expected, "Candidate differs from approved header-only change")
    print(f"{args.command} {args.direction} PASS  {hashlib.sha256(args.package.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "validate", "reconcile"])
    parser.add_argument("direction", choices=["forward", "rollback"])
    parser.add_argument("--workspace-root", type=Path)
    parser.add_argument("--current", type=Path)
    parser.add_argument("--expected-current-request")
    parser.add_argument("--expected-export-request")
    for arg in ("design", "baseline", "template", "package"):
        parser.add_argument("--" + arg, type=Path, required=True)
    try:
        run(parser.parse_args())
    except (ValueError, OSError, KeyError, BadZipFile, csv.Error, ElementTree.ParseError) as error:
        sys.exit(str(error))
