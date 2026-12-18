#!/usr/bin/env python3
"""Deterministically select the Goal Management REST, intake, or HDL route.

Create/update uses supported Core Data Loader providers. Direct REST writes are blocked.
Explicit routes and independently declared operation contracts remain supported. Reads and setup transfers keep
their existing routes; a loader recommendation never submits a load.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mutation_route_capabilities import select_capability_route
from goal_management_rest_recovery import validate_rest_recovery_choice
from typing import Any, Iterable


UNSTRUCTURED_SUFFIXES = {
    ".doc", ".docx", ".pdf", ".ppt", ".pptx", ".xls", ".xlsx", ".csv", ".tsv", ".txt", ".md",
    ".png", ".jpg", ".jpeg", ".webp", ".tiff"
}
DEFAULT_HIGH_VOLUME_THRESHOLD = 5
REST_RECORD_LIMIT = 5
REVIEW_PERIOD_OBJECTS = {"review period", "review periods", "reviewperiod", "reviewperiods"}
GOAL_PLAN_OBJECTS = {"goal plan", "goal plans", "goalplan", "goalplans"}
LIBRARY_GOAL_OBJECTS = {
    "library goal", "library goals", "performance library goal", "performance library goals",
    "development library goal", "development library goals", "content item", "content items", "contentitem",
}


def resolve_approval_intent(intent: str, *, operation_count: int | None = None) -> dict[str, Any]:
    """Classify approval grouping without selecting an HTTP transport.

    A consultant's request for one approval over several changes says nothing
    about whether Fusion supports one batch request.  Transport is resolved
    later from the operation-specific current contract.
    """
    if operation_count is not None and (
        isinstance(operation_count, bool) or not isinstance(operation_count, int) or operation_count < 1
    ):
        raise ValueError("operation_count must be a positive integer when supplied")
    normalized = _positive_intent(intent)
    grouped = any(
        phrase in normalized
        for phrase in (
            "one approval",
            "single approval",
            "one approval gate",
            "single approval gate",
            "approve all",
            "approve them all",
        )
    )
    separate = any(
        phrase in normalized
        for phrase in ("separate approval", "approve separately", "one by one approval")
    )
    if grouped and separate:
        return {
            "approvalMode": "blocked",
            "status": "APPROVAL_INTENT_CONFLICT",
            "transportSelected": False,
        }
    mode = "single_group" if grouped else "per_operation" if separate else "unspecified"
    if operation_count == 1 and mode == "unspecified":
        mode = "single_group"
    return {
        "approvalMode": mode,
        "status": "READY",
        "operationCount": operation_count,
        "transportSelected": False,
    }


def _normalized(value: str) -> str:
    return " ".join(value.casefold().replace("_", " ").replace("-", " ").split())


def _explicit_hdl_intent(intent: str) -> bool:
    normalized = _positive_intent(intent)
    return any(phrase in normalized for phrase in ("hdl", "hcm data loader", "use data loader", "data load"))


def _explicit_rest_intent(intent: str) -> bool:
    normalized = _positive_intent(intent)
    return (_rest_only_intent(intent) or explicit_rest_batch_intent(intent)
            or any(phrase in normalized for phrase in ("use rest", "via rest", "through rest", "rest api", "rest route")))


def _rest_only_intent(intent: str) -> bool:
    return bool(re.search(r"\b(?:rest only|only (?:use |via |through )?rest)\b",
                          _positive_intent(intent)))


def explicit_rest_batch_intent(intent: str) -> bool:
    """Require REST and batch in the same positive clause; bulk alone is not batch."""
    positive = re.sub(r"\b(?:without|not)\b.*?(?=[;.!]|\bbut\b|\binstead\b|$)",
                      "", _positive_intent(intent))
    return any(
        re.search(r"\brest\b", clause) and re.search(r"\bbatch(?:ed|ing)?\b", clause)
        for clause in re.split(r"[;.!]|\bbut\b|\binstead\b", positive)
    )


def _declared_high_volume(intent: str) -> bool:
    normalized = _positive_intent(intent)
    return any(
        phrase in normalized
        for phrase in ("high volume", "large volume", "bulk load", "bulk import", "mass load", "mass upload")
    )


def _positive_intent(intent: str) -> str:
    """Remove explicitly negated clauses, not individual transport names."""
    value = _normalized(intent).replace("’", "'")
    return re.sub(r"\b(?:do not|don't|never|no)\b.*?(?=[;.!]|\bbut\b|\binstead\b|$)", "", value)


def _rest_declined(intent):
    clauses = re.findall(r"\b(?:do not|don't|never|no)\b.*?(?=[;.!]|\bbut\b|\binstead\b|$)",
                         _normalized(intent).replace('’', "'"))
    return any(re.search(r'\brest\b', clause) for clause in clauses)


def select_route(
    sources: Iterable[str | Path],
    intent: str,
    object_name: str | None = None,
    *,
    root_record_count: int | None = None,
    high_volume_threshold: int = DEFAULT_HIGH_VOLUME_THRESHOLD,
    source_normalized: bool = False,
    operation: str | None = None,
    capability_context: dict | None = None,
    rest_recovery_decision: dict | None = None,
    rest_recovery_context: dict | None = None,
) -> dict[str, Any]:
    if high_volume_threshold <= 0:
        raise ValueError("high_volume_threshold must be greater than zero")
    if root_record_count is not None and (type(root_record_count) is not int or root_record_count < 0):
        raise ValueError("root_record_count must be a nonnegative integer")

    paths = [Path(value) for value in sources]
    has_hdl_source = any(path.suffix.casefold() in {".dat", ".zip"} for path in paths)
    explicit_hdl = _explicit_hdl_intent(intent)
    explicit_rest = _explicit_rest_intent(intent)
    rest_batch = explicit_rest_batch_intent(intent)
    normalized_object = _normalized(object_name or "")
    is_review_period = normalized_object in REVIEW_PERIOD_OBJECTS
    is_hdl_object = normalized_object in GOAL_PLAN_OBJECTS | LIBRARY_GOAL_OBJECTS
    common = {
        "defaultExecutionRoute": "data_loader",
        "highVolumeThreshold": REST_RECORD_LIMIT,
        "rootRecordCount": root_record_count,
        "sourceNormalized": source_normalized,
        "approvalIntent": resolve_approval_intent(intent),
    }

    # The owning task supplies operation for unambiguous execution. Legacy
    # read wording remains read-only, including a read-semantic POST search.
    op = _normalized(operation or "")
    if not op:
        words = _positive_intent(intent)
        if re.search(r"\b(create|update|delete|activate|inactivate)\b", words):
            op = next(v for v in ("delete", "update", "activate", "inactivate", "create")
                      if re.search(r"\b" + v + r"\b", words))
        elif re.search(r"\b(read|show|get|list|search|find|lookup)\b", words):
            op = "read"
    if op in {"read", "get", "list", "search", "lookup", "initialize entry context"}:
        return {**common, "defaultExecutionRoute": "rest", "route": "rest", "status": "READY",
                "selectionReason": "read_only", "mutation": False}

    if op and op not in {"create", "update", "delete", "activate", "inactivate", "csv import", "csv export"}:
        return {**common, "route": "owning_workflow", "status": "PREFLIGHT_REQUIRED",
                "selectionReason": "outside_entity_crud_policy"}
    if rest_recovery_decision is not None or rest_recovery_context is not None:
        return {**common, "route": "blocked", "status": "DIRECT_REST_MUTATION_UNSUPPORTED",
                "recommendedRoute": None, "authorizesMutation": False,
                "reason": "Use the supported Core Data Loader workflow; direct REST mutation and recovery are disabled."}
    positive = _positive_intent(intent)
    wants_export = op == "csv export" or bool(re.search(r"\bexport\b", positive))
    wants_import = op == "csv import" or bool(re.search(r"\bimport\b", positive))
    fsm = op in {"csv import", "csv export"} or bool(re.search(r"\bfsm\b|\bsetup (?:data|csv|package)\b", positive))
    if wants_export and wants_import:
        return {**common, "route": "blocked", "status": "NEEDS_OPERATION_SPLIT",
                "reason": "Preview export and import as separate explicitly requested operations."}
    if wants_export or (wants_import and fsm):
        if explicit_hdl or explicit_rest:
            return {**common, "route": "blocked", "status": "NEEDS_ROUTE_CONFIRMATION",
                    "reason": "Resolve the requested setup transfer versus REST/HDL operation."}
        return {**common, "route": "csv_export" if wants_export else "csv_import", "status": "PREFLIGHT_REQUIRED",
                "owner": "shared.setup-export.task-level-export" if wants_export else "core.data-loader",
                "selectionReason": "explicit_setup_transfer", "requiresCatalogSupport": True,
                "requiresExplicitApproval": True}
    if wants_import and not explicit_hdl and not explicit_rest:
        return {**common, "route": "blocked", "status": "NEEDS_ROUTE_CONFIRMATION",
                "reason": "Specify FSM setup import or HDL data loading; import alone is ambiguous."}

    if explicit_hdl and explicit_rest:
        return {
            **common, "route": "blocked", "status": "BLOCKED", "code": "TRANSPORT_INTENT_CONFLICT",
            "reason": "The request explicitly selects both REST and HDL. Confirm one execution route.",
        }
    # Unknown formats and folders also require intake, never a silent REST fall-through.
    has_functional_input = bool(paths)
    if has_functional_input and not source_normalized and not explicit_hdl:
        return {
            **common,
            "route": "implementation_intake",
            "status": "READY",
            "next": "normalize-source-and-reselect",
            "selectionReason": "functional_input_requires_intake",
            "reason": "Normalize the supplied functional input once, then reselect the object execution route with source_normalized=true.",
        }
    if root_record_count == 0:
        return {**common, "route": "no_change", "status": "NO_CHANGE"}
    if not (is_review_period or is_hdl_object):
        return {**common, "route": "implementation_intake", "status": "NEEDS_OBJECT_CLASSIFICATION",
                "code": "HDL_OBJECT_REQUIRED", "reason": "Resolve the exact Goal Management object first."}
    if explicit_rest:
        return {**common, "route": "blocked", "status": "DIRECT_REST_MUTATION_UNSUPPORTED",
                "recommendedRoute": None, "authorizesMutation": False,
                "reason": "Use the supported Core Data Loader workflow; direct REST mutation and recovery are disabled."}
    negative_clauses = re.findall(r"\b(?:do not|don't|never|no)\b.*?(?=[;.!]|\bbut\b|\binstead\b|$)", _normalized(intent).replace("’", "'"))
    if any(re.search(r"\bhdl\b|\bhcm data loader\b|\bdata load(?:er)?\b", clause) for clause in negative_clauses):
        return {**common, "route": "blocked", "status": "NEEDS_ROUTE_CONFIRMATION",
                "reason": "Data Loader was declined; no supported mutation route is selected."}
    explicit_fscr = bool(re.search(r'\bfscr\b', positive)) and explicit_hdl
    if op in {'create', 'update'} and (capability_context is not None or explicit_fscr or (not has_hdl_source and not is_review_period)):
        if capability_context is None:
            return {**common, 'route': 'capability_resolution', 'status': 'PREFLIGHT_REQUIRED',
                    'nextProvider': 'fscr_hdl' if explicit_fscr else 'native_hdl', 'selectionReason': 'capability_assessment_required', 'next': 'goal-management-common/mutation-routing.md'}
        if capability_context.get('operation') != op or capability_context.get('recordCount') != root_record_count:
            raise ValueError('Capability scope differs from requested operation/count')
        if explicit_fscr and capability_context.get('requestedProvider') != 'fscr_hdl':
            raise ValueError('Explicit FSCR choice requires matching provider evidence')
        if not explicit_fscr and capability_context.get('requestedProvider') not in (None, 'native_hdl'):
            raise ValueError('Default routing must evaluate provider precedence')
        owner = capability_context.get('object')
        allowed = ({'review-period/review-periods'} if is_review_period else
                   {'goal-plan/goal-plans'} if normalized_object in GOAL_PLAN_OBJECTS else
                   {'performance-library-goals/goal-library', 'development-library-goals/goal-library'})
        if normalized_object.startswith('performance'):
            allowed = {'performance-library-goals/goal-library'}
        elif normalized_object.startswith('development'):
            allowed = {'development-library-goals/goal-library'}
        if owner not in allowed:
            raise ValueError('Capability object differs from requested object')
        selected = select_capability_route(capability_context)
        return {**common, **selected}
    if is_review_period:
        if op == "delete":
            return {**common, "route": "blocked", "status": "UNSUPPORTED_LOADER_OPERATION",
                    "reason": "Review Period loader supports create/update only; no automatic REST fallback."}
        return {**common, "route": "data_loader", "status": "PREFLIGHT_REQUIRED",
                "owner": "core.data-loader", "businessObject": "reviewPeriods", "objectType": "ADF_REST",
                "supportedOperations": ["create", "update"], "requiresLiveMetadata": True,
                "selectionReason": "explicit_review_period_data_loader" if explicit_hdl else "mutation_loader_default",
                "next": "review-period/review-periods/SKILL.md#review-period-data-loader-route"}
    return {**common, "route": "hdl_dat_preflight" if has_hdl_source else "hdl_generate", "status": "READY",
            "sourceMode": "supplied" if has_hdl_source else "generated", "generationOwner": "core.data-loader",
            "selectionReason": "explicit_hdl" if explicit_hdl else "mutation_loader_default",
            "next": "Validate owning business rules and current metadata, then use Core Data Loader approval."}


def rest_mutation_policy(intent, record_counts, *, capability_contexts=None, environment=None, operation=None,
                         rest_recovery_decision=None, rest_recovery_context=None):
    """Legacy offline preview validation only; never execution authorization.

    Retained for domain payload/reference validation. select_route and the
    executor independently block direct REST writes, including saved previews.
    Counts cover the entire requested scope, never a split stage.
    """
    if rest_recovery_context is not None and rest_recovery_decision is None:
        raise ValueError('Recovery decision is missing; reconcile it before REST preview')
    if rest_recovery_decision is not None:
        if capability_contexts is not None or _explicit_hdl_intent(intent) or _rest_declined(intent) or explicit_rest_batch_intent(intent):
            raise ValueError('Explicit recovery cannot be combined with fallback evidence or conflicting intent')
        intent = validate_rest_recovery_choice(rest_recovery_decision, rest_recovery_context)
        if (record_counts != {rest_recovery_context['object']: rest_recovery_context['recordCount']}
                or environment != rest_recovery_context['serverUrl']
                or operation != rest_recovery_context['operation']):
            raise ValueError('REST recovery differs from the mutation scope')
    if capability_contexts is not None and _rest_declined(intent):
        raise ValueError('REST was explicitly declined')
    if capability_contexts is not None and not _explicit_rest_intent(intent) and not _explicit_hdl_intent(intent):
        return {'route': 'blocked', 'status': 'REST_INTENT_REQUIRED'}
    if not _explicit_rest_intent(intent) or _explicit_hdl_intent(intent):
        return {"route": "blocked", "status": "REST_INTENT_REQUIRED"}
    if not isinstance(record_counts, dict) or not record_counts or any(
        not isinstance(k, str) or not k or type(v) is not int or v < 0
        for k, v in record_counts.items()
    ):
        return {"route": "blocked", "status": "NEEDS_RECORD_COUNT"}
    if any(v >= REST_RECORD_LIMIT for v in record_counts.values()):
        return {"route": "blocked", "status": "DATA_LOADER_RECOMMENDED",
                "reason": "Five or more records per object requires proposing Data Loader; do not split or silently switch."}
    if not any(record_counts.values()):
        return {"route": "no_change", "status": "NO_CHANGE"}
    return {"route": "rest", "status": "READY"}


def batch_record_counts(operations):
    """Conservative stage counts; full-request counts are checked at dispatch.

    Unresolved library variants share one count rather than undercounting.
    Child records use their own collection and are never hidden in a parent count.
    """
    if not isinstance(operations, list):
        raise ValueError("Operations must be a list")
    counts, seen = {}, set()
    for index, op in enumerate(operations):
        if not isinstance(op, dict):
            raise ValueError("Each operation must be an object")
        path = str(op.get("path", "")).strip("/").split("/")
        resource = path[-2] if len(path) % 2 == 0 else path[-1]
        if "child" in path:
            resource = path[path.index("child") + 1]
        resolved_object = op.get("objectKey")
        if resolved_object is not None and resolved_object not in {resource, 'libraryGoals:PERFORMANCE', 'libraryGoals:DEVELOPMENT'}:
            raise ValueError("Resolved object key does not match the operation resource")
        if resolved_object in {'libraryGoals:PERFORMANCE', 'libraryGoals:DEVELOPMENT'} and resource != 'libraryGoals':
            raise ValueError("Library variant cannot classify a different resource")
        if resource == "libraryGoals":
            variant = (op.get("payload") or {}).get("TypeCode") or (op.get("before") or {}).get("TypeCode")
            if resolved_object and ':' in resolved_object:
                if variant in {"PERFORMANCE", "DEVELOPMENT"} and resolved_object != 'libraryGoals:' + variant:
                    raise ValueError("Resolved library variant conflicts with payload or before state")
                resource = resolved_object
            elif variant in {"PERFORMANCE", "DEVELOPMENT"}:
                resource += ":" + variant
        identity = (resource, str(op.get("path")), index if op.get("operation") == "create" else None)
        if identity not in seen:
            counts[resource] = counts.get(resource, 0) + 1
            seen.add(identity)
    if 'libraryGoals' in counts:
        for key in ('libraryGoals:PERFORMANCE', 'libraryGoals:DEVELOPMENT'):
            counts['libraryGoals'] += counts.pop(key, 0)
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Select the Goal Management execution route without side effects.")
    parser.add_argument("--intent", required=True)
    parser.add_argument("--source", action="append", default=[])
    parser.add_argument("--object")
    parser.add_argument("--root-record-count", type=int)
    parser.add_argument("--operation", help="Owning operation; read/get/search preserve read-only REST.")
    parser.add_argument(
        "--source-normalized",
        action="store_true",
        help="The supplied source has already completed Goal Management implementation intake.",
    )
    parser.add_argument(
        "--high-volume-threshold", type=int, default=DEFAULT_HIGH_VOLUME_THRESHOLD,
        help="Compatibility option for explicit REST; verified fallback uses its execution bound",
    )
    parser.add_argument('--capability-context', type=Path, help='Trusted metadata assessment JSON; selection only')
    parser.add_argument('--rest-recovery-decision', type=Path, help='Project-persisted explicit REST route choice')
    parser.add_argument('--rest-recovery-context', type=Path, help='Fresh task/scope and no-submission evidence')
    args = parser.parse_args()
    print(json.dumps(select_route(
        args.source, args.intent, args.object, root_record_count=args.root_record_count,
        high_volume_threshold=args.high_volume_threshold, source_normalized=args.source_normalized, operation=args.operation,
        capability_context=json.loads(args.capability_context.read_text()) if args.capability_context else None,
        rest_recovery_decision=json.loads(args.rest_recovery_decision.read_text()) if args.rest_recovery_decision else None,
        rest_recovery_context=json.loads(args.rest_recovery_context.read_text()) if args.rest_recovery_context else None,
    ), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
