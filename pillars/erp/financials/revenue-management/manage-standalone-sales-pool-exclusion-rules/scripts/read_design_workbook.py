"""Verify the design workbook and display a worksheet row without opening Fusion."""
import argparse
import hashlib
import json
from pathlib import Path

import openpyxl


def verify(book, index):
    if book.sheetnames != list(index):
        raise ValueError("Worksheet membership or order differs from the design baseline")
    for sheet in book:
        digest = hashlib.sha256()
        for row in sheet.values:
            encoded = json.dumps(row, ensure_ascii=False, default=str) + "\n"
            digest.update(encoded.encode("utf-8"))
        if digest.hexdigest() != index[sheet.title]["sha256"]:
            raise ValueError(f"Design baseline changed in {sheet.title}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--sheet")
    parser.add_argument("--row", type=int)
    args = parser.parse_args()
    if (args.sheet is None) != (args.row is None):
        parser.error("Specify both --sheet and --row to display a record")
    manifest = Path(__file__).resolve().parents[1] / "references" / "workbook-index.json"
    index = json.loads(manifest.read_text(encoding="utf-8"))["worksheets"]
    book = openpyxl.load_workbook(args.workbook, read_only=True)
    try:
        verify(book, index)
        if args.sheet is None:
            print(f"Verified {len(index)} worksheets")
        else:
            if args.sheet not in index or not 1 <= args.row <= book[args.sheet].max_row:
                parser.error("Row is outside the indexed workbook range")
            sheet = book[args.sheet]
            values = next(sheet.iter_rows(min_row=args.row, max_row=args.row, values_only=True))
            print(json.dumps(values, ensure_ascii=False, default=str))
    finally:
        book.close()


if __name__ == "__main__":
    main()
