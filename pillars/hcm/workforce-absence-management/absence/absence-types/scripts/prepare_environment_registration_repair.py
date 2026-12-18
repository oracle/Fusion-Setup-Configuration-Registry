#!/usr/bin/env python3
"""Prepare an offline, environment-bound absenceTypes registration repair.

The helper never contacts APEX or Fusion. It combines a complete generated
``registerBusinessObject`` action payload with a fresh target component read,
then rewrites only business-object and parent IDs to the target-native values.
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


class RepairCandidateError(ValueError):
    """Raised when the repair candidate cannot be prepared safely."""


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _json_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _pretty_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _local_path(path: Path) -> Path:
    """Reject caller-controlled links before resolving an artifact path."""
    path = Path(path)
    if ".." in path.parts:
        raise RepairCandidateError("Artifact paths must not contain parent traversal")
    path = path.absolute()
    for part in reversed((path, *path.parents)):
        if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            if str(part) in {"/tmp", "/var"} and part.resolve() == Path("/private") / part.name:
                continue
            raise RepairCandidateError("Artifact paths must not contain symbolic links")
    return path.resolve()


def _atomic_write(path: Path, content: bytes) -> None:
    path = _local_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        dir=path.parent, prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary_name, path)  # Atomic create: never overwrite an existing candidate.
        os.unlink(temporary_name)
    except BaseException:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def _required_string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RepairCandidateError(f"{field} must be a non-empty string")
    return value


def _publication_rows(action: dict[str, Any]) -> dict[str, dict[str, Any]]:
    payload = action.get("jsonPayload")
    if not isinstance(payload, dict):
        raise RepairCandidateError("action must contain an object jsonPayload")

    by_discriminator: dict[str, dict[str, Any]] = {}
    for group_name, group_rows in payload.items():
        if not isinstance(group_rows, list) or len(group_rows) != 1:
            raise RepairCandidateError(
                f"jsonPayload.{group_name} must contain exactly one component"
            )
        component = group_rows[0]
        if not isinstance(component, dict):
            raise RepairCandidateError(f"jsonPayload.{group_name}[0] must be an object")
        business_object = component.get("hrc_dl_business_objects")
        if not isinstance(business_object, dict):
            raise RepairCandidateError(
                f"jsonPayload.{group_name}[0] must contain hrc_dl_business_objects"
            )
        discriminator = _required_string(
            business_object.get("bus_obj_file_discriminator"),
            f"jsonPayload.{group_name}.bus_obj_file_discriminator",
        )
        if discriminator in by_discriminator:
            raise RepairCandidateError(f"duplicate discriminator: {discriminator}")
        by_discriminator[discriminator] = business_object

    expected = set(EXPECTED_PARENTS)
    actual = set(by_discriminator)
    if actual != expected:
        raise RepairCandidateError(
            "publication discriminator mismatch; "
            f"missing={sorted(expected - actual)}, unexpected={sorted(actual - expected)}"
        )

    for discriminator, parent_discriminator in EXPECTED_PARENTS.items():
        business_object = by_discriminator[discriminator]
        actual_parent = business_object.get("parent_bus_obj_file_discriminator")
        if actual_parent != parent_discriminator:
            raise RepairCandidateError(
                f"{discriminator}.parent_bus_obj_file_discriminator must be "
                f"{parent_discriminator!r}, found {actual_parent!r}"
            )
    return by_discriminator


def _target_ids(live: dict[str, Any]) -> dict[str, str]:
    items = live.get("items")
    if not isinstance(items, list):
        raise RepairCandidateError("live component read must contain an items array")

    result: dict[str, str] = {}
    seen_ids: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            raise RepairCandidateError("every live component must be an object")
        discriminator = _required_string(
            item.get("BusObjFileDiscriminator"), "BusObjFileDiscriminator"
        )
        business_object_id = _required_string(
            item.get("BusinessObjectId"), f"{discriminator}.BusinessObjectId"
        )
        if discriminator in result:
            raise RepairCandidateError(f"duplicate live discriminator: {discriminator}")
        if business_object_id in seen_ids:
            raise RepairCandidateError(f"duplicate live BusinessObjectId: {business_object_id}")
        result[discriminator] = business_object_id
        seen_ids.add(business_object_id)

    expected = set(EXPECTED_PARENTS)
    actual = set(result)
    if actual != expected:
        raise RepairCandidateError(
            "live discriminator mismatch; "
            f"missing={sorted(expected - actual)}, unexpected={sorted(actual - expected)}"
        )
    return result


def build_candidate(
    source_action: dict[str, Any], live_components: dict[str, Any]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    source_rows = _publication_rows(source_action)
    target_ids = _target_ids(live_components)
    candidate = deepcopy(source_action)
    candidate_rows = _publication_rows(candidate)
    changes: list[dict[str, Any]] = []

    for discriminator, parent_discriminator in EXPECTED_PARENTS.items():
        source_row = source_rows[discriminator]
        candidate_row = candidate_rows[discriminator]
        target_id = target_ids[discriminator]
        if source_row.get("business_object_id") != target_id:
            changes.append(
                {
                    "component": discriminator,
                    "field": "business_object_id",
                    "before": source_row.get("business_object_id"),
                    "after": target_id,
                }
            )
        candidate_row["business_object_id"] = target_id

        target_parent_id = (
            target_ids[parent_discriminator] if parent_discriminator else None
        )
        if source_row.get("parent_business_object_id") != target_parent_id:
            changes.append(
                {
                    "component": discriminator,
                    "field": "parent_business_object_id",
                    "before": source_row.get("parent_business_object_id"),
                    "after": target_parent_id,
                }
            )
        candidate_row["parent_business_object_id"] = target_parent_id
        candidate_row["parent_bus_obj_file_discriminator"] = parent_discriminator

    _publication_rows(candidate)
    return candidate, changes


def prepare(
    source_path: Path,
    live_components_path: Path,
    output_dir: Path,
    *,
    environment: str,
) -> dict[str, Any]:
    source_path = _local_path(source_path)
    live_components_path = _local_path(live_components_path)
    output_dir = _local_path(output_dir)
    try:
        source_bytes = source_path.read_bytes()
        source_action = json.loads(source_bytes)
        live_bytes = live_components_path.read_bytes()
        live_components = json.loads(live_bytes)
    except (OSError, json.JSONDecodeError) as exc:
        raise RepairCandidateError(f"unable to read repair inputs: {exc}") from exc
    if not isinstance(source_action, dict) or not isinstance(live_components, dict):
        raise RepairCandidateError("repair inputs must be JSON objects")

    candidate, changes = build_candidate(source_action, live_components)
    candidate_bytes = _json_bytes(candidate)
    canonical_source_bytes = _json_bytes(source_action)
    semantic_diff = {
        "operation": "publish-registration",
        "scope": "environment-bound-id-repair",
        "environment": environment,
        "component_count": len(EXPECTED_PARENTS),
        "parent_relationship_count": len(EXPECTED_PARENTS) - 1,
        "changed_field_count": len(changes),
        "changes": changes,
        "preserved_fields": "all fields except business_object_id and parent_business_object_id",
    }
    receipt = {
        "environment": environment,
        "source": {
            "file": str(source_path),
            "bytes": len(source_bytes),
            "sha256": _sha256(source_bytes),
        },
        "live_components": {
            "file": str(live_components_path),
            "bytes": len(live_bytes),
            "sha256": _sha256(live_bytes),
        },
        "candidate": {
            "file": "target-bound-registration-action.json",
            "bytes": len(candidate_bytes),
            "sha256": _sha256(candidate_bytes),
        },
        "canonical_source_snapshot": {
            "file": "canonical-source-action.json",
            "bytes": len(canonical_source_bytes),
            "sha256": _sha256(canonical_source_bytes),
        },
        "validated": {
            "component_count": len(EXPECTED_PARENTS),
            "parent_relationship_count": len(EXPECTED_PARENTS) - 1,
            "target_native_id_count": len(EXPECTED_PARENTS),
            "changed_field_count": len(changes),
        },
        "approval": {
            "status": "not-approved",
            "publication_performed": False,
        },
    }

    files = {
        "target-bound-registration-action.json": candidate_bytes,
        "canonical-source-action.json": canonical_source_bytes,
        "target-live-components-snapshot.json": live_bytes,
        "semantic-diff.json": _pretty_bytes(semantic_diff),
        "receipt.json": _pretty_bytes(receipt),
    }
    for filename in files:
        destination = _local_path(output_dir / filename)
        if destination.exists():
            raise RepairCandidateError("Registration artifact already exists; use a fresh output directory")
    for filename, content in files.items():
        _atomic_write(output_dir / filename, content)
    return receipt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Prepare an offline target-bound absenceTypes registration repair "
            "without publishing it."
        )
    )
    parser.add_argument("source", type=Path, help="complete generated action JSON")
    parser.add_argument(
        "--live-components", type=Path, required=True, help="fresh target component JSON"
    )
    parser.add_argument("--environment", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        receipt = prepare(
            args.source,
            args.live_components,
            args.output_dir,
            environment=args.environment,
        )
    except RepairCandidateError as exc:
        raise SystemExit(f"error: {exc}") from exc
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
