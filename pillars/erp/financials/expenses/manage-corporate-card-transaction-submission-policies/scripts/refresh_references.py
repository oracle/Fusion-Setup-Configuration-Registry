"""Capture both read-only target reference collections for this policy task."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from policy_runtime import TASK, digest, lookup_options, open_package, publish_json
from project_paths import active_project, project_path

API = "/fscmRestApi/resources/11.13.18.05/"
BU_PATH = API + "finBusinessUnitsLOV"
LOOKUP_PATH = API + "standardLookups/EXM_ENABLE_AGE_LIMIT/child/lookupCodes"
BU_FIELDS = "BusinessUnitId,BusinessUnitName,ActiveFlag"
LOOKUP_FIELDS = "LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive"


def collection(get_page, path, fields):
    records = []
    for _ in range(100):
        offset = len(records)
        response = get_page(path, {"fields": fields, "onlyData": "true",
                                   "limit": "100", "offset": str(offset)})
        items = response.get("items")
        if (not isinstance(items, list) or response.get("count") != len(items)
                or response.get("offset") != offset or type(response.get("hasMore")) is not bool
                or any(not isinstance(item, dict) for item in items)):
            raise ValueError("Reference response pagination is incomplete or invalid.")
        records.extend(items)
        if not response["hasMore"]:
            return records
        if not items:
            raise ValueError("The target returned an empty continuing reference page.")
    raise ValueError("Reference collection exceeded the supported page limit.")


def capture(client, profile, baseline, environment):
    now = datetime.now(timezone.utc)
    if baseline is not None:
        open_package(baseline, environment=environment, now=now)
    token = client.get_access_token(profile, token_cache="auto", open_browser=False)

    def get_page(endpoint, query):
        url = client.build_url(profile, endpoint, query)
        content, _, status = client.request_bytes(profile, url, method="GET", access_token=token,
                                                  headers={"REST-Framework-Version": "9"},
                                                  json_body=None, timeout=45)
        if status != 200:
            raise ValueError("Reference service did not return a complete successful response.")
        return json.loads(content)

    units = collection(get_page, BU_PATH, BU_FIELDS)
    lookup = collection(get_page, LOOKUP_PATH, LOOKUP_FIELDS)
    lookup_options(units, lookup, now.date())
    return {
        "task_code": TASK,
        "environment": environment,
        "captured_at": now.isoformat(),
        "baseline_sha256": digest(baseline) if baseline is not None else None,
        "complete": True,
        "business_units": [{key: row[key] for key in BU_FIELDS.split(",")} for row in units],
        "enforcement_lookup": [{key: row[key] for key in LOOKUP_FIELDS.split(",")} for row in lookup],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--properties", type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[6]
    sys.path.insert(0, str(repo / "core/fusion-api/rest-api-client/scripts"))
    import rest_client_common as client

    try:
        project = active_project(args.project_id)
        output = project_path(args.output, project, "artifacts")
        baseline = project_path(args.baseline, project, "exports", existing=True).read_bytes() if args.baseline else None
        profile = client.read_properties(args.properties)
        origin = urlsplit(profile.get("restBaseUrl", ""))
        if (profile.get("environment") != args.environment or origin.scheme != "https"
                or not origin.hostname or origin.username or origin.password
                or origin.port not in (None, 443) or origin.path not in ("", "/")
                or origin.query or origin.fragment):
            raise ValueError("Select the approved environment and its configured HTTPS profile.")
        snapshot = capture(client, profile, baseline, args.environment)
        publish_json(output, snapshot)
    except client.FusionHttpError as error:
        print(f"Reference read failed with HTTP {error.status_code}. No snapshot was published.", file=sys.stderr)
        return 2
    except (RuntimeError, OSError, ValueError, KeyError, TypeError):
        print("Reference collection failed. Check target profile, access, evidence, and output path.", file=sys.stderr)
        return 2
    print("Captured both complete reference collections.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
