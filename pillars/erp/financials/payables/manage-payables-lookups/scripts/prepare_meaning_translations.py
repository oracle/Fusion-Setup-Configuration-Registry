#!/usr/bin/env python3
"""Write one existing code's source-language lookup text update and preserved translations."""

import argparse
import csv
import json
from pathlib import Path
import sys

from fsm_csv import read_code_export, text_translation_rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-export", required=True, type=Path)
    parser.add_argument("--target-context", required=True, type=Path)
    parser.add_argument("--lookup-type", required=True)
    parser.add_argument("--lookup-code", required=True)
    parser.add_argument("--set-code", required=True)
    parser.add_argument("--language", required=True, help="Selected Fusion source language from the export")
    parser.add_argument("--meaning")
    parser.add_argument("--description", help="Include when Description is requested. Use an empty string to clear it.")
    args = parser.parse_args(argv)

    key = (args.lookup_type, "200", args.lookup_code, args.set_code)
    change = {}
    if args.meaning is not None:
        if not args.meaning.strip():
            parser.error("Meaning is required when --meaning is supplied.")
        change["Meaning"] = args.meaning
    if args.description is not None:
        change["Description"] = args.description
    if not change:
        parser.error("Supply --meaning, --description, or both.")
    try:
        target = json.loads(args.target_context.read_text(encoding="utf-8-sig"))
        export = read_code_export(args.data_export.read_bytes(), target)
        if len(export.updaters.get(key, [])) != 1:
            raise ValueError("The export must contain one exact lookup code and Reference Data Set.")
        translations = text_translation_rows(export, key, args.language, change)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    writer = csv.DictWriter(sys.stdout, fieldnames=list(translations[args.language]))
    writer.writeheader()
    writer.writerows(translations.values())
    return 0


if __name__ == "__main__":
    sys.exit(main())
