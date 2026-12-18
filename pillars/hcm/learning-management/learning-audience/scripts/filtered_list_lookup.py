#!/usr/bin/env python3
"""Resolve submitted user-group filtered-list names through target-bound hcmLists reads.

The returned ListId is lookup evidence. This adapter does not construct a loader
payload or authorize submission. The source-backed mapping is applied by prepare_criterion.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security


import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[5]
REST_CLIENT = ROOT / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
sys.path.insert(0, str(REST_CLIENT.parent))
import rest_client_common as shared

SOURCES = {
    "ORA_HCM_LIST": ("LEARNING", "WORKER_ASSIGNMENT_EXTRACT"),
    "ORA_LEARNING_RECORD_LIST": ("LEARNING_AUDIENCE", "LEARNING_RECORDS"),
}
FIELDS = "Active,ListId,ListScope,Name,ObjectName,Subscriber"
PAGE_SIZE = 25
MAX_PAGES = 100


def collection_path(path):
    """Require the active target's observed runtime prefix, not a source URL."""
    if (not isinstance(path, str) or not re.fullmatch(r"/hcmRestApi/(?:rest/[A-Za-z0-9_.-]+|resources/[0-9]+(?:\.[0-9]+)+)/hcmLists", path)
            or not path.endswith("/hcmLists") or "?" in path or "#" in path
            or ".." in path or "//" in path):
        raise ValueError("Supply the active target's observed hcmLists collection path (runtime or versioned resources).")
    return path


class SharedFilteredListReads:
    def __init__(self, properties, origin, environment, path, *, run=subprocess.run):
        self.properties = Path(properties).resolve()
        self.origin, self.environment = origin.rstrip("/"), environment
        self.path, self.run = collection_path(path), run

    def get(self, query, timeout):
        props = learning_security.checked_properties(shared.read_properties(self.properties))
        if (not self.origin or not self.environment or props.get("environment") != self.environment
                or props.get("restBaseUrl", "").rstrip("/") != self.origin):
            raise ValueError("Configured environment differs from the selected filtered-list lookup target.")
        shared.build_url(props, self.path, {})
        command = [sys.executable, str(REST_CLIENT), self.path, "--method", "GET",
                   "--properties", str(self.properties), "--header", "REST-Framework-Version=9",
                   "--timeout", str(max(1, int(timeout)))]
        for key, value in query.items():
            command += ["--query", f"{key}={value}"]
        with tempfile.TemporaryDirectory(prefix="fscr-filtered-list-read-") as folder:
            output = Path(folder) / "response.json"
            try:
                result = self.run([*command, "--output", str(output)], cwd=ROOT,
                                  capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired as error:
                raise ValueError("Filtered-list lookup timed out; no names were validated.") from error
            if result.returncode:
                raise ValueError("Filtered-list lookup failed; denied or failed reads are not empty results.")
            try:
                body = json.loads(output.read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                raise ValueError("Filtered-list lookup returned no readable JSON response.") from error
        if not isinstance(body, dict):
            raise ValueError("Filtered-list lookup returned an invalid JSON response.")
        return body


def collect(get, source_type, *, clock=time.monotonic):
    if source_type not in SOURCES:
        raise ValueError("Unsupported filtered-list source type.")
    subscriber, object_name = SOURCES[source_type]
    finder = f"findByWord;Subscriber={subscriber},ObjectName={object_name}"
    started, offset, items = clock(), 0, []
    for _ in range(MAX_PAGES):
        remaining = 120 - (clock() - started)
        if remaining <= 0:
            raise ValueError("Filtered-list lookup exceeded its time limit; names remain unvalidated.")
        body = get({"finder": finder, "fields": FIELDS, "limit": PAGE_SIZE, "offset": offset},
                   min(60, remaining))
        page = body.get("items") if isinstance(body, dict) else None
        if (not isinstance(page, list) or type(body.get("hasMore")) is not bool
                or type(body.get("offset")) is not int or body["offset"] != offset
                or len(page) > PAGE_SIZE or any(not isinstance(row, dict) for row in page)):
            raise ValueError("Filtered-list response has incomplete or invalid pagination; names remain unvalidated.")
        items.extend(page)
        if not body["hasMore"]:
            return items
        if not page:
            raise ValueError("Filtered-list response has an empty nonterminal page; names remain unvalidated.")
        offset += len(page)
    raise ValueError("Filtered-list lookup reached its page limit; names remain unvalidated.")


def resolve(intake, get, *, target=None):
    """Match each expanded name in its corresponding complete source collection."""
    criteria = intake.get("unresolved_participant_criteria") if isinstance(intake, dict) else None
    if not isinstance(criteria, list):
        raise ValueError("Supply parsed spreadsheet criteria.")
    if any(not isinstance(row, dict) for row in criteria):
        raise ValueError("Parsed participant criteria must be objects.")
    selected = [row for row in criteria if row.get("sourceType") in SOURCES]
    responses = {source: collect(get, source) for source in {row["sourceType"] for row in selected}}
    results = []
    for row in selected:
        source = row["sourceType"]
        expected_subscriber, expected_object = SOURCES[source]
        name = row.get("filtered_list_name")
        rule = row.get("rule_name")
        if (not isinstance(name, str) or not name.strip()
                or not isinstance(rule, str) or not rule.strip()):
            raise ValueError("Each filtered-list criterion requires a nonblank name.")
        matches = [item for item in responses[source]
                   if item.get("Name") is not None and str(item["Name"]).strip() == name.strip()
                   and item.get("Subscriber") == expected_subscriber
                   and item.get("ObjectName") == expected_object]
        location = row.get("provenance", {}).get("row")
        label = f"Members row {location} filtered list {name!r}"
        if len(matches) != 1:
            raise ValueError(f"{label}: expected one exact match in the corresponding endpoint; found {len(matches)}.")
        match = matches[0]
        list_id = match.get("ListId")
        if (match.get("Active") != "Y" or not isinstance(list_id, str)
                or not list_id.isdecimal() or len(list_id) > 18):
            raise ValueError(f"{label}: the matched list is inactive or has no valid ListId.")
        if row.get("rule_name_derived") is True:
            rule = match["Name"]
        results.append({"row_ref": row["row_ref"], "parent_ref": row["parent_ref"],
                        "sourceType": source, "filtered_list_name": match["Name"],
                        "rule_name": rule, "ListId": list_id,
                        "provenance": row["provenance"], "status": "name_validated",
                        "input": ({key: row[key] for key in ("sourceType", "filtered_list_name", "rule_name")}
                                  if row.get("provenance", {}).get("sheet") == "Changes" else dict(row)),
                        "list": dict(match), "target": target,
                        "checked_at": datetime.now(timezone.utc).isoformat(),
                        "source_mapping": {"sourceType": source, "ListId": list_id,
                                           "sourceId": list_id, "source_ref": SOURCE_CONTRACT}})
    return {"status": "filtered_list_names_validated", "results": results,
            "count": len(results), "payload_mapping_verified": bool(results) and target is not None}


SOURCE_CONTRACT = "learning-audience.filtered-list-source.v1"


def prepare_criterion(item, evidence, *, target, now=None):
    """Validate fresh target/input-bound lookup evidence and map ListId losslessly.

    Shared by new-group and Changes preparation; does not validate live loader
    metadata, parent linkage or approve execution.
    """
    if (not isinstance(target, dict) or not target.get("origin") or not target.get("environment")
            or evidence.get("target") != target or evidence.get("input") != item):
        raise ValueError("Filtered-list evidence must match the selected target and input.")
    try:
        age = ((now or datetime.now(timezone.utc)) - datetime.fromisoformat(evidence["checked_at"])).total_seconds()
    except (KeyError, TypeError, ValueError):
        raise ValueError("Filtered-list evidence requires a valid check time.") from None
    if age < -60 or age > 1800:
        raise ValueError("Filtered-list evidence is stale; resolve the list again.")
    source = item.get("sourceType")
    if source not in SOURCES or item.get("role", "participantCriteria") != "participantCriteria":
        raise ValueError("Filtered lists are supported only for participants.")
    match, mapping = evidence.get("list", {}), evidence.get("source_mapping", {})
    list_id = match.get("ListId")
    if (not isinstance(list_id, str) or not re.fullmatch(r"[0-9]{1,18}", list_id)
            or match.get("Active") != "Y"
            or str(match.get("Name", "")).strip() != str(item.get("filtered_list_name", "")).strip()
            or not str(item.get("filtered_list_name", "")).strip()
            or (match.get("Subscriber"), match.get("ObjectName")) != SOURCES[source]
            or mapping != {"sourceType": source, "ListId": list_id, "sourceId": list_id,
                           "source_ref": SOURCE_CONTRACT}):
        raise ValueError("Require exact active list identity and source-backed ListId-to-sourceId mapping.")
    return {"sourceType": source, "sourceId": list_id, "RestAction": "POST"}


def prepare_children(intake, evidence, *, target):
    """Prepare list children for new groups, preserving input ownership."""
    rows = intake.get("unresolved_participant_criteria", [])
    results = evidence.get("results", [])
    if len(rows) != len(results) or len({r["row_ref"] for r in rows}) != len(rows):
        raise ValueError("Resolve every filtered-list input exactly once.")
    roots = {r["row_ref"] for r in intake["roots"]}
    children, seen = [], set()
    for item, resolved in zip(rows, results):
        if item.get("parent_ref") not in roots:
            raise ValueError("Filtered-list input requires an intended group.")
        values = prepare_criterion(item, resolved, target=target)
        identity = (item["parent_ref"], values["sourceType"], values["sourceId"])
        if identity in seen:
            raise ValueError("Duplicate filtered-list criterion.")
        seen.add(identity)
        children.append({"row_ref": item["row_ref"], "parent_ref": item["parent_ref"],
                         "section": "participantCriteria", "values": values})
    return children


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Private filled XLSX workbook")
    parser.add_argument("--attachment", type=Path, action="append", default=[],
                        help="Register a private file referenced by a participant person list; repeat for multiple attachments.")
    parser.add_argument("--properties", required=True, type=Path)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--collection-path", required=True)
    args = parser.parse_args(argv)
    try:
        from user_group_spreadsheet import parse_spreadsheet
        intake = parse_spreadsheet(args.input, attachments=args.attachment)
        reader = SharedFilteredListReads(args.properties, args.origin, args.environment,
                                         args.collection_path)
        result = resolve(intake, reader.get, target={"origin": reader.origin, "environment": reader.environment})
        result["target"] = {"origin": reader.origin, "environment": reader.environment}
        print(json.dumps(result))
        return 0
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "blocked", "failure_class": "input_validation",
                          "message": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
