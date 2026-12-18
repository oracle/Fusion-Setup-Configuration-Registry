"""Check supplied reference evidence in memory. Acquisition/authentication remain core-owned."""

from datetime import datetime, timezone
import hashlib
import json
from create_option_contract import MODES
from financial_lovs import candidates, lookup_type, LovError
from native_ui_defaults import deferred_generation_default, inherited_award_profile_scope


class EvidenceError(ValueError):
    pass


class _EvidencePending(Exception):
    """Unqualified authority cannot establish an invalid business selection."""
    def __init__(self, missing, checked):
        self.missing = sorted(set(missing))
        self.checked = sorted(set(checked))
        super().__init__("REFERENCE_EVIDENCE_NOT_READY")


def fingerprint(sources):
    records = [{"member": x["member"], "text": x["text"]} for x in sources]
    records.sort(key=lambda x: x["member"])
    return hashlib.sha256(
        json.dumps(
            records, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
    ).hexdigest()


def _check(model, operation, baseline, context, intent, *, parse, dateparse, origin,
           stop_after_identity_profiles, derived_award_aliases=None):
    """Shared predicates; scope is fixed by the two internal workflow entry points."""
    context = context or {}
    issues, missing, checked = [], [], []
    parent_member = "PJO_FINANCIAL_PLAN_TYPE.csv"
    option_member = "PJO_PLAN_OPTION_GEN_OPT.csv"
    set_member = "ORA_PJO_FIN_PLAN_TYPE_SET_ASMT.csv"
    tl_member = "PJO_FINANCIAL_PLAN_TYPE_TRANSLATION.csv"
    cur_member = "PJO_PLAN_OPTION_CUR_SETTING.csv"
    link = "PJO_FINANCIAL_PLAN_TYPE.Name"
    t = model["tables"]
    p = t[parent_member][0]
    name = p["Name"]
    def require(ok, code):
        if not ok:
            raise EvidenceError(code)

    def evidence_require(ok, code):
        if not ok:
            missing.append(code)
            raise _EvidencePending(missing, checked)

    def reference_origin(value, key):
        try:
            return origin(value)
        except (ValueError, TypeError):
            evidence_require(False, "REFERENCE_TARGET_INVALID:" + key)

    evidence_require(isinstance(context, dict), "INVALID_REFERENCE_CONTEXT")
    receipts = context.get("receipts", {})

    def receipt(key, task=None, sources=None):
        value = receipts.get(key)
        if value is None:
            evidence_require(False, "EVIDENCE_RECEIPT:" + key)
        evidence_require(
            isinstance(value, dict)
            and value.get("environment")
            and reference_origin(value["environment"], key)
                == reference_origin(context["environment"], "context"),
            "REFERENCE_TARGET_MISMATCH:" + key,
        )
        if task:
            evidence_require(
                value.get("taskCode") == task
                and value.get("status") == "COMPLETED"
                and isinstance(value.get("processId"), str)
                and bool(value["processId"]),
                "EXPORT_RECEIPT_INVALID:" + key,
            )
        try:
            captured = datetime.fromisoformat(
                value["capturedAt"].replace("Z", "+00:00")
            )
            age = (datetime.now(timezone.utc) - captured).total_seconds()
        except (KeyError, ValueError, TypeError):
            evidence_require(False, "REFERENCE_CAPTURE_TIME_INVALID:" + key)
        evidence_require(
            captured.tzinfo is not None
            and type(value.get("maxAgeSeconds")) is int
            and value["maxAgeSeconds"] > 0
            and 0 <= age <= value["maxAgeSeconds"],
            "REFERENCE_EXPIRED_OR_FUTURE:" + key,
        )
        if sources is not None:
            try:
                digest = fingerprint(sources)
            except (KeyError, TypeError, ValueError):
                evidence_require(False, "REFERENCE_CONTENT_INVALID:" + key)
            evidence_require(
                value.get("nativeSourcesSha256") == digest,
                "REFERENCE_CONTENT_MISMATCH:" + key,
            )
        checked.append(key)
        return True

    def collection(key, route, fields):
        value = context.get(key)
        if value is None:
            evidence_require(False, "REFERENCE:" + key)
        evidence_require(
            isinstance(value, dict) and value.get("route") == route,
            "REFERENCE_ROUTE_MISMATCH:" + key,
        )
        receipt(key)
        pages = value.get("pages")
        evidence_require(
            isinstance(pages, list) and bool(pages), "MISSING_REFERENCE_PAGES:" + key
        )
        output, offset = [], 0
        for i, page in enumerate(pages):
            evidence_require(
                isinstance(page, dict)
                and isinstance(page.get("items"), list)
                and type(page.get("offset")) is int
                and page["offset"] == offset
                and type(page.get("count")) is int
                and page["count"] == len(page["items"])
                and type(page.get("hasMore")) is bool
                and page["hasMore"] == (i < len(pages) - 1)
                and (bool(page["items"]) or not page["hasMore"]),
                "INCOMPLETE_REFERENCE_PAGINATION:" + key,
            )
            evidence_require(
                all(
                    isinstance(x, dict) and all(f in x for f in fields)
                    for x in page["items"]
                ),
                "REFERENCE_FIELDS_MISSING:" + key,
            )
            output.extend(page["items"])
            offset += len(page["items"])
        digest = hashlib.sha256(
            json.dumps(
                pages, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode()
        ).hexdigest()
        evidence_require(
            receipts[key].get("responseSha256") == digest,
            "REFERENCE_RESPONSE_CONTENT_MISMATCH:" + key,
        )
        return output

    def exact(items, field, value, key):
        if items is None:
            return None
        hits = [x for x in items if x.get(field) == value]
        require(len(hits) == 1, "REFERENCE_ZERO_OR_MANY:" + key)
        return hits[0]

    if not context.get("environment"):
        evidence_require(False, "REFERENCE_ENVIRONMENT")
    evidence_require(
        model["environment"]
        == reference_origin(context["environment"], "context").split("//")[1].split(".")[0],
        "REFERENCE_ENVIRONMENT_MISMATCH",
    )
    evidence_require(isinstance(receipts, dict), "INVALID_EVIDENCE_RECEIPTS")
    current = None
    if baseline is None:
        evidence_require(False, "COMPLETE_CURRENT_BASELINE_AND_IDENTITY")
    else:
        evidence_require(
            all(
                model[k] == baseline[k]
                for k in ("environment", "release", "schema", "paths", "types")
            ),
            "BASELINE_SCHEMA_OR_TARGET_MISMATCH",
        )
        receipt(
            "baseline",
            "PJO_MANAGE_FINANCIAL_PLAN_TYPES",
            context.get("baselineSources"),
        )
        matches = [r for r in baseline["tables"][parent_member] if r["Name"] == name]
        near = [
            r
            for r in baseline["tables"][parent_member]
            if r["Name"] != name
            and r["Name"].strip().casefold() == name.strip().casefold()
        ]
        require(not near, "AMBIGUOUS_NEAR_NAME")
        if operation == "create":
            require(
                not matches
                and not any(
                    r.get("Name", "").strip().casefold() == name.strip().casefold()
                    for r in baseline["tables"][tl_member]
                ),
                "CREATE_IDENTITY_COLLISION",
            )
        else:
            require(
                len(matches) == 1
                and matches[0].get("PlanTypeCode") == "FINANCIAL_PLAN",
                "UPDATE_IDENTITY_UNRESOLVED",
            )
            current = {**matches[0], **p}
            require(
                not current.get("EndDate")
                or (dateparse(current["EndDate"]) > dateparse(current["StartDate"])
                    if any(field in p and p[field] != matches[0].get(field, "")
                           for field in ("StartDate", "EndDate"))
                    else dateparse(current["EndDate"]) >= dateparse(current["StartDate"])),
                "DATE_ORDER",
            )
    if operation == "create":
        # This is a disclosed FSCR policy, not proof of global absence in a task-scoped export.
        if context.get("globalNamePolicy") != "server_uniqueness":
            evidence_require(False, "GLOBAL_NAME_SERVER_UNIQUENESS_POLICY")
    profiles_needed = list(t[option_member])
    if operation == "update" and baseline and "EndDate" in p:
        profiles_needed = [
            r for r in baseline["tables"][option_member] if r[link] == name
        ]
    periodic = [r for r in profiles_needed if r.get("TimePhasedCode") in {"G", "P"}]
    awards = [r for r in profiles_needed if operation == "create"
              and inherited_award_profile_scope(p, r)]
    if periodic or awards:
        sources = context.get("periodProfiles")
        if sources is None:
            evidence_require(False, "PERIOD_PROFILE_SELECTION_AND_COVERAGE")
        else:
            receipt("periodProfiles", "PJO_MANAGE_PERIOD_PROFILES", sources)
            pm = parse(sources, task="PJO_MANAGE_PERIOD_PROFILES", full=True)
            evidence_require(
                pm["environment"] == model["environment"]
                and pm["release"] == model["release"],
                "PROFILE_ENVIRONMENT_OR_RELEASE_MISMATCH",
            )
            names = (
                "PJO_PERIOD_PROFILE.csv",
                "PJO_PERIOD_PROFILE_DETAIL.csv",
                "PJO_PERIOD_PROFILE_TRANSLATION.csv",
            )
            evidence_require(set(pm["tables"]) == set(names), "PROFILE_MEMBER_CONTRACT")
            expected = (
                {
                    "Name",
                    "Description",
                    "EndDate",
                    "PreDefinedFlag",
                    "StartDate",
                    "TimePhaseCode",
                },
                {
                    "PJO_PERIOD_PROFILE.Name",
                    "FromAnchorPosition",
                    "AnchorPeriodFlag",
                    "NumOfPeriods",
                },
                {
                    "PJO_PERIOD_PROFILE.Name",
                    "Description",
                    "Language",
                    "Name",
                    "SourceLang",
                },
            )
            paths = (
                "/PeriodProfileVO/PeriodProfileVORow",
                "/PeriodProfileVO/PeriodProfileVORow/PeriodProfileDetail/PeriodProfileDetailVORow",
                "/PeriodProfileVO/PeriodProfileVORow/PeriodProfileTranslation/PeriodProfileTranslationVORow",
            )
            for member, fields, path in zip(names, expected, paths):
                evidence_require(
                    set(pm["headers"][member]) == fields
                    and pm["paths"][member] == path,
                    "PROFILE_SCHEMA_CONTRACT",
                )
                special = {
                    "StartDate": "date",
                    "EndDate": "date",
                    "FromAnchorPosition": "long",
                    "NumOfPeriods": "decimal",
                }
                evidence_require(
                    all(
                        kind == special.get(field, "string")
                        for field, kind in pm["types"][member].items()
                    ),
                    "PROFILE_NATIVE_TYPE_CONTRACT",
                )
            parents = [r["Name"] for r in pm["tables"][names[0]]]
            require(len(parents) == len(set(parents)), "DUPLICATE_PROFILE_NAME")
            for member, key in (
                (names[1], "FromAnchorPosition"),
                (names[2], "Language"),
            ):
                keys = [
                    (r["PJO_PERIOD_PROFILE.Name"], r[key]) for r in pm["tables"][member]
                ]
                require(
                    len(keys) == len(set(keys))
                    and all(k[0] in parents and k[1] for k in keys),
                    "PROFILE_DUPLICATE_OR_ORPHAN_CHILD",
                )
            profile_requests = [(option, None) for option in periodic]
            if awards:
                # Native initializer uses seeded profile 2. Seed metadata identifies
                # it as the predefined P profile; its target Name is never a constant.
                seeded = [r for r in pm["tables"][names[0]]
                          if r["PreDefinedFlag"] == "Y" and r["TimePhaseCode"] == "P"]
                evidence_require(len(seeded) == 1, "AWARD_DEFAULT_PROFILE_ZERO_OR_MANY")
                selected = seeded[0]
                require(bool(selected["Name"].strip()), "AWARD_DEFAULT_PROFILE_NAME_INVALID")
                for option in awards:
                    # A retained explicit customer selection remains forbidden,
                    # even if it happens to equal the independently resolved alias.
                    require(not any(s.get("member") == option_member
                                    and s.get("option") == option["PlannedForCode"]
                                    and s.get("field") == "Name" and s.get("value")
                                    for s in (intent or {}).get("settings", [])
                                    if isinstance(s, dict)), "AWARD_PROFILE_NOT_SELECTABLE")
                    if derived_award_aliases is None:
                        require(option.get("Name") == selected["Name"],
                                "AWARD_DEFAULT_PROFILE_ALIAS_MISMATCH")
                    profile_requests.append((option, selected))
            for option, inherited in profile_requests:
                if inherited is not None:
                    profile = inherited
                else:
                    profile = exact(
                        pm["tables"][names[0]], "Name", option.get("Name"), "periodProfile"
                    )
                require(
                    inherited is not None or profile["TimePhaseCode"] == option["TimePhasedCode"],
                    "PROFILE_CALENDAR_MISMATCH",
                )
                state = current or p
                start = dateparse(state["StartDate"])
                end = dateparse(state.get("EndDate") or state["StartDate"])
                require(
                    inherited is not None or (dateparse(profile["StartDate"]) <= start
                    and (
                        not profile["EndDate"] or dateparse(profile["EndDate"]) >= end
                    )),
                    "PROFILE_DATE_COVERAGE",
                )
                groups = [
                    r
                    for r in pm["tables"][names[1]]
                    if r["PJO_PERIOD_PROFILE.Name"] == profile["Name"]
                ]
                langs = [
                    r
                    for r in pm["tables"][names[2]]
                    if r["PJO_PERIOD_PROFILE.Name"] == profile["Name"]
                ]
                require(bool(groups) and bool(langs), "PROFILE_CHILDREN_INCOMPLETE")
                require(
                    sum(r["AnchorPeriodFlag"] == "Y" for r in groups) == 1
                    and all(r["AnchorPeriodFlag"] in {"Y", "N"} for r in groups),
                    "PROFILE_ANCHOR_INVALID",
                )
                for row in groups:
                    try:
                        from decimal import Decimal

                        position, count = int(row["FromAnchorPosition"]), Decimal(
                            row["NumOfPeriods"]
                        )
                    except (ValueError, ArithmeticError):
                        raise EvidenceError("PROFILE_GROUP_NUMBER_INVALID") from None
                    require(
                        count.is_finite()
                        and count == count.to_integral_value()
                        and (
                            count == 0 and row["AnchorPeriodFlag"] == "N"
                            if position in {-99999, 99999}
                            else count > 0
                        )
                        and (row["AnchorPeriodFlag"] == "Y") == (position == 0),
                        "PROFILE_GROUP_INVALID",
                    )
                positions = sorted(int(r["FromAnchorPosition"]) for r in groups)
                require(
                    len(positions) == len(set(positions)),
                    "PROFILE_DUPLICATE_NUMERIC_POSITION",
                )
                require(
                    profile["PreDefinedFlag"] in {"Y", "N"},
                    "PROFILE_PREDEFINED_FLAG_INVALID",
                )
                if profile["PreDefinedFlag"] != "Y":
                    require(
                        positions[0] == -99999
                        and positions[-1] == 99999
                        and len(positions) > 2
                        and positions[1:-1]
                        == list(range(positions[1], positions[-2] + 1)),
                        "PROFILE_GROUP_POSITIONS_INCOMPLETE",
                    )
                # Existing seeded profiles are not constrained to the custom create helper's group count.
                if inherited is not None and derived_award_aliases is not None:
                    derived_award_aliases.append({
                        "member": option_member, "option": option["PlannedForCode"],
                        "attribute": "Name", "value": profile["Name"],
                        "origin": "qualified_reference_default",
                        "resolver": "resolve_inherited_award_profile",
                        "matchedReference": {"Name": profile["Name"], "PreDefinedFlag": "Y", "TimePhaseCode": "P"},
                        "authority": "periodProfiles",
                        "nativeSourcesSha256": receipts["periodProfiles"]["nativeSourcesSha256"],
                        "sourceRule": "references/native-ui-create-defaults.md#inherited-award-profile-alias",
                    })
    if stop_after_identity_profiles:
        return issues, sorted(set(missing)), sorted(set(checked))
    if t[set_member]:
        items = collection(
            "sets",
            "/fscmRestApi/resources/11.13.18.05/setIdSetsLOV",
            ("SetCode", "SetName", "Description"),
        )
        for row in t[set_member]:
            exact(items, "SetCode", row["SetCode"], "set")
    changed_options = t[option_member]
    if changed_options:
        items = collection(
            "displayFactors",
            "/fscmRestApi/resources/11.13.18.05/standardLookups/PJF_DISPLAY_FACTOR/child/lookupCodes",
            ("LookupCode", "Meaning"),
        )
        for row in changed_options:
            exact(items, "LookupCode", row.get("FactorByCode"), "displayFactor")
    # Branch metadata is not a native header column and never enters the payload.
    lookup_parent = {
        **p, "projectType": model.get("projectType", "nonsponsored"),
        # Derived from the owning operation, never accepted from native columns
        # or caller-supplied source-class metadata.
        "_operation": operation,
        "_retained_native_defaults": False,
    }

    def retained_native_option(row):
        """Establish retained state from the real baseline, never caller flags."""
        if operation != "update" or not baseline:
            return False
        matches = [old for old in baseline["tables"][option_member]
                   if old[link] == row.get(link)
                   and old["PlannedForCode"] == row.get("PlannedForCode")]
        if len(matches) != 1 or not deferred_generation_default(matches[0], p, historical=True):
            return False
        return all(row.get(field, "") == matches[0].get(field, "") for field in (
            "GenSrcCode", "Name4", "GenSrcPlanVerCode", "RetOverRatesFrmSrcFlag",
            "RetainSourceSpreadFlag", "GenRetManLineFlag", "GenInclBillEventFlag",
        ))

    # Dynamic codes/meanings are checked even when a source-backed safety domain also applies.
    for row in [p] + list(changed_options):
        row_parent = {**lookup_parent, "_retained_native_defaults": retained_native_option(row)}
        for field, value in row.items():
            if not value or not lookup_type(field, p) or field == "GenSrcPlanVerCode":
                continue
            try:
                result = candidates(
                    context, field, row_parent, row if row is not p else {}
                )
            except LovError as error:
                raise EvidenceError(str(error)) from None
            if result["status"] == "not_ready":
                missing.extend(result["missingDependencies"])
                continue
            require(
                any(item["code"] == value for item in result["candidates"]),
                "LOOKUP_CODE_INELIGIBLE:" + field,
            )
            checked.append("lookup:" + result["lookupType"])
    conversions = [
        ("DefaultRateType", row["DefaultRateType"])
        for row in t["ORA_PJO_FIN_PLAN_TYPE_XCC_OPT.csv"]
    ]
    for row in changed_options:
        for role in (
            "PcCost",
            "PcRev",
            "PfcCost",
            "PfcRev",
            "RateSchCost",
            "RateSchRev",
        ):
            active = role.startswith("RateSch") or p.get("PlanInMultiCurrFlag") == "Y"
            deferred = (
                not role.startswith("RateSch")
                and row.get("Spec" + role + "AtProjLevel") == "Y"
            )
            if active and not deferred and row.get(role + "RateType"):
                conversions.append((role + "RateType", row[role + "RateType"]))
    if conversions:
        items = collection(
            "conversionTypes",
            "/fscmRestApi/resources/11.13.18.05/currencyConversionTypesLOV",
            ("ConversionTypeId", "UserConversionType", "Description"),
        )
        for key, value in conversions:
            require(value != "User", "USER_CONVERSION_EXCLUDED_AT_SETUP")
            exact(items, "ConversionTypeId", value, "conversionType")
    if t[tl_member]:
        items = collection(
            "languages",
            "/fscmRestApi/resources/11.13.18.05/languagesLOV",
            ("LanguageCode", "InstalledFlag", "ActivationStatus"),
        )
        for row in t[tl_member]:
            for field in ("Language", "SourceLang"):
                lang = exact(items, "LanguageCode", row[field], "language")
                require(
                    lang is None or lang["InstalledFlag"] in {"B", "I"},
                    "LANGUAGE_NOT_INSTALLED",
                )
    if t[cur_member]:
        items = collection(
            "currencies",
            "/fscmRestApi/resources/11.13.18.05/currenciesLOV",
            ("CurrencyCode", "Name", "EnabledFlag", "StartDateActive", "EndDateActive"),
        )
        appdate = context.get("applicationDate")
        if not appdate:
            missing.append("APPLICATION_DATE_FOR_CURRENCY_ELIGIBILITY")
        for row in t[cur_member]:
            c = exact(items, "CurrencyCode", row["TxnCurrencyCode"], "currency")
            if c:
                require(
                    not row.get("TransCurrencyName")
                    or row["TransCurrencyName"] == c["Name"],
                    "CURRENCY_CODE_NAME_CONFLICT",
                )
                require(c["EnabledFlag"] != "N", "CURRENCY_DISABLED")
                if appdate:
                    d = datetime.fromisoformat(appdate).date()
                    require(
                        (
                            not c["StartDateActive"]
                            or datetime.fromisoformat(c["StartDateActive"][:10]).date()
                            <= d
                        )
                        and (
                            not c["EndDateActive"]
                            or datetime.fromisoformat(c["EndDateActive"][:10]).date()
                            >= d
                        ),
                        "CURRENCY_NOT_EFFECTIVE",
                    )
    for row in changed_options:
        if ((operation == "create" or retained_native_option(row)) and not row.get("Name4")
                and row.get("GenSrcPlanVerCode")
                and deferred_generation_default(row, p, historical=retained_native_option(row))):
            try:
                result = candidates(context, "GenSrcPlanVerCode", {
                    **lookup_parent, "_retained_native_defaults": retained_native_option(row)
                }, row)
            except LovError as error:
                raise EvidenceError(str(error)) from None
            if result["status"] == "not_ready":
                missing.extend(result["missingDependencies"])
            else:
                require(
                    any(item["code"] == row["GenSrcPlanVerCode"]
                        for item in result["candidates"]),
                    "INVALID_GENERATION_SOURCE_VERSION",
                )
                checked.append("lookup:" + result["lookupType"])
        if row.get("Name4") and baseline:
            if operation == "create" and row["Name4"] == name:
                missing.append("TARGET_QUALIFICATION:NEW_SELF_GENERATION_SOURCE")
                continue
            source = exact(
                baseline["tables"][parent_member],
                "Name",
                row["Name4"],
                "generationSource",
            )
            source_options = [
                r
                for r in baseline["tables"][option_member]
                if r[link] == source["Name"]
            ]
            sides = MODES.get(source.get("PlanOptionCode"), ())
            require(
                bool(sides)
                and len(source_options) == len(sides)
                and {r["PlannedForCode"] for r in source_options} == set(sides),
                "GENERATION_SOURCE_OPTIONS_INCOMPLETE",
            )
            if source.get("EndDate"):
                if not context.get("applicationDate"):
                    missing.append("APPLICATION_DATE_FOR_GENERATION_AVAILABILITY")
                else:
                    appdate = datetime.fromisoformat(context["applicationDate"]).date()
                    end = dateparse(source["EndDate"])
                    require(end >= appdate, "GENERATION_SOURCE_EXPIRED")
                    if end == appdate:
                        missing.append("GENERATION_SOURCE_END_DATE_TIME_BOUNDARY")
            require(
                source.get("PlanClassCode") in {"BUDGET", "FORECAST"},
                "GENERATION_SOURCE_CLASS_INVALID",
            )
            try:
                result = candidates(context, "GenSrcPlanVerCode", lookup_parent,
                                    {**row, "generationSourceClass": source["PlanClassCode"]})
            except LovError as error:
                raise EvidenceError(str(error)) from None
            if result["status"] == "not_ready":
                missing.extend(result["missingDependencies"])
            else:
                require(any(item["code"] == row.get("GenSrcPlanVerCode")
                            for item in result["candidates"]),
                        "INVALID_GENERATION_SOURCE_VERSION")
                checked.append("lookup:" + result["lookupType"])

    return issues, sorted(set(missing)), sorted(set(checked))


def _run_check(model, operation, baseline, context, intent, *, parse, dateparse, origin,
               stop_after_identity_profiles, derived_award_aliases=None):
    try:
        return _check(model, operation, baseline, context, intent, parse=parse,
                      dateparse=dateparse, origin=origin,
                      stop_after_identity_profiles=stop_after_identity_profiles,
                      derived_award_aliases=derived_award_aliases)
    except _EvidencePending as pending:
        return [], pending.missing, pending.checked


def check(model, operation, baseline, context, intent, *, parse, dateparse, origin):
    """Complete final reference validation; no caller-selectable skipped checks."""
    return _run_check(model, operation, baseline, context, intent, parse=parse,
                      dateparse=dateparse, origin=origin,
                      stop_after_identity_profiles=False)


def check_requested_create_references(model, baseline, context, intent, *, parse,
                                      dateparse, origin):
    """Read-only identity/profile phase; never grants native/import readiness.

    The preparation owner must still run complete native and reference
    validation afterward. There is no request, capture or CLI override flag.
    """
    return _run_check(model, "create", baseline, context, intent, parse=parse,
                      dateparse=dateparse, origin=origin,
                      stop_after_identity_profiles=True)


def resolve_create_award_aliases(model, baseline, context, intent, *, parse, dateparse, origin):
    """Preparation-only derivation after qualified identity/profile checks.

    Return no derived values on missing authority. Final native/reference
    validation independently recomputes and checks the materialized alias.
    """
    derived = []
    issues, missing, checked = _run_check(
        model, "create", baseline, context, intent, parse=parse, dateparse=dateparse,
        origin=origin, stop_after_identity_profiles=True, derived_award_aliases=derived)
    return issues, missing, checked, ([] if issues or missing else derived)
