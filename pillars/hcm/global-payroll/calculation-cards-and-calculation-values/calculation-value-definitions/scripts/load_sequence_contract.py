#!/usr/bin/env python3
"""Validate user-facing continuation state for multi-DAT CVD requests."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


class ContractError(ValueError):
    """Raised when a load-sequence state violates the CVD contract."""


def require(condition: bool, code: str) -> None:
    if not condition:
        raise ContractError(code)


def _label(value) -> str:
    require(isinstance(value, str) and value.strip() == value and value, "LOAD_LABEL_INVALID")
    return value


def assess_sequence(state: dict) -> dict:
    """Return the required next conversation action for one ordered load plan."""
    require(isinstance(state, dict), "SEQUENCE_STATE_INVALID")
    loads = state.get("planned_loads")
    require(isinstance(loads, list) and loads, "LOAD_PLAN_EMPTY")

    normalized = []
    labels = set()
    for load in loads:
        require(isinstance(load, dict), "LOAD_PLAN_INVALID")
        label = _label(load.get("label"))
        require(label not in labels, "LOAD_LABEL_DUPLICATE")
        labels.add(label)
        status = load.get("status")
        require(
            status in {"pending", "reconciled", "failed", "outcome_unknown"},
            "LOAD_STATUS_INVALID",
        )
        normalized.append({"label": label, "status": status})

    completed_count = 0
    blocker_index = None
    non_reconciled_seen = False
    for index, load in enumerate(normalized):
        status = load["status"]
        if status == "reconciled":
            require(not non_reconciled_seen, "LOAD_ORDER_INVALID")
            completed_count += 1
            continue
        non_reconciled_seen = True
        if status in {"failed", "outcome_unknown"}:
            require(index == completed_count, "LOAD_ORDER_INVALID")
            require(blocker_index is None, "LOAD_ORDER_INVALID")
            blocker_index = index
        elif blocker_index is not None:
            require(status == "pending", "LOAD_ORDER_INVALID")

    if blocker_index is not None:
        require(
            all(load["status"] == "pending" for load in normalized[blocker_index + 1 :]),
            "LOAD_ORDER_INVALID",
        )

    remaining = normalized[completed_count:]
    pending_labels = [load["label"] for load in remaining]
    total_count = len(normalized)
    continuation_for = state.get("continuation_confirmed_for_completed_count")
    require(
        continuation_for is None
        or (
            type(continuation_for) is int
            and 1 <= continuation_for <= completed_count
        ),
        "CONTINUATION_STATE_INVALID",
    )
    continuation_confirmed = continuation_for == completed_count

    result = {
        "status": "PASS",
        "total_load_count": total_count,
        "completed_load_count": completed_count,
        "pending_load_count": len(remaining),
        "pending_load_labels": pending_labels,
        "overall_prompt_complete": not remaining,
        "must_report_pending": False,
        "must_ask_to_continue": False,
        "may_prepare_next_load": False,
        "continuation_authorizes_dispatch": False,
        "next_load_requires_fresh_preview_and_approval": bool(remaining),
    }

    if blocker_index is not None:
        result.update({
            "conversation_state": "BLOCKED",
            "next_action": "report_blocker_and_preserve_pending_plan",
            "blocking_load_label": normalized[blocker_index]["label"],
        })
    elif not remaining:
        result.update({
            "conversation_state": "COMPLETE",
            "next_action": "report_overall_prompt_complete",
        })
    elif completed_count == 0:
        result.update({
            "conversation_state": "READY_FIRST_LOAD",
            "next_action": "prepare_first_load",
            "next_load_label": remaining[0]["label"],
        })
    elif continuation_confirmed:
        result.update({
            "conversation_state": "READY_NEXT_LOAD",
            "next_action": "prepare_next_load_with_fresh_preview_and_approval",
            "next_load_label": remaining[0]["label"],
            "may_prepare_next_load": True,
        })
    else:
        result.update({
            "conversation_state": "AWAITING_CONTINUATION",
            "next_action": "report_pending_loads_and_ask_to_continue",
            "next_load_label": remaining[0]["label"],
            "must_report_pending": True,
            "must_ask_to_continue": True,
        })
    return result


def _read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate the continuation checkpoint for an ordered CVD DAT load plan."
    )
    parser.add_argument("--state", required=True, help="UTF-8 JSON load-sequence state")
    args = parser.parse_args()
    try:
        result = assess_sequence(_read_json(args.state))
    except (ContractError, OSError, UnicodeError, json.JSONDecodeError) as error:
        result = {
            "status": "FAILED",
            "code": str(error) if isinstance(error, ContractError) else "INVALID_INPUT",
        }
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
