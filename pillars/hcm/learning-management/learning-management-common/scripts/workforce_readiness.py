"""Normalize aggregate workforce evidence for Oracle Learning readiness.

This module is deliberately transport-neutral.  The owning workforce provider
collects complete, current observations and this helper validates and summarizes
them without retaining person-level data.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path


WORKER_TYPES = ("employee", "contingent_worker", "nonworker")


class WorkforceReadinessError(ValueError):
    """The supplied provider evidence is incomplete or unsafe to summarize."""


def _timestamp(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise WorkforceReadinessError("checkedAt is required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise WorkforceReadinessError("checkedAt must be an ISO timestamp") from exc
    if parsed.tzinfo is None:
        raise WorkforceReadinessError("checkedAt requires an explicit timezone")
    return value


def summarize(evidence: dict) -> dict:
    """Return aggregate readiness without copying any person-level records."""
    if not isinstance(evidence, dict):
        raise WorkforceReadinessError("Evidence must be an object")
    allowed = {
        "environmentRef", "provider", "checkedAt", "complete", "authorized",
        "counts", "errors",
    }
    if set(evidence) - allowed:
        raise WorkforceReadinessError("Evidence contains unsupported fields")
    environment = evidence.get("environmentRef")
    provider = evidence.get("provider")
    if not isinstance(environment, str) or not environment.strip():
        raise WorkforceReadinessError("environmentRef is required")
    if not isinstance(provider, str) or not provider.strip():
        raise WorkforceReadinessError("provider is required")
    checked_at = _timestamp(evidence.get("checkedAt"))
    errors = evidence.get("errors", [])
    if not isinstance(errors, list) or not all(isinstance(item, str) for item in errors):
        raise WorkforceReadinessError("errors must be a list of strings")

    authorized = evidence.get("authorized")
    complete = evidence.get("complete")
    if type(authorized) is not bool or type(complete) is not bool:
        raise WorkforceReadinessError("authorized and complete must be booleans")

    base = {
        "environmentRef": environment,
        "provider": provider,
        "checkedAt": checked_at,
        "storesPersonData": False,
    }
    if not authorized:
        return {
            **base,
            "status": "unverified",
            "reason": "The workforce provider could not read the required aggregate scope.",
            "counts": None,
            "nextAction": "Resolve read access and repeat the aggregate workforce check.",
            "errors": errors,
        }
    if not complete:
        return {
            **base,
            "status": "unverified",
            "reason": "The workforce provider did not complete the requested population.",
            "counts": None,
            "nextAction": "Complete bounded pagination or use an authoritative aggregate count.",
            "errors": errors,
        }

    counts = evidence.get("counts")
    if not isinstance(counts, dict) or set(counts) != set(WORKER_TYPES):
        raise WorkforceReadinessError("counts must contain all supported worker types")
    for name, count in counts.items():
        if type(count) is not int or count < 0:
            raise WorkforceReadinessError(f"Invalid {name} count")
    total = sum(counts.values())
    return {
        **base,
        "status": "detected" if total else "not_detected",
        "reason": (
            "Active workers were detected."
            if total
            else "No active workers were returned by the complete aggregate check."
        ),
        "counts": {name: counts[name] for name in WORKER_TYPES},
        "total": total,
        "nextAction": (
            "Continue with the selected Learning readiness checks."
            if total
            else "Confirm the workforce population and effective-date criteria before Learning setup."
        ),
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize aggregate workforce readiness evidence")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = summarize(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, WorkforceReadinessError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
