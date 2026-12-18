"""Staged, offline Learning Resources gate; does not grant execution approval."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import foundation_assessment as foundation

EARLY = {"functional_access", "resource_dff", "set_filtering", "redwood_enablement"}


def check(context, assessment, root, resource, *, delivery=None, now=None):
    now = now or datetime.now(timezone.utc)
    result = foundation.evaluate(context, assessment, root, now=now)
    foundation.require(resource in foundation.RESOURCES, "Unsupported resource")
    rows = {r["rowId"] for r in context["rows"] if r["resourceType"] == resource}
    foundation.require(rows, "Resource is outside current request")
    deferred_access = set()
    pending_rows = set()
    for obs in assessment["observations"]:
        if obs["dependency"] in EARLY and rows.intersection(obs["rowIds"]):
            foundation.require(
                (now - foundation.timestamp(obs["observedAt"])).total_seconds() <= 3600,
                "Prerequisites expired; reassess")
            if obs["dependency"] == "functional_access":
                paths = foundation.verify_evidence(obs["evidenceRefs"], Path(root).resolve())
                for path in paths:
                    foundation.require(foundation.load_json(path).get("resourceType") == resource,
                                       "Access evidence resource mismatch")
                if obs["outcome"] != "satisfied" and foundation.verify_functional_access_evidence(
                        obs, paths, context, pre_intake=True):
                    deferred_access.update((row, obs["scope"]) for row in obs["rowIds"])
                    evidence = foundation.load_json(paths[0])
                    pending_rows.update(v["rowId"] for v in evidence["personVisibility"] if v["status"] == "missing")
    issues = [i for i in result["issues"] if i["rowId"] in rows and i["dependency"] in EARLY
              and not (i["dependency"] == "functional_access"
                       and (i["rowId"], i["scope"]) in deferred_access)]
    foundation.require(not issues, "Security, DFF, Set or page prerequisites are incomplete")
    if delivery is not None:
        foundation.identity(delivery, context)
        foundation.require(delivery.get("resourceType") == resource, "Template resource mismatch")
        foundation.require(delivery.get("contextFingerprint") == foundation.fingerprint(context),
                           "Template context changed")
        foundation.require(delivery.get("assessmentFingerprint") == foundation.fingerprint(assessment),
                           "Template assessment changed")
        foundation.require(delivery.get("presented") is True and foundation.text(delivery.get("messageRef")),
                           "Template must be presented to the user")
        foundation.require(foundation.timestamp(context["observedAfter"]) <=
                           foundation.timestamp(delivery.get("presentedAt")) <= now,
                           "Invalid template presentation time")
        paths = foundation.verify_evidence(delivery.get("evidenceRefs"), Path(root).resolve())
        foundation.require(len(paths) == 1 and paths[0].suffix.lower() == ".xlsx",
                           "One generated Excel template is required")
    return {"status": "passed", "resourceType": resource,
            "notices": [n for n in result["notices"] if n["rowId"] in rows],
            "pendingPersonRowIds": sorted(rows & pending_rows),
            "stage": "template_delivered" if delivery is not None else "prerequisites",
            "executionAuthorized": False}


def add_arguments(parser):
    parser.add_argument("--context", required=True)
    parser.add_argument("--assessment", required=True)
    parser.add_argument("--evidence-root", required=True)


def from_args(args, resource, delivery=None):
    return check(foundation.load_json(args.context), foundation.load_json(args.assessment),
                 args.evidence_root, resource, delivery=delivery)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    parser.add_argument("--resource", required=True, choices=sorted(foundation.RESOURCES))
    parser.add_argument("--delivery", required=True)
    args = parser.parse_args()
    try:
        result = from_args(args, args.resource, foundation.load_json(args.delivery))
    except (ValueError, KeyError, TypeError, OSError):
        print(json.dumps({"status": "blocked", "message": "Missing, invalid or stale prerequisite/template evidence",
                          "executionAuthorized": False}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
