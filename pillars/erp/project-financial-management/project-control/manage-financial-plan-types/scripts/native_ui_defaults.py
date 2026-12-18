"""Source create state plus scoped customer-directed N decisions; no I/O or IDs.

See references/native-ui-create-defaults.md for native methods and lifecycle.
These functions describe new-record defaults, never historical update defaults.
"""

PARENT_LINK = "PJO_FINANCIAL_PLAN_TYPE.Name"


def inherited_award_profile_scope(parent, option):
    """Bounded create branches retaining the initial seeded P profile."""
    side = {"COST_ONLY": "COST", "COST_AND_REV_TOGETHER": "COST_AND_REV_TOGETHER"}.get(
        parent.get("PlanOptionCode"))
    return (parent.get("PlanClassCode") == "BUDGET"
            and parent.get("PlanInMultiCurrFlag") == "Y"
            and parent.get("PlanTypeCode", "FINANCIAL_PLAN") == "FINANCIAL_PLAN"
            and side is not None and side == option.get("PlannedForCode")
            and option.get("TimePhasedCode") == "A")
OPTION_LINK = "PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"
EXCEL_MEMBER = "ORA_PJO_FIN_PLAN_TYPE_EXCEL_OPT.csv"
PROFILE_ID = "pjo-ui-create-customer-n-20261127-v2"
EXPORT_OPTIONS_PROFILE_ID = "pjo-ui-standard-export-options-customer-n-20261127-v2"
CUSTOMER_N_AUTHORITY = "references/native-ui-create-defaults.md#customer-directed-n-values-082"
ROLES = ("PcCost", "PcRev", "PfcCost", "PfcRev", "RateSchCost", "RateSchRev")

# ExcelOptionsResultEO.xml has 198 declarative N defaults. PlanTypeEOImpl.create
# adds PcConCr/PcConRr/PlcConCr/PlcConRr and selects the 14 standard COST columns.
# Enumerate qualified fields: a new native column must never silently default N.
EXCEL_Y = frozenset("""
BcEffctRate BcEffectMult BcTotal FromDate PlanningCurrency PlanningResource
RcEffctRate RcTotal SpreadCurve TaskName TaskNumber TillDate TotQty UnitOfMeasure
""".split())
EXCEL_N = frozenset("""
ActAmtBc ActAmtQty ActAmtRc BcCommExtComm BcCommPcExtComm BcCommPcPo BcCommPcReq
BcCommPcSupInv BcCommPlcExtComm BcCommPlcPo BcCommPlcReq BcCommPlcSupInv BcCommPo
BcCommReq BcCommSuppInv BcCurBslnBud BcOrgBslnBud BcPcActAmt BcPcCurBslnBud BcPcEac
BcPcEtc BcPcOrgBslnBud BcPcTotComm BcPcTotal BcPlcActAmt BcPlcCurBslnBud BcPlcEac
BcPlcEtc BcPlcOrgBslnBud BcPlcTotComm BcPlcTotal BcStandMult BcStandRate Changed
CurBslnBudQty EacBc EacQty EacRc Errors EtcBc EtcQty EtcRc FlaggedForDeletion
MarActAmt MarEac MarEtc MarPcActAmt MarPcCurBslnBud MarPcEac MarPcEtc MarPcOrgBslnBud
MarPcTotComm MarPcTotal MarPerActAmt MarPerEac MarPerEtc MarPerTotComm MarPlcAa
MarPlcCurBslnBud MarPlcEac MarPlcEtc MarPlcOrgBslnBud MarPlcTc MarPlcTotal MarTotComm
MargCurrBslnBud MargOrgBslnBud MargPercBud MargPercCurBslnBud MargPercOrgBslnBud
MarginBudget OrgBslnBudQty PcConCr PcConCrDate PcConCrDateType PcConCrType PcConRr
PcConRrDate PcConRrDateType PcConRrType Period PeriodicFromDate PeriodicToDate
PlcConCr PlcConCrDate PlcConCrDateType PlcConCrType PlcConRr PlcConRrDate
PlcConRrDateType PlcConRrType PreFcstMarPcAa PreFcstMarPcEac PreFcstMarPcEtc
PreFcstMarPerAa PreFcstMarPerEac PreFcstMarPerEtc PreFcstMarPlcAa PreFcstMarPlcEac
PreFcstMarPlcEtc PreFcstRevPcAa PreFcstRevPcEac PreFcstRevPcEtc PreFcstRevPlcAa
PreFcstRevPlcEac PreFcstRevPlcEtc PrevFcstRevEac PrevFrcstBcAct PrevFrcstBcEac
PrevFrcstBcEtc PrevFrcstQtyAct PrevFrcstQtyEac PrevFrcstQtyEtc PrevFrcstRcAct
PrevFrcstRcEac PrevFrcstRcEtc PrvFcstMarActAmt PrvFcstMarEac PrvFcstMarEtc
PrvFcstRevEtc PrvFrcstRcPcEtc PrvFtBcPcActAmt PrvFtBcPcEac PrvFtBcPcEtc
PrvFtBcPlcActAmt PrvFtBcPlcEac PrvFtBcPlcEct PrvFtRcPcActAmt PrvFtRcPcEac
PrvFtRcPlcActAmt PrvFtRcPlcEac PrvFtRcPlcEtc QtyCommExtComm QtyCommPo QtyCommReq
QtyCommSuppInv RcCommExtComm RcCommPcExtComm RcCommPcPo RcCommPcReq RcCommPcSupInv
RcCommPlcExtComm RcCommPlcPo RcCommPlcReq RcCommPlcSupInv RcCommPo RcCommReq
RcCommSuppInv RcCurBslnBud RcOrgBslnBud RcPcActAmt RcPcCurBslnBud RcPcEac RcPcEtc
RcPcOrgBslnBud RcPcTotComm RcPcTotal RcPlcActAmt RcPlcCurBslnBud RcPlcEac RcPlcEtc
RcPlcOrgBslnBud RcPlcTotComm RcPlcTotal RcStandRate ResourceClass RevActAmt
RevCurBslnBud RevEac RevEffctRate RevEtc RevOrgBslnBud RevPcCurBslnBud RevPcEac
RevPcEtc RevPcOrgBslnBud RevPcTotal RevPlcCurBslnBud RevPlcEac RevPlcEtc
RevPlcOrgBslnBud RevPlcTotal RevStdRate RevTotal Status TotCommBc TotCommQty TotCommRc
""".split())
EXCEL_FIELDS = EXCEL_Y | EXCEL_N
assert len(EXCEL_FIELDS) == 202 and not EXCEL_Y & EXCEL_N


def customer_n_scope(parent, side, calendar):
    """Customer-approved new multicurrency/None branches, never an execution waiver."""
    if parent.get("PlanInMultiCurrFlag") != "Y" or calendar != "N":
        return False
    cls, mode = parent.get("PlanClassCode"), parent.get("PlanOptionCode")
    return ((cls == "BUDGET" and side in {
        "COST_ONLY": {"COST"},
        "COST_AND_REV_TOGETHER": {"COST_AND_REV_TOGETHER"},
        "COST_AND_REV_SEP": {"COST", "REVENUE"},
    }.get(mode, set())) or
        (cls == "FORECAST" and mode == "COST_ONLY" and side == "COST"))


def periodic_cost_layout_scope(parent, side, calendar):
    """Bounded periodic Budget create profiles; no layout customization."""
    return (parent.get("PlanClassCode") == "BUDGET"
            and parent.get("PlanInMultiCurrFlag") == "Y"
            and parent.get("PlanTypeCode", "FINANCIAL_PLAN") == "FINANCIAL_PLAN"
            and calendar == "P"
            and side in {
                "COST_ONLY": {"COST"},
                "COST_AND_REV_TOGETHER": {"COST_AND_REV_TOGETHER"},
            }.get(parent.get("PlanOptionCode"), set()))


def combined_budget_revenue_default_scope(parent, side, calendar):
    """Source-qualified combined Budget profiles; no explicit conversion choice."""
    return (parent.get('PlanClassCode') == 'BUDGET'
            and parent.get('PlanOptionCode') == 'COST_AND_REV_TOGETHER'
            and parent.get('PlanInMultiCurrFlag') == 'Y'
            and parent.get('PlanTypeCode', 'FINANCIAL_PLAN') == 'FINANCIAL_PLAN'
            and side == 'COST_AND_REV_TOGETHER' and calendar in {'P','A'})


def option_defaults(parent, side, calendar=None):
    """Apply the UI's Budget/COST create, then requested class/amount branches.

    Calendar/profile and explicitly chosen conversions are resolved elsewhere.
    No period-profile IDs, source-plan IDs or resolved business references occur.
    """
    cls = parent.get("PlanClassCode")
    mode = parent.get("PlanOptionCode")
    values = {
        "CurrencyType": "PFC",
        "GenSrcCode": "FINANCIAL_PLAN",
        "GenSrcPlanVerCode": "",
        "EtcMethodCode": "",
        "RevClassificationMethod": "RATE_BASED" if side != "COST" else "",
        "MarginDerivedFromCode": "" if side == "REVENUE" else "B",
        "RetOverRatesFrmSrcFlag": "Y",
        "RetainSourceSpreadFlag": "N",
        "ManualSpreadFlag": "N",
        "BudgetCreationMethod": "",
        "ExlDispPlanVerCompVal": "N",
        "GenRetManLineFlag": "N",
        "GenInclBillEventFlag": "N",
        "GenInclOpencommFlag": "N",
    }
    if periodic_cost_layout_scope(parent, side, calendar):
        # PlanningOptionEOImpl.defaultCrPlTypePlOptions selects P at6638-6641
        # then NON_PERIODIC at6701. This is a hidden layout default, not a
        # calendar change or an Excel child/measure customization.
        values["ExlPeriodicLayout"] = "NON_PERIODIC"
    for role in ROLES:
        for suffix in ("RateType", "RateDateType", "RateDate"):
            values[role + suffix] = ""
    if cls == "FORECAST":
        values.update(EtcMethodCode="REMAINING_PLAN",
                      GenSrcPlanVerCode="CURRENT_APPROVED",
                      RevClassificationMethod="RATE_BASED")
        for role in ROLES:
            values[role + "RateDateType"] = "START_DATE_FORECAST"
    elif side == "REVENUE" or combined_budget_revenue_default_scope(parent, side, calendar):
        for role in ROLES:
            if role.endswith("Rev"):
                values[role + "RateDateType"] = "START_DATE_BUDGET"
    if mode == "COST_AND_REV_SEP":
        values["BudgetCreationMethod"] = "DEFINE_SOURCE"
        if side == "REVENUE":
            values.update(EtcMethodCode="REMAINING_PLAN",
                          GenSrcPlanVerCode=("CURRENT_BASELINED" if cls == "BUDGET"
                                              else "CURRENT_APPROVED"),
                          ExlDispPlanVerCompVal="Y")
            if parent.get("PlanInMultiCurrFlag") == "Y":
                values["AsgnResInSingleCurrFlag"] = ""
    # Calendar/currency/mode alone is not an explicit retention decision.
    # Keep the source initializer Y; requested settings or the separately
    # qualified customer-selected action may materialize N at their owners.
    return values


def deferred_generation_default(row, parent, *, historical=False):
    """Exact unselected generation-source state, independent of the ETC choice.

    ETC remains subject to its existing class/side/lookup validation. It does
    not select a source plan and must not acquire a source-reference requirement
    merely because new rows now materialize the UI's retention default.
    """
    if row.get("Name4") or row.get("GenSrcCode") != "FINANCIAL_PLAN":
        return False
    expected = option_defaults(parent, row.get("PlannedForCode"), row.get("TimePhasedCode"))
    if (expected["RetOverRatesFrmSrcFlag"] == "Y"
            and row.get("RetOverRatesFrmSrcFlag") == "N"):
        # An explicitly unselected retention control does not select a source.
        # The owning create validator requires the retained business choice;
        # historical owners independently prove exact unchanged baseline state.
        # Every other member of this unselected-source tuple stays exact.
        expected["RetOverRatesFrmSrcFlag"] = "N"
    return (
        all(row.get(k, "") == expected[k] for k in
            ("GenSrcCode", "GenSrcPlanVerCode",
             "RevClassificationMethod", "RetOverRatesFrmSrcFlag",
             "RetainSourceSpreadFlag"))
        and all(row.get(k, "N") == "N" for k in
                ("GenRetManLineFlag", "GenInclBillEventFlag"))
        and (row.get("GenInclOpencommFlag", "N") == "N" or
             (row.get("GenInclOpencommFlag") == "Y" and
              parent.get("PlanClassCode") == "FORECAST" and
              row.get("PlannedForCode") != "REVENUE"))
    )


def default_conversion_triplet(row, parent, role):
    expected = option_defaults(parent, row.get("PlannedForCode"), row.get("TimePhasedCode"))
    date_type = expected.get(role + "RateDateType")
    return bool(date_type) and (
        not row.get(role + "RateType")
        and row.get(role + "RateDateType") == date_type
        and not row.get(role + "RateDate")
    )


def excel_row(parent, side, *, initialize_standard_export_options=False, calendar=None):
    """Exact standard new-option child; customization is not supported here."""
    row = {field: "N" for field in EXCEL_FIELDS}
    row.update({field: "Y" for field in EXCEL_Y})
    cls, mode = parent["PlanClassCode"], parent["PlanOptionCode"]
    if side == "COST_AND_REV_TOGETHER":
        row.update(RevEffctRate="Y", RevTotal="Y", MarginBudget="Y")
        if cls == "FORECAST":
            row.update({field: "N" for field in
                        ("TotQty", "RevTotal", "RcTotal", "BcTotal", "MarginBudget")})
            row.update({field: "Y" for field in
                        ("ActAmtQty", "ActAmtRc", "EacQty", "EacRc", "EtcBc",
                         "EtcQty", "EtcRc", "EacBc", "RevEac", "RevEtc",
                         "RevActAmt", "ActAmtBc", "MarEac")})
    elif side == "REVENUE":
        row.update({field: "N" for field in
                    ("RcTotal", "RcEffctRate", "BcEffctRate", "BcTotal", "BcEffectMult")})
        row.update(RevTotal="Y", RevEffctRate="Y")
        if mode == "COST_AND_REV_SEP":
            # This is a new EO, unlike revenue-only which reuses the initial
            # COST EO. XML has no default and the new-row branch has no setter.
            row.update({field: "" for field in
                        ("PcConCr", "PcConRr", "PlcConCr", "PlcConRr")})
        if cls == "FORECAST":
            row.update(TotQty="N", RevTotal="N")
            row.update({field: "Y" for field in
                        ("ActAmtQty", "EacQty", "EtcQty", "RevActAmt", "RevEac", "RevEtc")})
            if mode == "COST_AND_REV_SEP":
                # This flag controls inclusion of the Excel deletion column;
                # it is not a request to delete a Fusion configuration row.
                row["FlaggedForDeletion"] = "Y"
    if initialize_standard_export_options is True:
        # PlanningOptionBean always includes RESOURCE_CLASS in the standard
        # displayed selection; updateSelectedValues writes that selection as Y.
        # This is an explicit create lifecycle action, not the base EO default.
        row["ResourceClass"] = "Y"
        # updateSelectedValues explicitly writes N for each absent conversion
        # display token. The new separate REVENUE EO starts with nulls here.
        for field in ("PcConCr", "PcConRr", "PlcConCr", "PlcConRr"):
            if row[field] == "":
                row[field] = "N"
        if customer_n_scope(parent, side, calendar):
            # Explicit customer-approved values for these observed branches.
            # Base EO flags, unrelated branches and execution holds are unchanged.
            if cls == "FORECAST" and side == "COST":
                row.update(RcTotal="N", BcTotal="N", TotQty="N")
            elif cls == "BUDGET" and mode == "COST_AND_REV_SEP" and side == "REVENUE":
                row.update(RevTotal="N", RevEffctRate="N")
    return {PARENT_LINK: parent["Name"], OPTION_LINK: side, **row}
