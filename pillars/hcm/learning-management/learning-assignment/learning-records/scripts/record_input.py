"""Read business-shaped source tables into the same model as conversational intake."""

from __future__ import annotations

from contextlib import ExitStack, closing
from copy import deepcopy
import os
from pathlib import Path
import stat
import sys

from record_stages import NeedsInput

COMMON = Path(__file__).resolve().parents[3] / "learning-management-common" / "scripts"
sys.path.insert(0, str(COMMON))
import learning_workbook
import learning_platform_support
from load_session import SourceSnapshot
import processing_limits
from xlsx_sample_workbook import SparseRow


def attachment_snapshot(source):
    """Freeze the host's captured-source interface without opening its path."""
    content = getattr(source, "content", None)
    if not isinstance(content, bytes):
        raise NeedsInput("Supply the original immutable attachment capture.")
    limits = getattr(source, "limits", None) or processing_limits.current_limits()
    return SourceSnapshot(Path(source.name), content, limits)


def capture_roster(path, input_root):
    """Capture a regular file under the attachment directory selected by the host."""
    if not input_root or not Path(input_root).is_absolute():
        raise NeedsInput("Select an absolute attachment directory in the host.")
    root = Path(input_root)
    selected = root / path
    if ".." in root.parts or ".." in selected.parts or not selected.is_relative_to(root):
        raise NeedsInput("Select a file inside the authorized attachment directory.")
    if selected.suffix.lower() not in {".csv", ".xlsx"} or selected == root:
        raise NeedsInput("Select CSV or XLSX, or supply pasted rows.")

    with ExitStack() as opened:
        if os.name == "nt":
            # The shared Windows adapter rejects reparse points and checks the final handle path.
            fd = learning_platform_support.open_file(selected, os.O_RDONLY)
        else:
            # Anchor every component, including the root's ancestors, before opening the file.
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            parent = os.open(selected.anchor, flags)
            opened.callback(os.close, parent)
            for component in selected.parts[1:-1]:
                parent = os.open(component, flags, dir_fd=parent)
                opened.callback(os.close, parent)
            fd = os.open(selected.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        opened.callback(os.close, fd)
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise NeedsInput("Select a regular attachment with a single file link.")
        limits = processing_limits.current_limits()
        limits.check("file.maxBytes", info.st_size, selected.name)
        if selected.suffix.lower() == ".xlsx":
            limits.check("zip.maxCompressedBytes", info.st_size, selected.name)
        stream = opened.enter_context(open(fd, "rb", closefd=False))
        content = stream.read(info.st_size + 1)
        if len(content) != info.st_size or os.fstat(fd).st_mtime_ns != info.st_mtime_ns:
            raise NeedsInput("The attachment changed during capture. Select the completed file.")
        return SourceSnapshot(Path(selected.name), content, limits)


def visible_tables(source):
    """Map Core's bounded XLSX events to visible business tables in workbook order."""
    if not isinstance(source, SourceSnapshot) or not isinstance(source.content, bytes):
        raise NeedsInput("Supply the original captured workbook.")
    tables = []
    with processing_limits.scope(source.limits):
        content = processing_limits.read_source(source)
        with closing(processing_limits.worker_events("xlsx", content, source.name)) as events:
            for event in events:
                if "sheet" in event:
                    title, visible = event["sheet"], event["state"] == "visible"
                    rows = {}
                elif visible and "number" in event:
                    values = [(int(i), v) for i, v in event["values"].items() if v != ""]
                    if values:
                        rows[event["number"]] = SparseRow(values)
                elif visible and "end_sheet" in event:
                    width = len(rows.get(1, ()))
                    if width and any(len(row) > width for row in rows.values()):
                        raise NeedsInput(f"The {title} worksheet contains data beyond its headings.")
                    if sum(max(width, len(row)) for row in rows.values()) > 1_000_000:
                        raise NeedsInput(f"The {title} worksheet exceeds the output cell limit.")
                    if rows and not width:
                        rows[1] = ()
                    tables.append((title, [rows[number] for number in sorted(rows)]))
    return tables


def table_rows(table, field_map):
    it = iter(table)
    header = next(it, ())
    names = [field_map.get(str(x).strip(), str(x).strip()) for x in header]
    if not names or any(not k for k in names) or len(set(names)) != len(names):
        raise NeedsInput("Supply distinct nonblank column names or correct the field mapping.")
    for line, values in enumerate(it, 2):
        if not any(v not in ("", None) for v in values):
            continue
        row = {k: v for k, v in zip(names, values) if v not in ("", None)}
        if len(values) > len(names):
            row["inputIssues"] = [f"Row {line} contains data beyond its header."]
        yield row


def sample_tables(scenario):
    """Return editable business columns, with explicitly fictional example rows."""
    history = (
        "SourceRowKey",
        "LearnerNumber",
        "LearningReference",
        "CycleState",
        "AssignmentType",
        "StartDate",
        "CompletionDate",
        "CompletionMode",
    )
    examples = {
        "history": [
            (
                "Records",
                (
                    history,
                    (
                        "EXAMPLE-1",
                        "EXAMPLE-PERSON",
                        "EXAMPLE-COURSE",
                        "PastCompleted",
                        "Voluntary",
                        "2025-04-01",
                        "2025-06-30",
                        "Parent history",
                    ),
                ),
            )
        ],
        "active": [
            (
                "Records",
                (
                    (
                        "SourceRowKey",
                        "LearnerNumber",
                        "LearningReference",
                        "CycleState",
                        "AssignmentType",
                        "StartDate",
                        "DueDate",
                    ),
                    (
                        "EXAMPLE-1",
                        "EXAMPLE-PERSON",
                        "EXAMPLE-COURSE",
                        "Active",
                        "Required",
                        "2027-01-01",
                        "2027-01-31",
                    ),
                ),
            )
        ],
        "maintenance": [
            (
                "Records",
                (
                    (
                        "SourceRowKey",
                        "LearnerNumber",
                        "LearningReference",
                        "LearningRecordNumber",
                        "CycleState",
                        "DueDate",
                    ),
                    (
                        "EXAMPLE-1",
                        "EXAMPLE-PERSON",
                        "EXAMPLE-COURSE",
                        "EXAMPLE-RECORD",
                        "Correct",
                        "2027-01-31",
                    ),
                ),
            )
        ],
    }
    if scenario == "attempts":
        return [
            (
                "Records",
                (
                    history + ("ChildReference",),
                    (
                        "EXAMPLE-1",
                        "EXAMPLE-PERSON",
                        "EXAMPLE-COURSE",
                        "PastCompleted",
                        "Voluntary",
                        "2025-04-01",
                        "2025-06-30",
                        "Child completion",
                        "EXAMPLE-CHILD",
                    ),
                ),
            ),
            (
                "Attempts",
                (
                    ("EnrollmentSourceRowKey", "ActivityNumber", "AttemptDate", "AttemptStatus"),
                    ("EXAMPLE-1", "EXAMPLE-ACTIVITY", "2025-06-30", "Completed"),
                ),
            ),
        ]
    if scenario == "renewals":
        _, (header, row) = examples["history"][0]
        return [
            ("History", (header + ("RenewalGroup",), row + ("EXAMPLE-RENEWAL",))),
            ("Roster", (("RenewalGroup", "LearnerNumber"), ("EXAMPLE-RENEWAL", "EXAMPLE-PERSON"))),
        ]
    return examples[scenario]


def add_source(request, source, *, input_root=None):
    """Accept a host snapshot or capture a file under the independently supplied root."""
    if isinstance(source, (str, os.PathLike)):
        source = capture_roster(source, input_root)
    else:
        source = attachment_snapshot(source)
    result = deepcopy(request)
    if source.suffix.lower() == ".csv":
        with processing_limits.scope(source.limits):
            content = processing_limits.read_source(source)
            tables = [("Records", list(processing_limits.csv_rows(content, source.name)))]
    elif source.suffix.lower() == ".xlsx":
        tables = visible_tables(source)
    else:
        raise NeedsInput("Select CSV or XLSX, or supply pasted rows.")
    rows = result.setdefault("rows", [])
    attempts = []
    for sheet, table in tables:
        role = result.get("sheetRoles", {}).get(sheet, sheet).casefold()
        if role not in {"records", "completion history", "history", "attempts", "roster"}:
            raise NeedsInput(f"Map the {sheet} worksheet to history, records, attempts or roster.")
        entries = list(table_rows(table, result.get("fieldMap", {})))
        if role == "attempts":
            attempts.extend(entries)
        elif role == "roster":
            groups = result.get("renewals", {})
            for entry in entries:
                group = entry.get("RenewalGroup", result.get("defaults", {}).get("RenewalGroup"))
                if group not in groups or "LearnerNumber" not in entry:
                    raise NeedsInput("Map the roster to its initiative and learner number.")
                groups[group].setdefault("roster", []).append(entry["LearnerNumber"])
        else:
            rows.extend(entries)
    for attempt in attempts:
        parents = [
            r
            for r in rows
            if r.get("SourceRowKey") and r["SourceRowKey"] == attempt.get("EnrollmentSourceRowKey")
        ]
        if len(parents) > 1:
            for parent in parents:
                parent.setdefault("inputIssues", []).append(
                    "This attempt's enrollment source key identifies more than one row."
                )
        elif not parents:
            rows.append(
                {
                    "SourceRowKey": attempt.get("SourceRowKey"),
                    "inputIssues": ["Resolve the attempt's enrollment source key."],
                }
            )
        else:
            parents[0].setdefault("attempts", []).append(attempt)
    return result
