"""Produce a delivery-aware Oracle Learning catalog modeling recommendation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


AVAILABLE = {"catalog_administration_profile", "self_paced_item", "course", "event", "learning_path"}


class AdvisoryError(ValueError):
    """The catalog-modeling request is contradictory or incomplete."""


def advise(request: dict) -> dict:
    if not isinstance(request, dict):
        raise AdvisoryError("Request must be an object")
    mode = request.get("deliveryMode")
    if mode not in {"self_paced", "instructor_led", "blended"}:
        raise AdvisoryError("deliveryMode must be self_paced, instructor_led, or blended")
    components = request.get("independentlyTrackedComponents", 1)
    if type(components) is not int or components < 1:
        raise AdvisoryError("independentlyTrackedComponents must be a positive integer")
    recurring = request.get("recurringEquivalentDeliveries", False)
    ordered = request.get("ordered", False)
    if type(recurring) is not bool or type(ordered) is not bool:
        raise AdvisoryError("recurringEquivalentDeliveries and ordered must be booleans")
    if mode == "self_paced" and recurring:
        raise AdvisoryError("Recurring equivalent deliveries apply to instructor-led designs")

    objects: list[dict] = []
    rationale: list[str] = []
    if mode == "self_paced" and components == 1:
        objects.append({"type": "self_paced_item", "count": 1})
        rationale.append("One independently tracked self-paced component maps to one self-paced item.")
    elif mode == "self_paced":
        objects.extend([
            {"type": "learning_path", "count": 1},
            {"type": "self_paced_item", "count": components},
        ])
        rationale.append("Multiple independently tracked components need a curriculum container.")
    elif mode == "instructor_led" and recurring:
        objects.extend([
            {"type": "course", "count": 1},
            {"type": "event", "count": None, "relationship": "equivalent delivery choices"},
        ])
        rationale.append("A reusable course groups recurring equivalent scheduled deliveries.")
    elif mode == "instructor_led":
        objects.append({"type": "event", "count": 1})
        rationale.append("A one-time scheduled delivery can be modeled as one event.")
    else:
        objects.extend([
            {"type": "learning_path", "count": 1},
            {"type": "self_paced_item", "count": max(1, components - 1)},
            {"type": "course", "count": 1},
            {"type": "event", "count": None, "relationship": "scheduled course deliveries"},
        ])
        rationale.append("A blended design needs one curriculum sequence across self-paced and scheduled work.")

    if ordered:
        rationale.append("Preserve the supplied component order and completion dependencies.")
    else:
        rationale.append("No mandatory sequence is inferred; record any completion dependencies separately.")

    for item in objects:
        item["deliveryStatus"] = "Available" if item["type"] in AVAILABLE else "Future / TBD"
        item["executable"] = False
        item["readiness"] = "requires_task_preflight"
    available = [item["type"] for item in objects if item["type"] in AVAILABLE]
    future = [item["type"] for item in objects if item["type"] not in AVAILABLE]
    return {
        "recommendationType": "design_advisory",
        "objects": objects,
        "rationale": rationale,
        "availableExecutionScope": list(dict.fromkeys(available)),
        "futureDesignScope": list(dict.fromkeys(future)),
        "executionReady": False,
        "planningReady": not future,
        "nextAction": (
            "Route the available objects through their task preflight and approval workflows."
            if not future
            else "Retain the full design and prepare only the available object proposals."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Recommend an Oracle Learning catalog structure")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = advise(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, AdvisoryError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
