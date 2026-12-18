"""Financial-plan create defaults and operation-specific domains. No I/O or submission."""

from native_ui_defaults import (
    option_defaults as native_option_defaults,
    deferred_generation_default,
    default_conversion_triplet,
    periodic_cost_layout_scope,
    combined_budget_revenue_default_scope,
)

MEMBER = "PJO_PLAN_OPTION_GEN_OPT.csv"
LINK = "PJO_FINANCIAL_PLAN_TYPE.Name"
MODES = {
    "COST_ONLY": ("COST",),
    "REVENUE_ONLY": ("REVENUE",),
    "COST_AND_REV_TOGETHER": ("COST_AND_REV_TOGETHER",),
    "COST_AND_REV_SEP": ("COST", "REVENUE"),
}
PROJECT_TYPES = {
    "sponsored": ("Sponsored project",),
    "nonsponsored": ("Nonsponsored project", "Non-sponsored project"),
}
FIXED = dict(
    PlanOptionLevelCode="PLAN_TYPE",
    ObjectTypeCode="PROJECT",
    PlanTypeCode="FINANCIAL_PLAN",
    **{
        k: "N"
        for k in (
            "SyncTaskTxnPlanDates",
            "GenBdgtDuringBaseline",
            "AutoBdgtBaseline",
            "UseThirdPartySoftware",
            "AutoRollupTaskDate",
            "RaTaskDatesSame",
            "EnableCostsForProjPlan",
            "ProgAutoApprFcstVer",
            "ProgAutoGenFcstVer",
            "ProgUpdPlanQtyWithEac",
        )
    },
)
OPTION_FLAGS = {
    "PlanInMultiCurrFlag",
    "ExlDispCurConMultTra",
    "AllowFcstAmtCarryFlag",
    "SpecPcRevAtProjLevel",
    "SpecPfcRevAtProjLevel",
    "SpecPcCostAtProjLevel",
    "SpecPfcCostAtProjLevel",
    "UsePlanningRatesFlag",
    "AllowNegEtcFlag",
    "AsgnResInSingleCurrFlag",
    "ManualSpreadFlag",
    "MapActSummaryFlag",
    "RetOverRatesFrmSrcFlag",
    "RetainSourceSpreadFlag",
    "GenInclBillEventFlag",
    "GenInclOpencommFlag",
    "GenRetManLineFlag",
    "ExlDispPlanVerCompVal",
}
MEASURES = (
    "RawCostFlag",
    "CostQtyFlag",
    "BrdndCostFlag",
    "CostRateFlag",
    "BrdndRateFlag",
    "RevenueFlag",
    "RevenueQtyFlag",
    "BillRateFlag",
    "AllQtyFlag",
)
TUPLE = {"AmountSetTypeCode", *MEASURES}
ROLES = ("PcCost", "PcRev", "PfcCost", "PfcRev", "RateSchCost", "RateSchRev")
CONVERSION = {r + s for r in ROLES for s in ("RateType", "RateDateType", "RateDate")}
OPTION_FIELDS = (
    set(FIXED)
    | OPTION_FLAGS
    | TUPLE
    | CONVERSION
    | {
        LINK,
        "PlannedForCode",
        "PlanLevelCode",
        "TimePhasedCode",
        "FactorByCode",
        "Name",
        "Name1",
        "Name4",
        "NtpRateDateType",
        "NtpRateDate",
        "MarginDerivedFromCode",
        "CurrencyType",
        "ExlPeriodicLayout",
        "GenSrcCode",
        "GenSrcPlanVerCode",
        "EtcMethodCode",
        "GenActAmtsThruCode",
        "BudgetCreationMethod",
        "RevClassificationMethod",
    }
)
# No source/status filter, DFF, budgetary control, RBS or Excel child route is implied here.


def active_measures(side):
    """The same amount domain governs defaults, explicit choices and native rows."""
    return (
        MEASURES[:5]
        if side == "COST"
        else (
            ("RevenueFlag", "RevenueQtyFlag", "BillRateFlag")
            if side == "REVENUE"
            else (
                "RawCostFlag", "BrdndCostFlag", "CostRateFlag", "BrdndRateFlag",
                "RevenueFlag", "BillRateFlag", "AllQtyFlag",
            )
        )
    )


def amount_choice_issues(row, side, *, explicit_request=False):
    """Reject provable explicit choices without filling any omitted value.

    A partial request proves all-off only when every applicable measure is
    explicitly N, and proves an inapplicable selection only when it is Y.
    Native-row validation retains the complete existing predicates, including
    invalid or absent values. Neither mode handles assignment defaults/guards.
    """
    active = active_measures(side)
    issues = []
    if (
        (not explicit_request or all(row.get(k) == "N" for k in active))
        and not any(row.get(k) == "Y" for k in active)
    ):
        issues.append({"code": "NO_PLANNING_AMOUNT_SELECTED", "field": "AmountSetTypeCode"})
    for k in set(MEASURES) - set(active):
        if explicit_request and row.get(k) != "Y":
            continue
        if row.get(k) != "N":
            issues.append({"code": "INAPPLICABLE_AMOUNT", "field": k})
    return issues


def summary_choice_issues(row, parent):
    if row.get("MapActSummaryFlag") and not (
        parent.get("PlanClassCode") == "FORECAST"
        and (row["MapActSummaryFlag"] == "N" or row.get("PlanLevelCode") == "A")
    ):
        return [{"code": "SUMMARY_ACTUALS_NOT_APPLICABLE", "field": "MapActSummaryFlag"}]
    return []


def award_profile_choice_issues(row, *, creating, calendar):
    if calendar == "A" and creating and row.get("Name") != "":
        return [{"code": "AWARD_PROFILE_NOT_SELECTABLE", "field": "Name"}]
    return []


def requested_combined_revenue_conversion_issues(row, parent, side, calendar, *, copy_conversion=False):
    """A native date default cannot supply a missing requested conversion choice."""
    if not combined_budget_revenue_default_scope(parent, side, calendar):
        return []
    issues = []
    for role in ('PcRev', 'PfcRev', 'RateSchRev'):
        copied_date = (copy_conversion and role != 'PcRev'
                       and row.get('PcRevRateType') and row.get('PcRevRateDateType'))
        if row.get(role+'RateType') and not (row.get(role+'RateDateType') or copied_date):
            issues.append({'code':'EXPLICIT_CONVERSION_DATE_TYPE_REQUIRED:'+role,
                           'field':role+'RateDateType'})
    return issues


def commitment_choice_issues(row, parent, side):
    if row.get("GenInclOpencommFlag") == "Y" and not (
        parent.get("PlanClassCode") == "FORECAST" and side != "REVENUE"
    ):
        return [{"code": "OPEN_COMMITMENTS_REQUIRE_COST_FORECAST",
                 "field": "GenInclOpencommFlag"}]
    return []


def requested_create_option_issues(row, parent, side, calendar):
    """Only explicit choices whose inapplicability needs no native defaults/read."""
    issues = amount_choice_issues(row, side, explicit_request=True)
    if parent.get("PlanClassCode") == "BUDGET":
        # Budget summary and commitments are inapplicable independent of level,
        # profile eligibility, references or the generated assignment default.
        issues.extend(summary_choice_issues(row, parent))
        issues.extend(commitment_choice_issues(row, parent, side))
    if "Name" in row:
        # A generated alias is separate from an explicit customer selection.
        # Do not resolve a supplied profile or infer one from omission here.
        issues.extend(award_profile_choice_issues(row, creating=True, calendar=calendar))
    return issues


def choice(kind, value):
    """Resolve the non-LOV sponsorship selector; native choices use financial_lovs."""
    if not isinstance(value, str):
        return None
    text = value.strip().casefold()
    hits = [
        k
        for k, labels in (PROJECT_TYPES if kind == "projectType" else {}).items()
        if text in {k.casefold(), *(label.casefold() for label in labels)}
    ]
    return hits[0] if len(hits) == 1 else None


def _legacy_defaults(parent, side, calendar="P"):
    cls = parent["PlanClassCode"]
    values = {
        **FIXED,
        **{
            k: "N"
            for k in (
                "AllowFcstAmtCarryFlag",
                "SpecPcRevAtProjLevel",
                "SpecPfcRevAtProjLevel",
                "SpecPcCostAtProjLevel",
                "SpecPfcCostAtProjLevel",
                "UsePlanningRatesFlag",
                "AllowNegEtcFlag",
                "AsgnResInSingleCurrFlag",
            )
        },
        "PlannedForCode": side,
        "PlanInMultiCurrFlag": parent["PlanInMultiCurrFlag"],
        "PlanLevelCode": "A",
        "TimePhasedCode": calendar,
        # This retained candidate is not a qualified native create mapping for
        # single-currency defaults. Preparation holds that case rather than
        # substituting N/null/omission; captured create validation also guards Y.
        "AsgnResInSingleCurrFlag": "Y",
        "FactorByCode": "1",
        "ExlDispCurConMultTra": "Y",
        "AmountSetTypeCode": side,
        "Name1": "",
        "Name4": "",
        **{k: "N" for k in MEASURES},
    }
    values.update({k: "Y" for k in active_measures(side)})
    # These are explicit FSCR create defaults, not assertions that the UI create hook runs.
    values["NtpRateDateType"] = "START_DATE_" + cls
    if calendar in {"N", "A"}:
        values.update(Name="", ExlPeriodicLayout="NON_PERIODIC")
        if calendar == "N" and cls == "FORECAST":
            values.update(
                AllowFcstAmtCarryFlag="Y", GenActAmtsThruCode="CURRENT_PERIOD"
            )
    # The service rejects any non-null Budget summary flag. Non-A level setters
    # otherwise assign N, so emit a native null after those setters (CSV order).
    if cls == "BUDGET":
        values["MapActSummaryFlag"] = ""
    return values


def defaults(parent, side, calendar="P"):
    """New-record values, including the qualified native UI create profile."""
    return {
        **_legacy_defaults(parent, side, calendar),
        **native_option_defaults(parent, side, calendar),
    }


# Kept as the familiar default scenario for existing package consumers.
# This is also the historical required-core mask. Do not make new create-only
# defaults mandatory on sparse updates of records created before this profile.
CREATE_DEFAULTS = _legacy_defaults(
    {"PlanClassCode": "BUDGET", "PlanInMultiCurrFlag": "N"}, "COST"
)
CREATE_DEFAULTS.pop("Name1")
CREATE_DEFAULTS.pop("Name4")
# The required Budget native null is checked separately from nonempty defaults.
CREATE_DEFAULTS.pop("MapActSummaryFlag")


def classify_project_type(options):
    """Sponsorship is derived from all native option calendars, never a header flag."""
    calendars = {row.get("TimePhasedCode") for row in options}
    if calendars == {"A"}:
        return "sponsored"
    if calendars and calendars <= {"G", "P", "N"}:
        return "nonsponsored"
    return None


COST_TO_REVENUE_FIELDS = frozenset(
    {"PlanLevelCode", "TimePhasedCode", "NtpRateDateType", "NtpRateDate", "Name"}
)
CONVERSION_COPY_SUFFIXES = ("RateType", "RateDateType", "RateDate")


def validate_action_scope(actions, options, *, operation):
    """Validate action shape/scope before deriving any lifecycle output."""

    def issue(code, field):
        return {"code": code, "field": field}

    if not isinstance(actions, dict) or set(actions) - {
        "copyCostToRevenue",
        "copyConversion",
        "initializeStandardExportOptions",
        "applyCustomerSelectedNValues",
        "excludeRawCostTotal",
    }:
        return [issue("UNSUPPORTED_COPY_ACTION", "actions")]
    if actions and operation != "create":
        return [issue("COPY_ACTION_UPDATE_HELD", "actions")]
    if (
        "copyCostToRevenue" in actions
        and type(actions["copyCostToRevenue"]) is not bool
    ):
        return [issue("INVALID_COPY_ACTION_BOOLEAN", "copyCostToRevenue")]
    copies = actions.get("copyConversion", [])
    sides = [row.get("PlannedForCode") for row in options]
    if (
        not isinstance(copies, list)
        or not all(isinstance(side, str) for side in copies)
        or len(copies) != len(set(copies))
        or not set(copies) <= set(sides)
    ):
        return [issue("INVALID_CONVERSION_COPY_SCOPE", "copyConversion")]
    if "initializeStandardExportOptions" in actions:
        initialized = actions["initializeStandardExportOptions"]
        if (not isinstance(initialized, list) or not initialized
                or not all(isinstance(side, str) for side in initialized)
                or len(initialized) != len(set(initialized))
                or not set(initialized) <= set(sides)):
            return [issue("INVALID_STANDARD_EXPORT_OPTIONS_SCOPE", "initializeStandardExportOptions")]
    if "applyCustomerSelectedNValues" in actions:
        selected = actions["applyCustomerSelectedNValues"]
        if (not isinstance(selected, list) or not selected
                or not all(isinstance(side, str) for side in selected)
                or len(selected) != len(set(selected))
                or not set(selected) <= set(sides)
                or set(selected) != set(actions.get("initializeStandardExportOptions", []))):
            return [issue("INVALID_CUSTOMER_SELECTED_N_SCOPE", "applyCustomerSelectedNValues")]
    if "excludeRawCostTotal" in actions:
        if (actions["excludeRawCostTotal"] != ["COST"]
                or actions.get("initializeStandardExportOptions") != ["COST"]):
            return [issue("INVALID_RAW_COST_TOTAL_EXCLUSION_SCOPE", "excludeRawCostTotal")]
    return []


def qualified_raw_cost_total_exclusion(parent, options, actions, *, operation):
    """Source-qualified cost-total selection, never an arbitrary Excel child."""
    if (operation != "create"
            or actions != {"initializeStandardExportOptions": ["COST"],
                           "excludeRawCostTotal": ["COST"]}
            or len(options) != 1
            or any(parent.get(k) != v for k, v in {
                "PlanClassCode": "BUDGET", "PlanOptionCode": "COST_ONLY",
                "PlanTypeCode": "FINANCIAL_PLAN", "PlanInMultiCurrFlag": "Y",
                "ReportQuantityFromCode": "COST"}.items())
            or any(parent.get(k) != "N" for k in (
                "ApprovedCostPlanTypeFlag", "ApprovedRevPlanTypeFlag", "AutoApproveFlag",
                "AutoSubmitForAppr", "BudgetaryControlsFlag", "DefaultAwdFinPlanTypeFlag",
                "DefaultFinPlanTypeFlag", "EnableWfFlag", "PrimaryCostForecastFlag",
                "PrimaryRevForecastFlag"))):
        return False
    row = options[0]
    expected = defaults(parent, "COST", "P")
    return (row.get("TimePhasedCode") == "P" and bool(row.get("Name"))
            and all(row.get(k) == v for k, v in expected.items())
            and not any(v for k, v in row.items() if k not in expected and k not in {LINK, "Name"}))


def validate_copy_actions(actions, parent, options, *, operation):
    """Verify retained one-time actions against resulting rows, without mutating data."""
    issues = validate_action_scope(actions, options, operation=operation)
    if issues:
        return issues

    def issue(code, field):
        return {"code": code, "field": field}

    copies = actions.get("copyConversion", [])
    if actions.get("copyCostToRevenue"):
        cost = [r for r in options if r.get("PlannedForCode") == "COST"]
        revenue = [r for r in options if r.get("PlannedForCode") == "REVENUE"]
        if (
            parent.get("PlanOptionCode") != "COST_AND_REV_SEP"
            or len(cost) != 1
            or len(revenue) != 1
        ):
            issues.append(
                issue("COPY_COST_REQUIRES_SEPARATE_MODE", "copyCostToRevenue")
            )
        else:
            for field in sorted(COST_TO_REVENUE_FIELDS):
                if cost[0].get(field, "") != revenue[0].get(field, ""):
                    issues.append(issue("COPIED_COST_TO_REVENUE_CONFLICT", field))
    for side in copies:
        matches = [row for row in options if row.get("PlannedForCode") == side]
        if len(matches) != 1:
            issues.append(issue("INVALID_CONVERSION_COPY_SCOPE", "copyConversion"))
            continue
        row = matches[0]
        for kind in ("Cost", "Rev"):
            if (kind == "Rev" and side == "COST") or (
                kind == "Cost" and side == "REVENUE"
            ):
                continue
            source = (
                "Pc" if parent.get("PlanInMultiCurrFlag") == "Y" else "RateSch"
            ) + kind
            if not row.get(source + "RateType") or not row.get(source + "RateDateType"):
                issues.append(issue("CONVERSION_COPY_SOURCE_REQUIRED", source))
            for prefix in ("Pc", "Pfc", "RateSch"):
                for suffix in CONVERSION_COPY_SUFFIXES:
                    field = prefix + kind + suffix
                    if row.get(field, "") != row.get(source + suffix, ""):
                        issues.append(issue("COPIED_CONVERSION_CONFLICT", field))
            if parent.get("PlanInMultiCurrFlag") == "Y":
                field = "SpecPfc" + kind + "AtProjLevel"
                if row.get(field) != row.get("SpecPc" + kind + "AtProjLevel"):
                    issues.append(issue("COPIED_CONVERSION_CONFLICT", field))
    return issues


def validate_option(
    row,
    parent=None,
    *,
    creating=True,
    copy_conversion=False,
    project_type="nonsponsored",
    explicit_conversion_roles=(),
    retained_native_defaults=False,
    retained_conversion_roles=(),
    planning_currency_count=None,
):
    """Check supplied/resulting values without modifying them or echoing business data."""
    parent = parent or {
        "PlanClassCode": "BUDGET",
        "PlanOptionCode": "COST_ONLY",
        "PlanInMultiCurrFlag": "N",
    }
    issues = []

    def check(ok, code, field):
        if not ok:
            issues.append({"code": code, "field": field})

    check(set(row) <= OPTION_FIELDS, "HELD_OPTION_COLUMN", MEMBER)
    cls, side, cal = (
        parent.get("PlanClassCode"),
        row.get("PlannedForCode"),
        row.get("TimePhasedCode"),
    )
    native_profile = creating or retained_native_defaults
    native_values = native_option_defaults(parent, side, cal) if native_profile else {}
    # The owner can enable retained-profile validation only after establishing
    # exact baseline identity and unchanged source-dependent fields. The row
    # must still match the qualified tuple; this is never a generic exemption.
    deferred_source = native_profile and deferred_generation_default(
        row, parent, historical=retained_native_defaults)
    # These fields have no general customization route. Only their exact native
    # create representation is newly supported; the update owner must compare
    # them with the baseline before passing retained values here.
    for field in ("BudgetCreationMethod", "ExlDispPlanVerCompVal"):
        if creating and field in row:
            check(row[field] == native_values.get(field, ""),
                  "NATIVE_CREATE_DEFAULT_CUSTOMIZATION_HELD", field)
    for k, v in FIXED.items():
        if not creating and k not in {
            "PlanOptionLevelCode",
            "ObjectTypeCode",
            "PlanTypeCode",
        }:
            continue
        check(row.get(k) == v, "INVALID_OPTION_CONTEXT", k)
    for k in OPTION_FLAGS | set(MEASURES):
        if k in row and row[k] != "":
            check(row[k] in {"Y", "N"}, "INVALID_Y_N", k)
    for k in set(CREATE_DEFAULTS) | {LINK, "Name", "Name1", "Name4"}:
        # Existing omitted/blank display settings predate this create default.
        if not creating and k == "ExlDispCurConMultTra":
            continue
        check(k in row, "MISSING_REQUIRED_OPTION_VALUE", k)
        if k not in {"Name", "Name1", "Name4"} and (creating or k != "NtpRateDateType"):
            native_assignment_null = (
                native_profile and k == "AsgnResInSingleCurrFlag"
                and parent.get("PlanInMultiCurrFlag") == "Y"
                and parent.get("PlanOptionCode") == "COST_AND_REV_SEP"
                and side == "REVENUE"
                and native_values.get(k) == ""
                and row.get(k) == ""
            )
            check(
                isinstance(row.get(k), str)
                and (bool(row[k].strip()) or native_assignment_null),
                "MISSING_REQUIRED_OPTION_VALUE",
                k,
            )
    check(
        side in MODES.get(parent.get("PlanOptionCode"), ()),
        "INVALID_PLANNED_FOR",
        "PlannedForCode",
    )
    check(
        (
            cal == "A" and cls == "BUDGET"
            if project_type == "sponsored"
            else cal in {"G", "P", "N"}
        ),
        "PROJECT_TYPE_CALENDAR_OR_CLASS_CONFLICT",
        "TimePhasedCode",
    )
    if cal == "A":
        # The original-choice guard rejects a requested Award profile. Native
        # rows may contain the independently derived inherited alias; the full
        # reference gate validates its exact target value and provenance scope.
        from native_ui_defaults import inherited_award_profile_scope
        if creating and inherited_award_profile_scope(parent, row):
            check(bool(row.get("Name", "").strip()), "AWARD_DEFAULT_PROFILE_ALIAS_REQUIRED", "Name")
        else:
            issues.extend(award_profile_choice_issues(row, creating=creating, calendar=cal))
        check(
            row.get("ManualSpreadFlag", "N") == "N",
            "AWARD_MANUAL_SPREAD_NOT_APPLICABLE",
            "ManualSpreadFlag",
        )
    check(
        row.get("PlanLevelCode") in {"A", "P", "T"},
        "INVALID_PLANNING_LEVEL",
        "PlanLevelCode",
    )
    check(
        row.get("PlanInMultiCurrFlag") == parent.get("PlanInMultiCurrFlag"),
        "MULTICURRENCY_FLAG_CONFLICT",
        "PlanInMultiCurrFlag",
    )
    if creating:
        # The native create service rejects this pair with PJO-2205503 even
        # though historical/UI-created single-currency records can store Y.
        # Do not apply this create rule to an unchanged retained update value.
        check(
            row.get("AsgnResInSingleCurrFlag") != "Y"
            or parent.get("PlanInMultiCurrFlag") == "Y",
            "ASGN_SINGLE_CURRENCY_REQUIRES_MULTICURRENCY",
            "AsgnResInSingleCurrFlag",
        )
    check(
        row.get("AmountSetTypeCode") == side
        or (
            not creating
            and side == "COST_AND_REV_TOGETHER"
            and row.get("AmountSetTypeCode") == "ALL"
        ),
        "INVALID_AMOUNT_SET_TYPE",
        "AmountSetTypeCode",
    )
    issues.extend(amount_choice_issues(row, side))
    check(row.get("Name1") == "", "RBS_REFERENCE_ROUTE_HELD", "Name1")
    if cal in {"G", "P"}:
        check(bool(row.get("Name", "").strip()), "PERIOD_PROFILE_REQUIRED", "Name")
    elif cal == "N":
        check(row.get("Name") == "", "NONPERIODIC_PROFILE_CONFLICT", "Name")
        check(
            bool(row.get("NtpRateDateType")),
            "DERIVATION_DATE_TYPE_REQUIRED",
            "NtpRateDateType",
        )
        check(
            row.get("ExlPeriodicLayout", "NON_PERIODIC") == "NON_PERIODIC",
            "NONPERIODIC_LAYOUT_REQUIRED",
            "ExlPeriodicLayout",
        )
        if cls == "FORECAST":
            check(
                row.get("AllowFcstAmtCarryFlag") == "Y"
                and row.get("GenActAmtsThruCode") == "CURRENT_PERIOD",
                "NONPERIODIC_FORECAST_FORCED_VALUES",
                "TimePhasedCode",
            )
    if creating and cls == "BUDGET" and row.get("PlanLevelCode") in {"P", "T"}:
        check("MapActSummaryFlag" in row, "MISSING_REQUIRED_OPTION_VALUE", "MapActSummaryFlag")
    issues.extend(summary_choice_issues(row, parent))
    if row.get("ManualSpreadFlag") == "Y":
        check(
            cal in {"G", "P"},
            "MANUAL_SPREAD_REQUIRES_PERIODIC_CALENDAR",
            "ManualSpreadFlag",
        )
    if creating:
        check(
            row.get("UsePlanningRatesFlag") == "N",
            "PER_BU_PLANNING_RATE_CONFIGURATION_HELD",
            "UsePlanningRatesFlag",
        )
        if cal == "A":
            check(
                row.get("ExlPeriodicLayout") == "NON_PERIODIC",
                "AWARD_LAYOUT_REQUIRED",
                "ExlPeriodicLayout",
            )
        elif (periodic_cost_layout_scope(parent, side, cal)
              and project_type == "nonsponsored"
              and all(row.get(k) == v for k, v in {
                  "PlanOptionLevelCode": "PLAN_TYPE", "ObjectTypeCode": "PROJECT",
                  "PlanTypeCode": "FINANCIAL_PLAN",
              }.items())):
            check(
                row.get("ExlPeriodicLayout") == "NON_PERIODIC",
                "NATIVE_PERIODIC_LAYOUT_DEFAULT_REQUIRED",
                "ExlPeriodicLayout",
            )
        elif cal != "N":
            check(
                not row.get("ExlPeriodicLayout"),
                "EXCEL_LAYOUT_CUSTOMIZATION_HELD",
                "ExlPeriodicLayout",
            )
    if cls != "FORECAST":
        check(
            row.get("AllowFcstAmtCarryFlag") == "N",
            "FORECAST_SETTING_ON_BUDGET",
            "AllowFcstAmtCarryFlag",
        )
        check(
            row.get("AllowNegEtcFlag") == "N",
            "FORECAST_SETTING_ON_BUDGET",
            "AllowNegEtcFlag",
        )
        for k in ("EtcMethodCode", "GenActAmtsThruCode"):
            native_etc = (
                native_profile and k == "EtcMethodCode"
                and native_values.get(k) == "REMAINING_PLAN"
                and row.get(k) == native_values[k]
            )
            check(not row.get(k) or native_etc, "FORECAST_SETTING_ON_BUDGET", k)
    if row.get("EtcMethodCode"):
        check(
            row["EtcMethodCode"]
            in {
                "COST_PERF_INDEX_BASED",
                "MANUAL_ENTRY",
                "PLAN_TO_COMPLETE",
                "REMAINING_PLAN",
            },
            "INVALID_ETC_METHOD",
            "EtcMethodCode",
        )
    if row.get("GenActAmtsThruCode"):
        check(
            row["GenActAmtsThruCode"]
            in {"CURRENT_PERIOD", "PRIOR_PERIOD", "LAST_PERIOD"},
            "INVALID_ACTUALS_CUTOFF",
            "GenActAmtsThruCode",
        )
    if row.get("MarginDerivedFromCode"):
        check(
            side != "REVENUE" and row["MarginDerivedFromCode"] in {"B", "R"},
            "INVALID_MARGIN_BASIS",
            "MarginDerivedFromCode",
        )
    if row.get("CurrencyType"):
        check(
            row["CurrencyType"] in {"PC", "PFC"},
            "INVALID_REPORTING_CURRENCY",
            "CurrencyType",
        )
    issues.extend(commitment_choice_issues(row, parent, side))
    if row.get("GenRetManLineFlag") == "Y":
        check(bool(row.get("Name4")), "GENERATION_SOURCE_REQUIRED", "GenRetManLineFlag")
    if row.get("RevClassificationMethod"):
        check(
            side != "COST" or (
                native_profile and cls == "FORECAST"
                and row["RevClassificationMethod"] == native_values.get("RevClassificationMethod")
            ),
            "REVENUE_METHOD_REQUIRES_REVENUE", "RevClassificationMethod"
        )
    if row.get("GenInclBillEventFlag") == "Y":
        check(side != "COST", "BILL_EVENTS_REQUIRE_REVENUE", "GenInclBillEventFlag")
    if any(
        row.get(k) == "Y"
        for k in (
            "RetOverRatesFrmSrcFlag",
            "RetainSourceSpreadFlag",
            "GenInclBillEventFlag",
        )
    ):
        check(bool(row.get("Name4")) or deferred_source,
              "GENERATION_SOURCE_REQUIRED", "Name4")
    if row.get("GenSrcCode") or row.get("Name4") or row.get("GenSrcPlanVerCode"):
        check(
            (row.get("GenSrcCode") == "FINANCIAL_PLAN" and bool(row.get("Name4")))
            or deferred_source,
            "GENERATION_SOURCE_ROUTE_HELD_OR_MISSING",
            "Name4",
        )
    derivation = row.get("NtpRateDateType")
    if derivation:
        eligible = {"START_DATE_" + str(cls)}
        if cal == "N":
            eligible |= {"END_DATE_" + str(cls), "SYSTEM_DATE", "FIXED_DATE"}
        if side != "REVENUE":
            eligible.add("EFFECTIVE_RATE_DATE")
        check(derivation in eligible, "INVALID_DERIVATION_DATE_TYPE", "NtpRateDateType")
        check(
            derivation != "FIXED_DATE" or bool(row.get("NtpRateDate")),
            "FIXED_DATE_REQUIRED",
            "NtpRateDate",
        )
    for role in ROLES:
        fields = [role + s for s in ("RateType", "RateDateType", "RateDate")]
        if (creating and role.endswith('Rev')
                and combined_budget_revenue_default_scope(parent, side, cal)
                and not row.get(fields[0]) and not row.get(fields[2])):
            check(row.get(fields[1]) == native_values[fields[1]],
                  'NATIVE_REVENUE_DATE_DEFAULT_REQUIRED', fields[1])
        supplied = any(row.get(k) for k in fields)
        if not supplied:
            continue
        if (role not in explicit_conversion_roles
                and (creating or role in retained_conversion_roles)
                and default_conversion_triplet(row, parent, role)):
            # A source-backed date-type default with no selected rate type is
            # stored setup state, not a requested conversion. An update owner
            # may identify only unchanged baseline triplets as retained. Explicit
            # conversion requests continue through every ordinary guard below.
            continue
        revenue = role.endswith("Rev")
        check(
            not (revenue and side == "COST" or not revenue and side == "REVENUE"),
            "INAPPLICABLE_CONVERSION_ROLE",
            role,
        )
        active_family = role.startswith("RateSch") or (
            parent.get("PlanInMultiCurrFlag") == "Y"
        )
        if not active_family and not creating:
            continue  # Existing inactive copies are retained, never interpreted as new choices.
        if (
            active_family
            and not role.startswith("RateSch")
            and row.get("Spec" + role + "AtProjLevel") == "Y"
            and not creating
        ):
            continue  # Existing stored values can remain while definition is deferred to project.
        if not active_family and copy_conversion:
            source = (
                "Pc" if parent.get("PlanInMultiCurrFlag") == "Y" else "RateSch"
            ) + ("Rev" if revenue else "Cost")
            check(
                all(
                    row.get(role + suffix, "") == row.get(source + suffix, "")
                    for suffix in ("RateType", "RateDateType", "RateDate")
                ),
                "COPIED_CONVERSION_CONFLICT",
                role,
            )
        else:
            check(active_family, "INACTIVE_CONVERSION_FIELD_FAMILY", role)
        control = "Spec" + role + "AtProjLevel"
        check(
            not active_family or role.startswith("RateSch") or row.get(control) == "N",
            "CONVERSION_DEFERRED_TO_PROJECT",
            role,
        )
        check(
            bool(row.get(fields[0])) and row.get(fields[0]) != "User",
            "CONVERSION_RATE_TYPE_REQUIRED_OR_USER_EXCLUDED",
            fields[0],
        )
        dt = row.get(fields[1])
        check(
            dt in {"FIXED_DATE", "START_DATE_" + str(cls), "END_DATE_" + str(cls)},
            "INVALID_CONVERSION_DATE_TYPE",
            fields[1],
        )
        # Planning-currency setup date is nullable in the native EO and UI.
        # Planning-currency qualification and the separate source-qualified
        # no-child PcCost branch below do not change PFC, derivation, other
        # amount/class/calendar branches or update guards.
        optional_planning_cost_date = (
            creating and project_type == "nonsponsored"
            and cls == "BUDGET" and parent.get("PlanOptionCode") == "COST_ONLY"
            and parent.get("PlanInMultiCurrFlag") == "Y"
            and side == "COST" and cal == "P" and role == "RateSchCost"
            and all(row.get(k) == value for k, value in {
                "PlanOptionLevelCode": "PLAN_TYPE", "ObjectTypeCode": "PROJECT",
                "PlanTypeCode": "FINANCIAL_PLAN",
            }.items())
        )
        optional_project_cost_date = (
            creating and project_type == "nonsponsored"
            and cls == "BUDGET" and parent.get("PlanOptionCode") == "COST_ONLY"
            and parent.get("PlanInMultiCurrFlag") == "Y"
            and side == "COST" and cal == "P" and role == "PcCost"
            and type(planning_currency_count) is int and planning_currency_count == 0
            and all(row.get(k) == value for k, value in {
                "PlanOptionLevelCode": "PLAN_TYPE", "ObjectTypeCode": "PROJECT",
                "PlanTypeCode": "FINANCIAL_PLAN",
            }.items())
        )
        check(
            dt != "FIXED_DATE" or bool(row.get(fields[2]))
            or optional_planning_cost_date or optional_project_cost_date,
            "FIXED_DATE_REQUIRED",
            fields[2],
        )
        check(
            dt == "FIXED_DATE" or not row.get(fields[2]),
            "INACTIVE_FIXED_DATE",
            fields[2],
        )
    return issues
