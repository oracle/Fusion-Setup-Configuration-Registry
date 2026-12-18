#!/usr/bin/env python3
"""Read-only exact-name BU preflight; never create a BU or import a policy."""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ENDPOINT = "/fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV"
FIELDS = ("BusinessUnitId", "BusinessUnitName", "ActiveFlag", "PrimaryLedgerId")


def evaluate_lookup(name: str, pages: list[dict]) -> dict:
    """Fail closed on absent, inactive, ambiguous, partial or misfiltered results.

    A zero result means unresolved in this caller's access context; it is not
    proof that the business unit is absent globally. This LOV does not establish
    the migrator's enterprise context, which remains a server-side check.
    """
    if not name or name != name.strip():
        raise ValueError("An exact nonblank business-unit name is required.")
    if not pages:
        raise ValueError("Completed lookup pages are required.")
    rows = []
    offset = 0
    for index, page in enumerate(pages):
        items = page.get("items")
        if not isinstance(items, list) or page.get("offset") != offset:
            raise ValueError("Malformed or incomplete lookup pagination.")
        if page.get("hasMore") is not (index < len(pages) - 1):
            raise ValueError("Lookup pages must be complete and ordered.")
        if page.get("count") != len(items):
            raise ValueError("Lookup count does not match the returned items.")
        if any(not isinstance(row, dict) or row.get("BusinessUnitName") != name for row in items):
            raise ValueError("Lookup returned a different business-unit name.")
        rows.extend(items)
        offset += len(items)
        if page.get("hasMore") and not items:
            raise ValueError("Lookup pagination made no progress.")
    reason = "Exact active business unit resolved in the current access context."
    passed = False
    if not rows:
        reason = "No exact business unit resolved. Check its name and caller access; do not defer or submit."
    elif len(rows) != 1:
        reason = "Multiple business units matched. Resolve the ambiguity before submission."
    elif rows[0].get("ActiveFlag") is not True:
        reason = "The matching business unit is not confirmed active."
    elif not str(rows[0].get("BusinessUnitId") or "").isdigit():
        reason = "The matching business unit has no valid identifier."
    elif not rows[0].get("PrimaryLedgerId"):
        reason = "The matching business unit has no primary ledger for the cash-limit currency."
    else:
        passed = True
    return {"status": "PASS" if passed else "BLOCKED", "requestedName": name,
            "matchCount": len(rows), "message": reason,
            "matches": [{key: row.get(key) for key in FIELDS} for row in rows],
            "enterpriseResolution": "Still validated by the FSM migrator; this LOV exposes no enterprise ID.",
            "importAllowed": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--business-unit", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--properties", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    from fsm_task_adapter import _write_json

    repo = Path(__file__).resolve().parents[6]
    sys.path.insert(0, str(repo / "core/project-mgmt/artifact-registry-manager/scripts"))
    sys.path.insert(0, str(repo / "core/auth/fusion-oauth-authentication/scripts"))
    from project_artifact_paths import validate_artifact_path
    from fusion_auth import read_properties
    validate_artifact_path(args.output, args.project_root)
    props = read_properties(args.properties)
    if props.get("environment") != args.environment:
        raise ValueError("Configured environment differs from the requested environment.")
    name = args.business_unit
    if not name or name != name.strip():
        raise ValueError("An exact nonblank business-unit name is required.")
    pages = []
    offset = 0
    result = None
    for _ in range(20):
        query = "BusinessUnitName='" + name.replace("'", "''") + "'"
        cmd = [sys.executable, str(repo / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"),
               ENDPOINT, "--method", "GET", "--properties", str(args.properties),
               "--token-cache", "auto", "--header", "REST-Framework-Version=9",
               "--query", "q=" + query, "--query", "fields=" + ",".join(FIELDS),
               "--query", "onlyData=true", "--query", "limit=100", "--query", f"offset={offset}"]
        response = subprocess.run(cmd, capture_output=True, text=True)
        if response.returncode:
            result = {"status": "UNAVAILABLE", "requestedName": name,
                      "message": "Business-unit lookup failed. Resolve authentication/access/transport before submission.",
                      "importAllowed": False}
            break
        page = json.loads(response.stdout)
        pages.append(page)
        if page.get("hasMore") is False:
            result = evaluate_lookup(name, pages)
            break
        items = page.get("items")
        if not isinstance(items, list) or not items:
            raise ValueError("Incomplete lookup pagination.")
        offset += len(items)
    if result is None:
        raise ValueError("Lookup pagination limit reached; no complete resolution.")
    result.update(environment=args.environment, endpoint=ENDPOINT, checkedAt=datetime.now(timezone.utc).isoformat())
    output = validate_artifact_path(args.output, args.project_root)
    _write_json(output, result)
    print(json.dumps({"status": result["status"], "message": result["message"], "evidence": str(args.output)}))
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
