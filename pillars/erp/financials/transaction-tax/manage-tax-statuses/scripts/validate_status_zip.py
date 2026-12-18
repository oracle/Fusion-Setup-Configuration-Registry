#!/usr/bin/env python3
"""Independently validate a candidate against the exact Manage Tax Statuses template."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from build_status_zip import TASK_CODE, _read_template, validate_candidate
from path_containment import read_bytes, require_single_workspace


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, required=True, help="Exact same-task template ZIP")
    parser.add_argument("--candidate", type=Path, required=True, help="Candidate ZIP to inspect")
    args = parser.parse_args()
    try:
        require_single_workspace((args.template, args.candidate), "manage-tax-statuses")
        template = read_bytes(args.template, "manage-tax-statuses", label="Template")
        candidate = read_bytes(args.candidate, "manage-tax-statuses", label="Candidate")
        _, headers = _read_template(template)
        validate_candidate(template, candidate, headers)
        with ZipFile(io.BytesIO(candidate)) as candidate_zip:
            member_count = len(candidate_zip.infolist())
            status_rows = list(csv.reader(io.StringIO(candidate_zip.read("ZX_TAX_STATUS.csv").decode("utf-8-sig"), newline="")))
        print(json.dumps({"status": "valid", "status_code": "SUCCESS", "task_code": TASK_CODE, "template": str(args.template), "candidate": str(args.candidate), "member_count": member_count, "status_header_count": len(headers), "status_row_count": len(status_rows) - 1, "checks": ["zip_crc", "exact_member_order", "metadata_byte_identity", "non_target_member_identity", "template_header_order", "csv_row_width"]}, indent=2))
        return 0
    except Exception as exc:
        code = "CATALOG_MISMATCH" if isinstance(exc, (BadZipFile, ValueError)) and str(exc).startswith(("CATALOG_MISMATCH", "expected", "template", "ZX_TAX_STATUS")) else "ARTIFACT_PERSISTENCE"
        print(json.dumps({"status": "invalid", "status_code": code, "task_code": TASK_CODE, "message": str(exc)[:1000], "recommended_action": "Keep the candidate out of Data Loader and rebuild from the exact same-task template."}, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
