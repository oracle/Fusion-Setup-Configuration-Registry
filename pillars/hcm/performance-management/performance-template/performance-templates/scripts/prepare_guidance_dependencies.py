#!/usr/bin/env python3
"""Print a PM dependency-graph candidate bound to the current effective catalog.

This offline preparation does not publish a graph or write repository files.
"""

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path


PM = Path(__file__).resolve().parents[3]
REPO = PM.parents[2]
SOURCE = PM / "performance-guidance-dependencies.json"
CATALOG = REPO / "knowledge/setup-task-catalog/effective/setupTasksAll.json"
HIERARCHY = REPO / "knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json"


def _one(rows, identity):
    if len(rows) != 1:
        raise ValueError(f"catalog mismatch: {identity} requires one match; found {len(rows)}")
    return rows[0]


def prepare_graph(source, catalog_bytes, hierarchy_bytes):
    """Rebind an unpublished snapshot without mutating it or guessing occurrences."""
    catalog = json.loads(catalog_bytes)["items"]
    hierarchy = json.loads(hierarchy_bytes)["offerings"]
    candidate = copy.deepcopy(source)

    def task_identity(code):
        row = _one([row for row in catalog if row["TaskCode"] == code], code)
        if row.get("AvailableFlag") not in ("Y", True):
            raise ValueError(f"catalog mismatch: {code} is unavailable")
        return row

    for node in candidate["nodes"]:
        if not node["id"].startswith("hcm.performance-management."):
            raise ValueError("input validation: only Performance Management nodes are supported")
        for task in node["taskCallSequence"]:
            code = task["id"].removeprefix("task:")
            identity = task_identity(code)
            child = _one([row for row in node["children"] if row["id"] == task["id"]], task["id"])
            if child["taskCode"] != code:
                raise ValueError(f"input validation: inconsistent task identity for {code}")
            for dependency in task["dependsOn"]:
                task_identity(dependency.removeprefix("task:"))

            contexts = child["catalogOccurrences"]
            selected = child["selectedSequenceContext"]
            selected_index = _one([i for i, row in enumerate(contexts) if row == selected],
                                  f"{code} selected occurrence")
            rebound = []
            for context in contexts:
                offering_code = context["offeringCode"]
                area_code = context["functionalAreaCode"]
                offering = hierarchy.get(offering_code, {})
                area = offering.get("functionalAreas", {}).get(area_code, {})
                occurrence = _one([row for row in area.get("tasks", [])
                                   if row["taskShortName"] == code],
                                  f"{offering_code}/{area_code}/{code}")
                if not occurrence.get("taskListItemShortName") or not occurrence.get("displaySequence"):
                    raise ValueError(f"catalog mismatch: incomplete occurrence for {code}")
                current = dict(context)
                current.update(
                    offeringName=offering["offeringName"],
                    functionalAreaName=area["functionalAreaName"],
                    taskListItemShortName=occurrence["taskListItemShortName"],
                    displaySequence=occurrence["displaySequence"],
                )
                rebound.append(current)
            child["catalogOccurrences"] = rebound
            child["selectedSequenceContext"] = copy.deepcopy(rebound[selected_index])
            child["displaySequenceCandidates"] = list(dict.fromkeys(
                row["displaySequence"] for row in rebound
            ))
            child["displaySequence"] = task["displaySequence"] = rebound[selected_index]["displaySequence"]
            child["label"] = task["label"] = identity["TaskName"]

        node["dependencyProvenance"].update(
            catalogSha256=hashlib.sha256(catalog_bytes).hexdigest(),
            hierarchySha256=hashlib.sha256(hierarchy_bytes).hexdigest(),
        )
    return candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        candidate = prepare_graph(json.loads(SOURCE.read_bytes()), CATALOG.read_bytes(), HIERARCHY.read_bytes())
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    json.dump(candidate, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
