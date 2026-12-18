"""Read-only Learning Paths create-value checks using the existing core REST CLI.

This resolves lookup values only, not overall creation readiness or approval.
The exact FSCM connection is grounded in manage-learning-paths/references/source-review.md.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

AREA = Path(__file__).resolve().parents[1]
REPO = AREA.parents[3]
VERSION = "11.13.18.05"
BASE = f"/fscmRestApi/resources/{VERSION}"
LOOKUPS = {
    "learningItemStatus": "ORA_WLF_ELEARNING_STATUS",
    "learningItemVisibility": "ORA_WLF_SS_LI_VISIBILITY",
}


class ResolutionError(ValueError):
    def __init__(self, message, failure_class="catalog_or_metadata_mismatch"):
        super().__init__(message)
        self.failure_class = failure_class


def lookup_path(attribute):
    """Reject conflicting metadata; compact Describe uses the exact reviewed VO."""
    if not isinstance(attribute, dict) or attribute.get("name") not in LOOKUPS:
        raise ResolutionError("Unsupported Learning Paths lookup attribute.")
    lov = attribute.get("lov")
    if not isinstance(lov, dict):
        raise ResolutionError("Learning Paths LOV metadata is missing.")
    if lov.get("resourceBasePathConnection") not in (None, "FscmRestApi"):
        raise ResolutionError("LOV connection conflicts with the reviewed FSCM contract.")
    if lov.get("resourceName", lov.get("name")) not in (None, "commonLookupsLOV"):
        raise ResolutionError("Unexpected Learning Paths LOV resource.")
    mappings = lov.get("attributeMap")
    if not isinstance(mappings, list) or {"source": "LookupCode", "target": attribute["name"]} not in mappings:
        raise ResolutionError("Learning Paths LOV code mapping is missing.")
    return BASE + "/commonLookupsLOV"


def resource(payload, name):
    try:
        result = payload["Resources"][name]
        attributes = result["attributes"]
        if not isinstance(attributes, list) or not all(isinstance(a, dict) and a.get("name") for a in attributes):
            raise ValueError()
        if len({a["name"] for a in attributes}) != len(attributes):
            raise ValueError()
        return result
    except (KeyError, TypeError, ValueError):
        raise ResolutionError(f"Incomplete {name} Describe response.") from None


def active_code(row, lookup_type, code, today):
    # The child endpoint binds LookupType in its URL; Fusion omits it in the
    # detail representation. Reject a conflicting type if it is returned.
    if not isinstance(row, dict) or row.get("LookupType") not in (None, lookup_type) or row.get("LookupCode") != code:
        raise ResolutionError("Lookup detail identity does not match the requested type and code.")
    if row.get("EnabledFlag") not in ("Y", True):
        raise ResolutionError(f"{code} is disabled or enabled evidence is missing.")
    # Missing fields are not evidence of open-ended validity; explicit null is.
    for key, start in (("StartDateActive", True), ("EndDateActive", False)):
        if key not in row:
            raise ResolutionError(f"{code} validity evidence is missing: {key}.")
        raw = row[key]
        if raw is None:
            continue
        try:
            boundary = date.fromisoformat(raw)
        except (ValueError, TypeError):
            raise ResolutionError(f"{code} has an invalid {key}.") from None
        if (start and today < boundary) or (not start and today > boundary):
            raise ResolutionError(f"{code} is outside its active dates.")
    return {k: row[k] for k in ("LookupCode", "EnabledFlag", "StartDateActive", "EndDateActive")}


def resolve(reads, *, status, visibility, today=None):
    """Validate exact create codes without changing them or authorizing a load."""
    if status not in ("ORA_DRAFT", "ORA_ACTIVE"):
        raise ResolutionError("Create status must be ORA_DRAFT or ORA_ACTIVE.", "input_validation")
    if not isinstance(visibility, str) or not visibility or not all(c.isascii() and (c.isalnum() or c == "_") for c in visibility):
        raise ResolutionError("Supply an exact visibility lookup code.", "input_validation")
    today = today or datetime.now(timezone.utc).date()
    desc = resource(reads.get(f"/hcmRestApi/resources/{VERSION}/learningPaths/describe"), "learningPaths")
    attrs = {a["name"]: a for a in desc["attributes"]}
    routes = {name: lookup_path(attrs.get(name)) for name in LOOKUPS}
    lov_desc = resource(reads.get(BASE + "/commonLookupsLOV/describe"), "commonLookupsLOV")
    finders = [f for f in lov_desc.get("collection", {}).get("finders", []) if f.get("name") == "LookupTypeFinder"]
    if len(finders) != 1 or not any(a.get("name") == "LookupType" for a in finders[0].get("attributes", [])):
        raise ResolutionError("Lookup Describe does not confirm LookupTypeFinder and LookupType.")
    if not {"LookupCode", "Meaning"}.issubset(a["name"] for a in lov_desc["attributes"]):
        raise ResolutionError("Lookup Describe lacks code and meaning attributes.")
    values = {"learningItemStatus": status, "learningItemVisibility": visibility}
    evidence = {}
    for name, lookup_type in LOOKUPS.items():
        code = values[name]
        rows = reads.pages(routes[name], {"finder": f"LookupTypeFinder;LookupType={lookup_type}"})
        matches = [r for r in rows if r.get("LookupCode") == code and r.get("LookupType") == lookup_type]
        if len(matches) != 1:
            raise ResolutionError(f"{code} lookup membership is missing or ambiguous.")
        detail = reads.get(f"{BASE}/commonLookups/{lookup_type}/child/lookupCodes/{code}", {"onlyData": "true"})
        evidence[name] = active_code(detail, lookup_type, code, today)
    return {"status": "validated", "scope": "lookup_values_only", "values": values,
            "checked_on": today.isoformat(), "evidence": evidence,
            "remaining_gates": ["identity", "profile", "CAP_when_applicable", "privileges_and_provider_role",
                                "Data_Loader_and_Task_Hook", "exact_artifact_approval"]}


class CoreReads:
    """GET-only adapter; core retains origin checks, OAuth, and its one auth retry."""
    def __init__(self, *, no_proxy=False):
        self.env = os.environ.copy()
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"
        self.env["PYTHONIOENCODING"] = "utf-8"
        if no_proxy:
            self.env = {k: v for k, v in self.env.items() if not k.lower().endswith("_proxy")}
            self.env["NO_PROXY"] = "*"

    def get(self, path, query=None):
        if not path.startswith((BASE + "/", f"/hcmRestApi/resources/{VERSION}/learningPaths/describe")):
            raise ResolutionError("Unsupported lookup read path.")
        command = [sys.executable, str(REPO / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"),
                   path, "--method", "GET", "--header", "REST-Framework-Version=9",
                   "--token-cache", "auto", "--no-open-browser", "--callback-timeout", "60"]
        for key, value in (query or {}).items():
            command.extend(["--query", f"{key}={value}"])
        try:
            result = subprocess.run(command, cwd=REPO, env=self.env, capture_output=True,
                                    text=True, encoding="utf-8", timeout=120)
        except subprocess.TimeoutExpired:
            raise ResolutionError("Core lookup read timed out.", "process_timeout") from None
        except OSError:
            raise ResolutionError("Core REST client could not start.", "process_failed") from None
        if result.returncode:
            auth_failure = any(f"HTTP {code}" in result.stderr for code in (401, 403)) or "OAuth" in result.stderr
            raise ResolutionError("Core lookup read failed; no alternate route or write was attempted.",
                                  "auth/authz" if auth_failure else "Fusion_API")
        try:
            # The core auth helper may print a cache-save line before JSON.
            payload = json.loads(result.stdout[result.stdout.index("{"):])
            if not isinstance(payload, dict):
                raise ValueError()
            return payload
        except (ValueError, TypeError):
            raise ResolutionError("Core lookup read returned an invalid JSON object.") from None

    def pages(self, path, query):
        rows, offset = [], 0
        for _ in range(100):
            payload = self.get(path, {**query, "onlyData": "true", "limit": "100", "offset": str(offset)})
            items = payload.get("items")
            if not isinstance(items, list) or not all(isinstance(r, dict) for r in items) or type(payload.get("hasMore")) is not bool:
                raise ResolutionError("Incomplete lookup pagination response.")
            rows.extend(items)
            if not payload["hasMore"]:
                return rows
            if not items:
                raise ResolutionError("Lookup pagination did not advance.")
            offset += len(items)
        raise ResolutionError("Lookup pagination exceeded its bounded read limit.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", default="ORA_DRAFT")
    parser.add_argument("--visibility", required=True, help="Exact approved visibility code, for example PUBLIC.")
    parser.add_argument("--no-proxy", action="store_true")
    args = parser.parse_args()
    try:
        result = resolve(CoreReads(no_proxy=args.no_proxy), status=args.status, visibility=args.visibility)
    except ResolutionError as exc:
        print(json.dumps({"status": "blocked", "failure_class": exc.failure_class, "message": str(exc)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
