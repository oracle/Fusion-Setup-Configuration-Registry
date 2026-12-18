#!/usr/bin/env python3
"""Validate the original Manage Address Formats whole-task export locally."""
from pathlib import Path
import argparse
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import address_formats_archive_safety as safety

TASK_CODE = "HZ_MANAGE_ADDRESS_FORMATS"


def validate_package(content: bytes) -> None:
    with safety.open_archive(content) as archive:
        entries = [entry for entry in archive.infolist() if not entry.is_dir()]
        names = [entry.filename for entry in entries]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate task ZIP members.")
        if any(Path(name).is_absolute() or ".." in Path(name).parts or "\\" in name for name in names):
            raise ValueError("Unsafe task ZIP member path.")
        metadata = [entry for entry in entries if entry.filename.rsplit("/", 1)[-1] == "ASM_SETUP_CSV_METADATA.xml"]
        if len(metadata) != 1:
            raise ValueError("Exactly one task metadata member is required.")
        root = safety.metadata_root(archive, metadata[0])
        required = {"ObjectType": "TASK", "ObjectShortName": TASK_CODE,
                    "ProcessStatus": "COMPLETED", "ProcessType": "EXPORT",
                    "CreatedByFlow": "TASK_CSV_SERVICE"}
        for field, expected in required.items():
            values = [(node.text or "").strip() for node in root.iter()
                      if node.tag.rsplit("}", 1)[-1] == field]
            if values != [expected]:
                raise ValueError(f"Task export metadata mismatch: {field}")
        populated = False
        for entry in entries:
            if entry.filename.lower().endswith(".csv"):
                rows = iter(safety.processing.csv_rows(archive.read(entry), entry.filename))
                header = next(rows, None)
                if not header or not any(cell.strip() for cell in header):
                    raise ValueError("Task CSV requires a header.")
                for row in rows:
                    if any(cell.strip() for cell in row):
                        populated = True
        if not populated:
            raise ValueError("Task import requires populated CSV data.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        validate_package(safety.snapshot(args.archive))
    except (ValueError, OSError, zipfile.BadZipFile, safety.processing.Error) as exc:
        print(f"Task package validation failed: {exc}", file=sys.stderr)
        return 2
    print("Task package validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
