#!/usr/bin/env python3
"""Prepare immutable APEX absenceTypes registration save candidates.

This helper is deliberately offline.  It validates a complete
GET_ADF_BOSS_CONFIG response and writes review artifacts only; it never calls
APEX or Fusion and never performs a save or publication.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any


EXPECTED_PARENTS: dict[str, str | None] = {
    "absenceTypes": None,
    "absenceTypeDDFs": "absenceTypes",
    "absenceTypeDFFs": "absenceTypes",
    "absenceTypeRegions": "absenceTypes",
    "absenceTypeRegionUsages": "absenceTypeRegions",
    "absenceUsageRules": "absenceTypeRegionUsages",
    "certifications": "absenceTypes",
    "events": "absenceTypes",
    "plans": "absenceTypes",
    "reasons": "absenceTypes",
}


class CandidateError(ValueError):
    """Raised when the source cannot safely produce a candidate."""


def _required_string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CandidateError(f"{field} must be a non-empty string")
    return value


def _resource_name(resource: dict[str, Any]) -> str:
    return _required_string(resource.get("resourceName"), "resourceName")


def validate_source(source: dict[str, Any]) -> tuple[list[dict[str, Any]], str]:
    if source.get("status") != "SUCCESS":
        raise CandidateError("source status must be SUCCESS")

    resources = source.get("resources")
    if not isinstance(resources, list):
        raise CandidateError("resources must be an array")
    if len(resources) != len(EXPECTED_PARENTS):
        raise CandidateError(
            f"expected {len(EXPECTED_PARENTS)} resources, found {len(resources)}"
        )
    if any(not isinstance(resource, dict) for resource in resources):
        raise CandidateError("every resource must be an object")

    by_name: dict[str, dict[str, Any]] = {}
    by_id: dict[str, dict[str, Any]] = {}
    for resource in resources:
        name = _resource_name(resource)
        resource_id = _required_string(
            resource.get("businessObjectId"), f"{name}.businessObjectId"
        )
        if name in by_name:
            raise CandidateError(f"duplicate resourceName: {name}")
        if resource_id in by_id:
            raise CandidateError(f"duplicate businessObjectId: {resource_id}")
        by_name[name] = resource
        by_id[resource_id] = resource

    actual_names = set(by_name)
    expected_names = set(EXPECTED_PARENTS)
    if actual_names != expected_names:
        missing = sorted(expected_names - actual_names)
        unexpected = sorted(actual_names - expected_names)
        raise CandidateError(
            f"resource discriminator mismatch; missing={missing}, unexpected={unexpected}"
        )

    for name, expected_parent_name in EXPECTED_PARENTS.items():
        resource = by_name[name]
        actual_parent_id = resource.get("parentBusinessObjectId")
        if expected_parent_name is None:
            if actual_parent_id not in (None, ""):
                raise CandidateError(
                    f"{name}.parentBusinessObjectId must be null or empty"
                )
            continue
        expected_parent_id = by_name[expected_parent_name]["businessObjectId"]
        if actual_parent_id != expected_parent_id:
            raise CandidateError(
                f"{name}.parentBusinessObjectId must equal the source ID for "
                f"{expected_parent_name} ({expected_parent_id}), found {actual_parent_id!r}"
            )

    root = by_name["absenceTypes"]
    attributes = root.get("attributes")
    if not isinstance(attributes, list):
        raise CandidateError("absenceTypes.attributes must be an array")
    map_event_matches = [
        attribute
        for attribute in attributes
        if isinstance(attribute, dict) and attribute.get("name") == "MapEventTypeCode"
    ]
    if len(map_event_matches) != 1:
        raise CandidateError(
            "absenceTypes must contain exactly one MapEventTypeCode attribute"
        )
    map_event = map_event_matches[0]
    for field in ("excludeFlag", "excludeInPayloadFlag"):
        if map_event.get(field) not in ("Y", "N"):
            raise CandidateError(f"MapEventTypeCode.{field} must be Y or N")

    return resources, root["businessObjectId"]


def build_payload(resources: list[dict[str, Any]], root_id: str) -> dict[str, Any]:
    return {
        "rootBusinessObjectId": root_id,
        "selectedNodeId": root_id,
        "resources": deepcopy(resources),
    }


def _map_event(payload: dict[str, Any]) -> dict[str, Any]:
    root = next(
        resource
        for resource in payload["resources"]
        if resource.get("resourceName") == "absenceTypes"
    )
    return next(
        attribute
        for attribute in root["attributes"]
        if attribute.get("name") == "MapEventTypeCode"
    )


def json_bytes(value: Any) -> bytes:
    """Match JSON.stringify-style compact UTF-8 bytes for approval hashing."""

    return json.dumps(
        value, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _local_path(path: Path) -> Path:
    """Reject caller-controlled links before resolving an artifact path."""
    path = Path(path)
    if ".." in path.parts:
        raise CandidateError("Artifact paths must not contain parent traversal")
    path = path.absolute()
    for part in reversed((path, *path.parents)):
        if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            # Preserve only the standard macOS temporary-directory aliases.
            if str(part) in {"/tmp", "/var"} and part.resolve() == Path("/private") / part.name:
                continue
            raise CandidateError("Artifact paths must not contain symbolic links")
    return path.resolve()


def _atomic_write(path: Path, content: bytes) -> None:
    path = _local_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(
        dir=path.parent, prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temp_name, path)  # Atomic create: never overwrite an existing candidate.
        os.unlink(temp_name)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def _pretty_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def prepare(
    source_path: Path,
    output_dir: Path,
    *,
    exclude_from_dat: str,
    exclude_in_payload: str,
    artifact_prefix: str = "stage-a",
) -> dict[str, Any]:
    source_path = _local_path(source_path)
    output_dir = _local_path(output_dir)
    if exclude_from_dat not in {"Y", "N"} or exclude_in_payload not in {"Y", "N"}:
        raise CandidateError("MapEventTypeCode exclusion flags must be Y or N")
    try:
        source_bytes = source_path.read_bytes()
        source = json.loads(source_bytes)
    except (OSError, json.JSONDecodeError) as exc:
        raise CandidateError(f"unable to read complete source: {exc}") from exc
    if not isinstance(source, dict):
        raise CandidateError("complete source must be a JSON object")

    resources, root_id = validate_source(source)
    baseline = build_payload(resources, root_id)
    candidate = deepcopy(baseline)
    before_attribute = deepcopy(_map_event(baseline))
    candidate_attribute = _map_event(candidate)
    candidate_attribute["excludeFlag"] = exclude_from_dat
    candidate_attribute["excludeInPayloadFlag"] = exclude_in_payload
    after_attribute = deepcopy(candidate_attribute)

    baseline_bytes = json_bytes(baseline)
    candidate_bytes = json_bytes(candidate)
    changed_fields = [
        {
            "path": f"resources[absenceTypes].attributes[MapEventTypeCode].{field}",
            "before": before_attribute[field],
            "after": after_attribute[field],
        }
        for field in ("excludeFlag", "excludeInPayloadFlag")
        if before_attribute[field] != after_attribute[field]
    ]
    semantic_diff = {
        "operation": "stage-source-only",
        "resource": "absenceTypes",
        "attribute": "MapEventTypeCode",
        "changed_field_count": len(changed_fields),
        "changes": changed_fields,
        "unchanged_resource_count": len(resources),
        "hierarchy_relationship_count": len(EXPECTED_PARENTS) - 1,
    }

    if not artifact_prefix or any(
        character not in "abcdefghijklmnopqrstuvwxyz0123456789-"
        for character in artifact_prefix
    ):
        raise CandidateError(
            "artifact_prefix must contain only lowercase letters, digits, and hyphens"
        )

    candidate_name = f"{artifact_prefix}-candidate.json"
    diff_name = f"{artifact_prefix}-semantic-diff.json"
    receipt_name = f"{artifact_prefix}-receipt.json"
    files = {
        "apex-current-save-payload.json": baseline_bytes,
        candidate_name: candidate_bytes,
        diff_name: _pretty_bytes(semantic_diff),
    }
    receipt = {
        "source": {
            "file": str(source_path),
            "bytes": len(source_bytes),
            "sha256": _sha256(source_bytes),
        },
        "baseline": {
            "file": "apex-current-save-payload.json",
            "bytes": len(baseline_bytes),
            "sha256": _sha256(baseline_bytes),
        },
        "candidate": {
            "file": candidate_name,
            "bytes": len(candidate_bytes),
            "sha256": _sha256(candidate_bytes),
        },
        "semantic_diff": {
            "file": diff_name,
            "changed_field_count": len(changed_fields),
        },
        "validated": {
            "rootBusinessObjectId": root_id,
            "resource_count": len(resources),
            "parent_relationship_count": len(EXPECTED_PARENTS) - 1,
        },
    }
    files[receipt_name] = _pretty_bytes(receipt)
    # Detect a collision anywhere in the set before publishing the first file.
    for name in files:
        destination = _local_path(output_dir / name)
        if destination.exists():
            raise CandidateError("Registration artifact already exists; use a fresh output directory")
    for name, content in files.items():
        _atomic_write(output_dir / name, content)
    return receipt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Validate a complete absenceTypes APEX source and prepare immutable "
            "Stage A or Stage B review artifacts without saving or publishing."
        )
    )
    parser.add_argument("source", type=Path, help="GET_ADF_BOSS_CONFIG JSON file")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--map-event-exclude-from-dat", choices=("Y", "N"), required=True
    )
    parser.add_argument(
        "--map-event-exclude-in-payload", choices=("Y", "N"), required=True
    )
    parser.add_argument(
        "--artifact-prefix",
        default="stage-a",
        help="lowercase artifact filename prefix (default: stage-a)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        receipt = prepare(
            args.source,
            args.output_dir,
            exclude_from_dat=args.map_event_exclude_from_dat,
            exclude_in_payload=args.map_event_exclude_in_payload,
            artifact_prefix=args.artifact_prefix,
        )
    except CandidateError as exc:
        raise SystemExit(f"error: {exc}") from exc
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
