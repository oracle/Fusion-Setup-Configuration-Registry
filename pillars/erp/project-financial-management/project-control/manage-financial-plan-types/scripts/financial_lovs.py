"""Resolve target lookup meanings, with source-backed task eligibility; no network."""

from datetime import datetime, timezone
import hashlib
import json

from native_ui_defaults import option_defaults as native_option_defaults, deferred_generation_default


class LovError(ValueError):
    pass


# Lookup identifiers are binding contracts, not snapshots of target LOV values.
TYPES = {
    "PlanClassCode": "PJO_PLAN_CLASS",
    "PlanOptionCode": "PJO_PLAN_OPTION_CODE",
    "ReportQuantityFromCode": "PJO_REP_QTY_USING",
    "TimePhasedCode": "PJO_TIME_PHASED_TYPE",
    "PlanLevelCode": "PJO_PLAN_LEVEL_CODE",
    "EtcMethodCode": "PJO_PLAN_OVER_ETC_METHOD",
    "GenActAmtsThruCode": "PJO_ACT_AMT_THRU",
    "RevClassificationMethod": "PJO_REV_CLASSIFICATION_METHOD",
    "MarginDerivedFromCode": "PJO_MARGIN_DERIVED_FROM_CODE",
    "CurrencyType": "PJO_REP_CURRENCY_TYPE",
    "GenSrcCode": "PJO_PLAN_TYPE_CODE",
    "GenSrcPlanVerCode": "PJO_PLAN_VERSION_CODE",
    "ExlPeriodicLayout": "PJO_EXL_PERIODIC_TYPE",
    "GenRetManLineFlag": "PJO_YES_NO",
    "GenInclOpencommFlag": "PJO_YES_NO",
}


def lookup_type(field, parent):
    if field == "NtpRateDateType":
        return (
            "PJO_BDGT_RATE_DRV_DATE_TYPE"
            if parent.get("PlanClassCode") == "BUDGET"
            else "PJO_FCST_RATE_DRV_DATE_TYPE"
        )
    if field.endswith("RateDateType") and field.startswith(("Pc", "Pfc", "RateSch")):
        return "PJO_RATE_DRV_DATE_TYPE"
    return TYPES.get(field)


class SelectionNotReady(ValueError):
    """Missing reference authority, never evidence of an invalid customer choice."""
    def __init__(self, dependencies):
        self.dependencies = dependencies
        super().__init__("REFERENCE_SELECTION_NOT_READY")


def intent_choice(context, kind, value, parent, option=None):
    field = {"planClass": "PlanClassCode", "planningAmounts": "PlanOptionCode",
             "calendar": "TimePhasedCode"}[kind]
    result = resolve(context or {}, field, value, parent, option)
    if result["status"] != "ready":
        raise SelectionNotReady(result["missingDependencies"])
    return result["code"]


def eligible(field, code, parent, option):
    """Narrow the actual target collection by task/branch predicates, never invent labels."""
    cls = parent.get("PlanClassCode")
    mode = parent.get("PlanOptionCode")
    side = option.get("PlannedForCode")
    creating = parent.get("_operation") == "create"
    retained = (
        parent.get("_operation") == "update"
        and parent.get("_retained_native_defaults") is True
    )
    native_profile = creating or retained
    native_values = native_option_defaults(parent, side) if native_profile else {}
    sponsored = parent.get("projectType") == "sponsored"
    if field == "PlanClassCode":
        return code == "BUDGET" if sponsored else code in {"BUDGET", "FORECAST"}
    if field == "PlanOptionCode":
        return code in {
            "COST_ONLY",
            "REVENUE_ONLY",
            "COST_AND_REV_TOGETHER",
            "COST_AND_REV_SEP",
        }
    if field == "TimePhasedCode":
        return code == "A" if sponsored else code in {"G", "P", "N"}
    if field == "PlanLevelCode":
        return code in {"A", "P", "T"}
    if field == "ReportQuantityFromCode":
        return code in (
            {"REVENUE"}
            if mode == "REVENUE_ONLY"
            else {"COST", "REVENUE"} if mode == "COST_AND_REV_SEP" else {"COST"}
        )
    if field == "GenSrcCode":
        return (
            code == "FINANCIAL_PLAN"
        )  # Other source kinds still lack a qualified route.
    if field == "RevClassificationMethod":
        # RevenueClassificationVVO binds usePlanningRates=Y at PLAN_TYPE.
        return (side != "COST" and code != "ANY_THING") or (
            native_profile and cls == "FORECAST" and side == "COST"
            and code == native_values.get(field) == "RATE_BASED"
        )
    if field == "EtcMethodCode":
        return (cls == "FORECAST" and code in {
            "COST_PERF_INDEX_BASED",
            "MANUAL_ENTRY",
            "PLAN_TO_COMPLETE",
            "REMAINING_PLAN",
        }) or (
            native_profile and cls == "BUDGET" and side == "REVENUE"
            and mode == "COST_AND_REV_SEP"
            and code == native_values.get(field) == "REMAINING_PLAN"
        )
    if field == "GenActAmtsThruCode":
        return cls == "FORECAST" and code in (
            {"CURRENT_PERIOD"}
            if option.get("TimePhasedCode") == "N"
            else {"CURRENT_PERIOD", "PRIOR_PERIOD", "LAST_PERIOD"}
        )
    if field == "GenInclOpencommFlag":
        return code == "N" or code == "Y" and cls == "FORECAST" and side != "REVENUE"
    if field == "MarginDerivedFromCode":
        return side != "REVENUE" and code in {"B", "R"}
    if field == "GenSrcPlanVerCode":
        if native_profile and deferred_generation_default(option, parent, historical=retained):
            # A native unselected-source default is not a resolved source class.
            # candidates() still verifies this exact code in qualified target LOVs.
            return bool(native_values.get(field)) and code == native_values[field]
        # PlanningOptionEOImpl filters the live lookup by the resolved SOURCE class.
        source_class = option.get("generationSourceClass")
        return code in (
            {"CURRENT_WORKING", "CURRENT_BASELINED", "ORIGINAL_BASELINED"}
            if source_class == "BUDGET" else
            {"CURRENT_WORKING", "CURRENT_APPROVED", "ORIGINAL_APPROVED"}
            if source_class == "FORECAST" else set()
        )
    if field == "CurrencyType":
        return code in {"PC", "PFC"}
    if field == "GenRetManLineFlag":
        return code == "N" or code == "Y" and bool(option.get("Name4"))
    if field == "NtpRateDateType":
        return (
            code == "START_DATE_" + str(cls)
            or (
                option.get("TimePhasedCode") == "N"
                and code in {"END_DATE_" + str(cls), "SYSTEM_DATE", "FIXED_DATE"}
            )
            or (side != "REVENUE" and code == "EFFECTIVE_RATE_DATE")
        )
    if field.endswith("RateDateType"):
        return code in {"FIXED_DATE", "START_DATE_" + str(cls), "END_DATE_" + str(cls)}
    return True


def candidates(context, field, parent, option=None):
    """Return only qualified, localized target rows; missing data is not an invalid choice."""
    if (
        not isinstance(context, dict)
        or not isinstance(parent, dict)
        or not isinstance(context.get("receipts", {}), dict)
        or option is not None
        and not isinstance(option, dict)
    ):
        raise LovError("MALFORMED_LOOKUP_INPUT")
    option = option or {}
    if parent.get("projectType", "nonsponsored") not in {"sponsored", "nonsponsored"}:
        raise LovError("INVALID_PROJECT_TYPE")
    kind = lookup_type(field, parent)
    if not kind:
        raise LovError("NO_LOOKUP_CONTRACT:" + field)
    if field not in {
        "PlanClassCode",
        "PlanOptionCode",
        "ReportQuantityFromCode",
    } and option.get("PlannedForCode") not in {
        "COST",
        "REVENUE",
        "COST_AND_REV_TOGETHER",
    }:
        return {
            "status": "not_ready",
            "missingDependencies": ["OPTION_CONTEXT:" + field],
            "candidates": [],
        }
    native_deferred = (
        (parent.get("_operation") == "create" or (
            parent.get("_operation") == "update"
            and parent.get("_retained_native_defaults") is True
        ))
        and deferred_generation_default(option, parent, historical=(
            parent.get("_operation") == "update" and parent.get("_retained_native_defaults") is True))
    )
    if (field == "GenSrcPlanVerCode"
            and option.get("generationSourceClass") not in {"BUDGET", "FORECAST"}
            and not native_deferred):
        return {"status": "not_ready", "missingDependencies": ["GENERATION_SOURCE_CLASS"], "candidates": []}
    key = "lookup:" + kind
    value = context.get(key)
    receipt = context.get("receipts", {}).get(key)
    if value is None or receipt is None:
        return {"status": "not_ready", "missingDependencies": [key], "candidates": []}

    def require(ok, code):
        if not ok:
            raise LovError(code + ":" + kind)

    require(
        isinstance(value, dict) and isinstance(receipt, dict), "INVALID_LOOKUP_EVIDENCE"
    )
    require(
        receipt.get("environment") == context.get("environment")
        and bool(context.get("environment")),
        "LOOKUP_TARGET_MISMATCH",
    )
    try:
        captured = datetime.fromisoformat(receipt["capturedAt"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - captured).total_seconds()
        require(
            type(receipt.get("maxAgeSeconds")) is int
            and receipt["maxAgeSeconds"] > 0
            and 0 <= age <= receipt["maxAgeSeconds"],
            "LOOKUP_EXPIRED_OR_FUTURE",
        )
    except LovError:
        raise
    except (KeyError, TypeError, ValueError):
        raise LovError("LOOKUP_CAPTURE_TIME_INVALID:" + kind) from None
    route = (
        "/fscmRestApi/resources/11.13.18.05/standardLookups/"
        + kind
        + "/child/lookupCodes"
    )
    require(value.get("route") == route, "LOOKUP_ROUTE_MISMATCH")
    pages = value.get("pages")
    require(isinstance(pages, list) and bool(pages), "LOOKUP_PAGES_REQUIRED")
    require(
        hashlib.sha256(
            json.dumps(
                pages, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode()
        ).hexdigest()
        == receipt.get("responseSha256"),
        "LOOKUP_CONTENT_MISMATCH",
    )
    rows, offset = [], 0
    for i, page in enumerate(pages):
        require(
            isinstance(page, dict) and isinstance(page.get("items"), list),
            "LOOKUP_PAGE_INVALID",
        )
        require(
            type(page.get("offset")) is int
            and page["offset"] == offset
            and type(page.get("count")) is int
            and page["count"] == len(page["items"])
            and type(page.get("hasMore")) is bool
            and page["hasMore"] == (i < len(pages) - 1)
            and (bool(page["items"]) or not page["hasMore"]),
            "LOOKUP_PAGINATION_INCOMPLETE",
        )
        for row in page["items"]:
            require(
                isinstance(row, dict)
                and isinstance(row.get("LookupCode"), str)
                and bool(row["LookupCode"])
                and isinstance(row.get("Meaning"), str)
                and bool(row["Meaning"]),
                "LOOKUP_FIELDS_INVALID",
            )
            rows.append(row)
        offset += len(page["items"])
    require(len({r["LookupCode"] for r in rows}) == len(rows), "LOOKUP_DUPLICATE_CODE")
    # PJO_LOOKUPS-backed VOs do not add a universal active/date filter here.
    return {
        "status": "ready",
        "lookupType": kind,
        "candidates": [
            {"code": r["LookupCode"], "meaning": r["Meaning"]}
            for r in rows
            if eligible(field, r["LookupCode"], parent, option)
        ],
    }


def resolve(context, field, value, parent, option=None):
    result = candidates(context, field, parent, option)
    if result["status"] != "ready":
        return result
    hits = [r for r in result["candidates"] if value in (r["code"], r["meaning"])]
    if len(hits) != 1:
        raise LovError("LOOKUP_UNKNOWN_OR_AMBIGUOUS:" + field)
    return {**result, "code": hits[0]["code"], "meaning": hits[0]["meaning"]}


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--field", required=True)
    parser.add_argument(
        "--value", help="Optional exact target code or displayed meaning"
    )
    args = parser.parse_args()
    try:
        envelope = json.load(sys.stdin)
        call = candidates if args.value is None else resolve
        params = (
            (envelope["context"], args.field)
            + (() if args.value is None else (args.value,))
            + (envelope["parent"], envelope.get("option", {}))
        )
        result = call(*params)
    except (LovError, KeyError, TypeError, ValueError) as error:
        result = {
            "status": "blocked",
            "code": (
                str(error) if isinstance(error, LovError) else "MALFORMED_LOOKUP_INPUT"
            ),
        }
    print(json.dumps(result))
    raise SystemExit(0 if result["status"] == "ready" else 1)
