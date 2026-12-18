#!/usr/bin/env python3
"""Prepare Financial Plan Types FSM bytes from qualified exports; never submit."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

from bulk_contract import blank_union_provenance
from financial_lovs import intent_choice, SelectionNotReady, LovError
from financial_references import EvidenceError, check_requested_create_references, resolve_create_award_aliases
from create_option_contract import (
    defaults, COST_TO_REVENUE_FIELDS, validate_action_scope, requested_create_option_issues,
    requested_combined_revenue_conversion_issues,
    qualified_raw_cost_total_exclusion,
)
from native_ui_defaults import (
    EXCEL_MEMBER, EXCEL_FIELDS, PROFILE_ID, EXPORT_OPTIONS_PROFILE_ID, excel_row,
    option_defaults as native_option_defaults, customer_n_scope, CUSTOMER_N_AUTHORITY,
    inherited_award_profile_scope,
)
from qualify_export_evidence import path_alias
from evidence_io import read_evidence, write_evidence
from validate_import import (
    TASK,
    MAX_BYTES,
    META,
    PARENT,
    OPTION,
    SET,
    TRANSLATION,
    LINK,
    KEYS,
    PARENT_DEFAULTS,
    PARENT_CREATE,
    OPTION_CREATE,
    DUPLICATE_OPERATION_HOLD,
    require_supported_operation,
    require_supported_option_columns,
    qualified_customer_selected_n_profile,
    CREATE_DEFAULTS,
    CURRENCY,
    OPTION_LINK,
    XCC,
    TUPLE,
    MODES,
    choice,
    ContractError,
    require,
    failure_class,
    archive_sources,
    parse_sources,
    parsed_date,
    origin,
    validate_archive,
)


def pending_selection(dependencies):
    return {"taskCode": TASK, "operation": "create", "status": "not_ready",
            "written": False, "serverValidation": "not_run",
            "validation": {"status": "not_ready", "issues": [],
                           "missingDependencies": sorted(set(dependencies))}}


def prepare_archive(template, baseline, request, *, environment, context=None):
    if isinstance(request, dict) and "requests" in request:
        return prepare_batch(template, baseline, request, environment=environment, context=context)
    require(
        isinstance(request, dict)
        and {"operation", "rows", "intent"}
        <= set(request)
        <= {"operation", "rows", "intent", "actions"},
        "REQUEST_REQUIRES_OPERATION_ROWS_INTENT",
    )
    operation, rows, intent = request["operation"], request["rows"], request["intent"]
    require_supported_operation(operation, "UNSUPPORTED_REQUEST")
    require(
        operation in ("create", "update")
        and isinstance(rows, dict)
        and set(rows) <= set(KEYS),
        "UNSUPPORTED_REQUEST",
    )
    require(isinstance(intent, dict), "REQUEST_INTENT_REQUIRED")
    require(isinstance(intent.get("actions", {}), dict), "INVALID_INTENT_ACTIONS")
    require(
        not intent.get("actions")
        or intent["actions"] == request.get("actions", {}),
        "MISPLACED_OR_CONFLICTING_INTENT_ACTIONS",
    )
    tm = parse_sources(archive_sources(template), full=True, environment=environment)
    bm = parse_sources(archive_sources(baseline), full=True, environment=environment)
    require(not any(tm["tables"].values()), "TEMPLATE_MUST_NOT_CONTAIN_SETUP_ROWS")
    require(
        all(
            tm[k] == bm[k]
            for k in ("environment", "release", "schema", "types", "paths", "headers")
        ),
        "TEMPLATE_BASELINE_CONTRACT_MISMATCH",
    )
    for member, values in rows.items():
        require(
            isinstance(values, list)
            and all(
                isinstance(row, dict)
                and set(row) <= set(tm["headers"][member])
                and all(isinstance(value, str) for value in row.values())
                for row in values
            ),
            "REQUEST_ROW_SHAPE",
        )
    require(len(rows.get(PARENT, [])) == 1, "ONE_PARENT_REQUIRED")
    parent = dict(rows[PARENT][0])
    name = parent.get("Name")
    require(isinstance(name, str) and bool(name.strip()), "INVALID_NAME")
    if operation == "create":
        require(bool(parent.get("StartDate", "").strip()), "START_DATE_REQUIRED")
    output = {m: [] for m in KEYS}
    applied, normalizations, held_defaults = [], [], []

    def normalize(row, member):
        row = dict(row)
        for k, value in row.items():
            if (
                k.endswith("Date")
                and value
                and len(value) == 10
                and value[4] == "-"
                and value[7] == "-"
            ):
                from datetime import date

                try:
                    row[k] = date.fromisoformat(value).strftime("%Y/%m/%d")
                except ValueError:
                    raise ContractError("INVALID_DATE") from None
                normalizations.append(
                    {
                        "member": member,
                        "attribute": k,
                        "conversion": "ISO to native YYYY/MM/DD; same calendar date",
                    }
                )
        return row

    def materialize(explicit, values, member):
        applied.extend(
            {"member": member, "attribute": k, "value": v,
             **({"option": values.get("PlannedForCode", ""),
                 "nativeDefaultProfile": PROFILE_ID,
                 "authority": "references/native-ui-create-defaults.md"}
                if member == OPTION and k in native_option_defaults(
                    parent, values.get("PlannedForCode"), values.get("TimePhasedCode")) else {})}
            for k, v in values.items()
            if k not in explicit
        )
        return {**values, **explicit}

    def child(row, member):
        require(LINK not in row or row[LINK] == name, "CHILD_PARENT_MISMATCH")
        return normalize({**row, LINK: name}, member)

    parent = normalize(parent, PARENT)
    if operation == "create":
        require(set(parent) <= PARENT_CREATE, "HELD_HEADER_FIELD")
        project_type = choice("projectType", intent.get("projectType", "nonsponsored"))
        require(project_type, "INVALID_PROJECT_TYPE")
        selection_parent = {"projectType": project_type}
        try:
            cls = intent_choice(context, "planClass", intent.get("planClass"), selection_parent)
            selection_parent["PlanClassCode"] = cls
            mode = intent_choice(context, "planningAmounts", intent.get("planningAmounts"), selection_parent)
        except SelectionNotReady as error:
            return b"", pending_selection(error.dependencies)
        except LovError as error:
            raise ContractError(str(error)) from None
        require(cls and mode, "PLAN_CLASS_AND_AMOUNT_SELECTION_REQUIRED")
        require(
            parent.get("PlanClassCode", cls) == cls
            and parent.get("PlanOptionCode", mode) == mode,
            "REQUEST_CLASS_OR_MODE_CONFLICT",
        )
        require(
            project_type != "sponsored" or cls == "BUDGET", "SPONSORED_REQUIRES_BUDGET"
        )
        header_defaults = {
            **PARENT_DEFAULTS,
            "PlanClassCode": cls,
            "PlanOptionCode": mode,
            "ReportQuantityFromCode": "REVENUE" if mode == "REVENUE_ONLY" else "COST",
        }
        parent = materialize(parent, header_defaults, PARENT)
        output[PARENT] = [parent]
        options = rows.get(OPTION, [{}] if len(MODES[mode]) == 1 else [])
        expected_sides = MODES[mode]
        selected_sides = [
            row.get(
                "PlannedForCode",
                expected_sides[0] if len(expected_sides) == 1 else None,
            )
            for row in options
        ]
        require(
            len(selected_sides) == len(expected_sides)
            and set(selected_sides) == set(expected_sides),
            "OPTION_SHAPE_MISMATCH",
        )
        calendars = intent.get(
            "calendars",
            {side: "A" for side in MODES[mode]} if project_type == "sponsored" else {},
        )
        require(
            isinstance(calendars, dict) and set(calendars) == set(MODES[mode]),
            "REQUEST_CALENDARS_REQUIRED",
        )
        for explicit in options:
            side = explicit.get(
                "PlannedForCode", MODES[mode][0] if len(MODES[mode]) == 1 else None
            )
            require(side in MODES[mode], "OPTION_SIDE_REQUIRED")
            try:
                calendar = intent_choice(context, "calendar", calendars[side],
                                         {**parent, "projectType": project_type},
                                         {"PlannedForCode": side})
            except SelectionNotReady as error:
                return b"", pending_selection(error.dependencies)
            except LovError as error:
                raise ContractError(str(error)) from None
            require(calendar, "UNSUPPORTED_CALENDAR_CHOICE")
            require(
                (
                    calendar == "A"
                    if project_type == "sponsored"
                    else calendar in {"G", "P", "N"}
                ),
                "PROJECT_TYPE_CALENDAR_CONFLICT",
            )
            require(
                explicit.get("TimePhasedCode", calendar) == calendar,
                "REQUEST_CALENDAR_CHOICE_MISMATCH",
            )
            require_supported_option_columns(explicit)
            if "AsgnResInSingleCurrFlag" not in explicit:
                # Reject these independently provable customer choices before
                # materializing this option's unqualified assignment default.
                # Explicit assignment requests retain full native validation;
                # no issue is removed from a generated/captured native row.
                requested_option_issues = requested_create_option_issues(
                    explicit, parent, side, calendar,
                )
                require(
                    not requested_option_issues,
                    "PREPARATION_INPUT_VALIDATION_BLOCKED:"
                    + ",".join(issue["code"] for issue in requested_option_issues),
                )
            output[OPTION].append(
                materialize(
                    child(explicit, OPTION),
                    defaults(parent, side, calendar),
                    OPTION
                )
            )
        held_defaults = [
            {"parentName": name, "option": side,
             "field": "AsgnResInSingleCurrFlag",
             "code": "SINGLE_CURRENCY_ASSIGNMENT_DEFAULT_MAPPING_UNQUALIFIED",
             "nativeGuard": "PJO-2205503",
             "reason": "No qualified native create mapping reproduces the requested single-currency UI default; do not substitute N, null or omission."}
            for explicit, side in zip(options, selected_sides)
            if parent.get("PlanInMultiCurrFlag") != "Y"
            and "AsgnResInSingleCurrFlag" not in explicit
        ]
    else:
        require(
            set(parent) <= {"Name", "Description", "EndDate"}, "HEADER_TRANSITION_HELD"
        )
        output[PARENT] = [parent]
        for explicit in rows.get(OPTION, []):
            hits = [
                r
                for r in bm["tables"][OPTION]
                if r[LINK] == name
                and r["PlannedForCode"] == explicit.get("PlannedForCode")
            ]
            require(len(hits) == 1, "OPTION_REKEY_OR_ADDITION_HELD")
            retained = {
                k: hits[0][k]
                for k in {LINK, "PlannedForCode", "Name", "Name1", "Name4"} | TUPLE
            }
            output[OPTION].append({**retained, **child(explicit, OPTION)})
    for member in (SET, TRANSLATION, CURRENCY):
        output[member] = [child(row, member) for row in rows.get(member, [])]
    if operation == "create":
        for row in output[TRANSLATION]:
            if row.get("Language") == row.get("SourceLang"):
                row.setdefault("Name", parent["Name"])
                row.setdefault("Description", parent.get("Description", ""))
    if operation == "update":
        output[XCC] = [child(row, XCC) for row in rows.get(XCC, [])]
        for dependent in output[CURRENCY] + output[XCC]:
            side = dependent[OPTION_LINK]
            if any(r["PlannedForCode"] == side for r in output[OPTION]):
                continue
            hits = [
                r
                for r in bm["tables"][OPTION]
                if r[LINK] == name and r["PlannedForCode"] == side
            ]
            require(len(hits) == 1, "OPTION_REKEY_OR_ADDITION_HELD")
            output[OPTION].append(
                {
                    k: hits[0][k]
                    for k in {LINK, "PlannedForCode", "Name", "Name1", "Name4"} | TUPLE
                }
            )
    require(
        not any(
            rows.get(m)
            for m in KEYS
            if m not in (PARENT, OPTION, SET, TRANSLATION, CURRENCY)
            and not (operation == "update" and m == XCC)
        ),
        "HELD_OPTIONAL_CHILD",
    )
    actions = request.get("actions", {})
    action_issues = validate_action_scope(actions, output[OPTION], operation=operation)
    require(not action_issues, action_issues[0]["code"] if action_issues else "INVALID_ACTION")
    initialized_exports = actions.get("initializeStandardExportOptions", [])
    excluded_raw_cost_total = qualified_raw_cost_total_exclusion(
        parent, output[OPTION], actions, operation=operation)
    if operation == "create":
        require(
            set(tm["schema"][EXCEL_MEMBER]) == EXCEL_FIELDS | {
                "CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate",
                "LastUpdateLogin",
            },
            "STANDARD_EXCEL_NATIVE_SCHEMA_QUALIFICATION_REQUIRED",
        )
        output[EXCEL_MEMBER] = [
            excel_row(parent, row["PlannedForCode"], calendar=row.get("TimePhasedCode"), initialize_standard_export_options=(
                row["PlannedForCode"] in initialized_exports)) for row in output[OPTION]
        ]
        if excluded_raw_cost_total:
            output[EXCEL_MEMBER][0]["RcTotal"] = "N"

    def assign(row, fields):
        explicit = next(
            r
            for r in rows[OPTION]
            if r.get("PlannedForCode", row["PlannedForCode"]) == row["PlannedForCode"]
        )
        require(
            all(
                k not in explicit
                or explicit[k] == v
                or k.endswith("Date")
                and explicit[k].replace("-", "/") == v
                for k, v in fields.items()
            ),
            "EXPLICIT_COPY_DESTINATION_CONFLICT",
        )
        row.update(fields)

    if (operation == "create" and parent.get("PlanClassCode") == "BUDGET"
            and "applyCustomerSelectedNValues" in actions):
        # Evaluate the existing exact profile against prospective action values,
        # never infer a customer decision from calendar/currency/mode alone.
        selected_options = [dict(row, RetOverRatesFrmSrcFlag="N")
                            for row in output[OPTION]]
        if qualified_customer_selected_n_profile(
                parent, selected_options, actions, {**intent, "actions": actions},
                operation=operation):
            applied[:] = [item for item in applied
                          if not (item["member"] == OPTION
                                  and item["attribute"] == "RetOverRatesFrmSrcFlag")]
            for row in output[OPTION]:
                assign(row, {"RetOverRatesFrmSrcFlag": "N"})
                applied.append({
                    "member": OPTION, "attribute": "RetOverRatesFrmSrcFlag",
                    "option": row["PlannedForCode"], "value": "N",
                    "provenance": "explicit_customer_choice",
                    "businessChoiceAction": "applyCustomerSelectedNValues",
                    "nativeDefaultProfile": PROFILE_ID,
                    "authority": CUSTOMER_N_AUTHORITY,
                })

    if actions.get("copyCostToRevenue"):
        require(
            actions["copyCostToRevenue"] is True
            and parent["PlanOptionCode"] == "COST_AND_REV_SEP",
            "COPY_COST_REQUIRES_SEPARATE_MODE",
        )
        source = next(r for r in output[OPTION] if r["PlannedForCode"] == "COST")
        target = next(r for r in output[OPTION] if r["PlannedForCode"] == "REVENUE")
        assign(
            target,
            {k: v for k, v in source.items() if k in COST_TO_REVENUE_FIELDS},
        )
    copies = actions.get("copyConversion", [])
    require(
        isinstance(copies, list)
        and len(copies) == len(set(copies))
        and set(copies) <= {r["PlannedForCode"] for r in output[OPTION]},
        "INVALID_CONVERSION_COPY_SCOPE",
    )
    for row in output[OPTION]:
        if row["PlannedForCode"] not in copies:
            continue
        for kind in ("Cost", "Rev"):
            if (
                kind == "Rev"
                and row["PlannedForCode"] == "COST"
                or kind == "Cost"
                and row["PlannedForCode"] == "REVENUE"
            ):
                continue
            source = (
                "Pc" if parent["PlanInMultiCurrFlag"] == "Y" else "RateSch"
            ) + kind
            require(
                row.get(source + "RateType") and row.get(source + "RateDateType"),
                "CONVERSION_COPY_SOURCE_REQUIRED",
            )
            values = {
                dest + kind + suffix: row.get(source + suffix, "")
                for dest in ("Pc", "Pfc", "RateSch")
                for suffix in ("RateType", "RateDateType", "RateDate")
                if row.get(source + suffix)
            }
            if parent["PlanInMultiCurrFlag"] == "Y":
                values["SpecPfc" + kind + "AtProjLevel"] = row[
                    "SpecPc" + kind + "AtProjLevel"
                ]
            assign(row, values)
    if operation == "create" and parent["PlanClassCode"] == "FORECAST":
        for row in output[OPTION]:
            # Apply after one-time level copies as well as direct level choices.
            # This is the native non-A setter value, not a neighboring record's default.
            if row.get("PlanLevelCode") in {"P", "T"} and "MapActSummaryFlag" not in row:
                row["MapActSummaryFlag"] = "N"
                applied.append({"member": OPTION, "attribute": "MapActSummaryFlag", "value": "N"})
    if operation == "create":
        for explicit, final in zip(rows.get(OPTION, []), output[OPTION]):
            choice_issues = requested_combined_revenue_conversion_issues(
                explicit, parent, final['PlannedForCode'], final['TimePhasedCode'],
                copy_conversion=final['PlannedForCode'] in copies)
            require(not choice_issues, choice_issues[0]['code'] if choice_issues else '')
            for role in ("PcCost", "PcRev", "PfcCost", "PfcRev", "RateSchCost", "RateSchRev"):
                if explicit.get(role + "RateDateType") or explicit.get(role + "RateDate"):
                    require(bool(final.get(role + "RateType")),
                            "EXPLICIT_CONVERSION_RATE_TYPE_REQUIRED:" + role)
    if operation == "create" and any(inherited_award_profile_scope(parent, row) for row in output[OPTION]):
        require(not any(explicit.get("Name") for explicit in rows.get(OPTION, [])),
                "AWARD_PROFILE_NOT_SELECTABLE")
        try:
            reference_issues, reference_missing, references_checked, derived = resolve_create_award_aliases(
                {**tm, "tables": output}, bm,
                {**(context or {}), "baselineSources": archive_sources(baseline)}, intent,
                parse=parse_sources, dateparse=parsed_date, origin=origin)
        except EvidenceError as error:
            raise ContractError("PREPARATION_REFERENCE_VALIDATION_BLOCKED:" + str(error)) from None
        if reference_missing:
            return b"", {**pending_selection(reference_missing), "name": name,
                         "requestedReferenceValidation": {"stage": "qualified_award_default_profile", "status": "not_ready",
                             "issues": reference_issues, "missingDependencies": reference_missing,
                             "referencesChecked": references_checked, "nativeValidation": "not_run"}}
        require(not reference_issues, "PREPARATION_REFERENCE_VALIDATION_BLOCKED")
        for value in derived:
            row = next(row for row in output[OPTION] if row["PlannedForCode"] == value["option"])
            row["Name"] = value["value"]
            applied[:] = [x for x in applied if not (x.get("member") == OPTION and x.get("attribute") == "Name")]
            applied.append(value)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for member, export_header in tm["headers"].items():
            selected = (
                set().union(*(row.keys() for row in output[member]))
                if output[member]
                else set(export_header)
            )
            header = [field for field in export_header if field in selected]
            # Every populated row has the same intentional mask; blank-by-union is an assignment.
            if operation == "create":
                for row in output[member]:
                    for field in selected - set(row):
                        row[field] = ""
            elif output[member]:
                # Retain a baseline value for every union column; never introduce blank-by-union.
                for row in output[member]:
                    before = [
                        r
                        for r in bm["tables"][member]
                        if all(r[k] == row[k] for k in KEYS[member])
                    ]
                    for field in selected - set(row):
                        require(
                            len(before) == 1,
                            "MIXED_NEW_ROW_MASKS_REQUIRE_SEPARATE_PACKAGE",
                        )
                        row[field] = before[0][field]
            text = io.StringIO(newline="")
            writer = csv.DictWriter(
                text, fieldnames=header, lineterminator="\r\n", quoting=csv.QUOTE_ALL
            )
            writer.writeheader()
            writer.writerows(output[member])
            archive.writestr(zipfile.ZipInfo(member), text.getvalue().encode())
        with zipfile.ZipFile(io.BytesIO(template)) as original:
            archive.writestr(zipfile.ZipInfo(META), original.read(META))
    content = stream.getvalue()
    retained_intent = {**intent, "actions": actions}
    if operation == "create":
        retained_intent.update(projectType=project_type, calendars=calendars)
    if operation == "create" and all(
        "AsgnResInSingleCurrFlag" not in row for row in options
    ):
        # Resolve the requested identity and profile against qualified authority
        # before evaluating generated native defaults. This unchanged candidate
        # remains in memory only; the final native/full reference gate is still
        # mandatory. Explicit assignment requests keep their full native path.
        prepared_model = {
            **parse_sources(archive_sources(content), environment=environment),
            "projectType": project_type,
        }
        try:
            reference_issues, reference_missing, references_checked = (
                check_requested_create_references(
                    prepared_model, bm,
                    {**(context or {}), "baselineSources": archive_sources(baseline)},
                    retained_intent, parse=parse_sources, dateparse=parsed_date,
                    origin=origin,
                )
            )
        except EvidenceError as error:
            raise ContractError("PREPARATION_REFERENCE_VALIDATION_BLOCKED:" + str(error)) from None
        if reference_missing:
            return b"", {
                **pending_selection(reference_missing), "name": name,
                "intent": retained_intent, "heldDefaults": held_defaults,
                "requestedReferenceValidation": {
                    "stage": "qualified_identity_and_profile",
                    "status": "not_ready", "issues": reference_issues,
                    "missingDependencies": reference_missing,
                    "referencesChecked": references_checked,
                    "nativeValidation": "not_run",
                },
            }
        require(
            not reference_issues,
            "PREPARATION_REFERENCE_VALIDATION_BLOCKED:"
            + ",".join(issue["code"] for issue in reference_issues),
        )
    validation = validate_archive(
        content,
        operation=operation,
        environment=environment,
        baseline=baseline,
        context=context,
        intent=retained_intent,
    )
    if held_defaults and all(
        issue["code"] == "ASGN_SINGLE_CURRENCY_REQUIRES_MULTICURRENCY"
        for issue in validation["issues"]
    ):
        # Validate the complete request first: the mapping hold must not mask
        # unrelated invalid business inputs or reference/contract failures.
        return b"", {
            **pending_selection([
                *validation["missingDependencies"],
                "qualified_single_currency_assignment_default_mapping",
            ]),
            "name": name, "heldDefaults": held_defaults,
            "intent": retained_intent, "blockedCreateValidation": validation,
        }
    require(
        validation["status"] != "blocked",
        "PREPARATION_VALIDATION_BLOCKED:"
        + ",".join(i["code"] for i in validation["issues"]),
    )
    if any(value.startswith(("TARGET_QUALIFICATION:STANDARD_EXPORT_OPTIONS_",
                             "TARGET_QUALIFICATION:CUSTOMER_SELECTED_N_PROFILE",
                             "TARGET_QUALIFICATION:RAW_COST_TOTAL_EXCLUSION_PROFILE"))
           for value in validation["missingDependencies"]):
        return b"", {**pending_selection(validation["missingDependencies"]),
                     "operation": operation, "intent": retained_intent,
                     "validation": validation}
    return content, {
        "taskCode": TASK,
        "operation": operation,
        "status": validation["status"],
        "archiveSha256": hashlib.sha256(content).hexdigest(),
        "templateSha256": hashlib.sha256(template).hexdigest(),
        "baselineSha256": hashlib.sha256(baseline).hexdigest(),
        "defaultsApplied": applied,
        "nativeDefaultProfile": PROFILE_ID if operation == "create" else None,
        "standardChildDefaults": [
            {"member": EXCEL_MEMBER, "option": row["PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"],
             "nativeDefaultProfile": (EXPORT_OPTIONS_PROFILE_ID
                 if row["PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"] in initialized_exports else PROFILE_ID),
             "lifecycleAction": ("initializeStandardExportOptions"
                 if row["PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"] in initialized_exports else None),
             "businessChoiceAction": ("excludeRawCostTotal" if excluded_raw_cost_total else
                 "applyCustomerSelectedNValues"
                 if row["PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"]
                    in actions.get("applyCustomerSelectedNValues", []) else None),
             "provenance": ("explicit_customer_choice"
                 if excluded_raw_cost_total or row["PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"]
                    in actions.get("applyCustomerSelectedNValues", []) else "documented_recipe"),
             "authority": ("references/native-capability-contracts.md#raw-cost-total-exclusion"
                 if excluded_raw_cost_total else CUSTOMER_N_AUTHORITY
                 if row["PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"]
                    in actions.get("applyCustomerSelectedNValues", [])
                 else "references/native-ui-create-defaults.md"),
             "values": row}
            for row in output[EXCEL_MEMBER]
        ] if operation == "create" else [],
        "inputOrigins": validation.get("inputOrigins", []),
        "normalizations": normalizations,
        "copyActions": actions,
        "intent": retained_intent,
        "metadataBytesPreserved": True,
        "validation": validation,
        "serverValidation": "not_run",
    }


def prepare_batch(template, baseline, request, *, environment, context=None):
    """Build one native package only after every create request passes its own rules."""

    require(
        set(request) == {"requests"}
        and isinstance(request["requests"], list) and bool(request["requests"]),
        "BATCH_REQUESTS_REQUIRED",
    )
    selected, records, all_rows = {}, [], {member: [] for member in KEYS}
    value_bytes = 0
    # Input identity is knowable even when an independent mapping prerequisite
    # holds a record. Do not let that hold mask duplicate requested creates.
    requested_names = set()
    for item in request["requests"]:
        require(not isinstance(item, dict) or item.get("operation") != "duplicate",
                DUPLICATE_OPERATION_HOLD)
        require(isinstance(item, dict) and item.get("operation") == "create", "BULK_CREATE_ONLY")
        require("requests" not in item, "NESTED_BATCH_HELD")
        parents = item.get("rows", {}).get(PARENT, []) if isinstance(item.get("rows"), dict) else []
        if isinstance(parents, list) and len(parents) == 1 and isinstance(parents[0], dict):
            name = parents[0].get("Name")
            if isinstance(name, str) and name.strip():
                identity = name.strip().casefold()
                require(identity not in requested_names, "BATCH_NAME_COLLISION")
                requested_names.add(identity)
    for index, item in enumerate(request["requests"], 1):
        require(isinstance(item, dict) and item.get("operation") == "create", "BULK_CREATE_ONLY")
        require("requests" not in item, "NESTED_BATCH_HELD")
        try:
            content, report = prepare_archive(
                template, baseline, item, environment=environment, context=context,
            )
        except ContractError as error:
            raise ContractError("BATCH_RECORD_" + str(index) + ":" + str(error)) from None
        records.append({"recordIndex": index, **report})
        if report["status"] != "ready_for_preview":
            continue
        model = parse_sources(archive_sources(content), environment=environment)
        name = model["tables"][PARENT][0]["Name"]
        require(
            name.strip().casefold() not in {n.strip().casefold() for n in selected},
            "BATCH_NAME_COLLISION",
        )
        selected[name] = report["intent"]
        records[-1]["name"] = name
        for member in KEYS:
            values = model["tables"][member]
            value_bytes += sum(len(value.encode("utf-8")) for row in values for value in row.values())
            require(value_bytes <= MAX_BYTES, "BATCH_PACKAGE_LIMIT")
            all_rows[member].extend(dict(row) for row in values)
    if any(record["status"] != "ready_for_preview" for record in records):
        return b"", {
            "taskCode": TASK, "operation": "create", "status": "not_ready",
            "records": records, "serverValidation": "not_run", "intent": {"records": selected},
            "written": False,
        }
    tm = parse_sources(archive_sources(template), full=True, environment=environment)
    blank_cells = []
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for member, export_header in tm["headers"].items():
            rows = all_rows[member]
            fields = set().union(*(row.keys() for row in rows)) if rows else set(export_header)
            header = [field for field in export_header if field in fields]
            for row in rows:
                for field in fields - set(row):
                    provenance = blank_union_provenance(member, field, row)
                    require(provenance is not None, "BATCH_MIXED_MASK_HELD:" + member + ":" + field)
                    row[field] = ""
                    blank_cells.append({"name": row["Name" if member == PARENT else LINK],
                                        "member": member, "field": field, "value": "",
                                        "provenance": provenance})
            text = io.StringIO(newline="")
            writer = csv.DictWriter(text, fieldnames=header, lineterminator="\r\n", quoting=csv.QUOTE_ALL)
            writer.writeheader()
            writer.writerows(rows)
            archive.writestr(zipfile.ZipInfo(member), text.getvalue().encode())
        with zipfile.ZipFile(io.BytesIO(template)) as original:
            archive.writestr(zipfile.ZipInfo(META), original.read(META))
    content = stream.getvalue()
    retained_intent = {"records": selected}
    validation = validate_archive(content, operation="create", environment=environment,
                                  baseline=baseline, context=context, intent=retained_intent)
    require(validation["status"] != "blocked", "BATCH_VALIDATION_BLOCKED:" + ",".join(i["code"] for i in validation["issues"]))
    return content, {
        "taskCode": TASK, "operation": "create", "status": validation["status"],
        "archiveSha256": hashlib.sha256(content).hexdigest(),
        "templateSha256": hashlib.sha256(template).hexdigest(),
        "baselineSha256": hashlib.sha256(baseline).hexdigest(),
        "records": records, "recordCount": len(records),
        "rowCounts": validation["rowCounts"], "inputOrigins": validation["inputOrigins"],
        "blankUnionCells": blank_cells, "intent": retained_intent,
        "metadataBytesPreserved": True, "validation": validation, "serverValidation": "not_run",
    }


def output_path(output, project_root):
    """Validate the selected workspace and a new artifact before reading setup inputs."""
    project = Path(project_root).absolute()
    output = Path(output).absolute()
    require(
        ".." not in project.parts and ".." not in output.parts, "OUTPUT_PATH_TRAVERSAL"
    )
    require(
        project.parent.name == "project" and project.name != "_template",
        "OUTPUT_PROJECT_REQUIRED",
    )
    require(project.is_dir(), "OUTPUT_PROJECT_REQUIRED")
    require(
        not path_alias(project) and not path_alias(project.parent),
        "OUTPUT_SYMLINK_PATH",
    )
    state = project / "state/project-state.json"
    require(
        not path_alias(state) and not path_alias(state.parent), "OUTPUT_SYMLINK_PATH"
    )
    require(
        json.loads(read_evidence(state)).get("project_id") == project.name,
        "OUTPUT_PROJECT_IDENTITY_MISMATCH",
    )
    canonical_project = project.resolve()
    artifacts = canonical_project / "artifacts"
    require(
        artifacts.is_dir() and not path_alias(artifacts),
        "OUTPUT_ARTIFACT_DIRECTORY_REQUIRED",
    )
    try:
        relative = output.resolve().relative_to(artifacts)
    except ValueError:
        raise ContractError("OUTPUT_OUTSIDE_PROJECT_ARTIFACTS") from None
    require(
        bool(relative.parts) and output.suffix.lower() == ".zip", "OUTPUT_ZIP_REQUIRED"
    )
    for part in (output, *output.parents):
        require(not path_alias(part), "OUTPUT_SYMLINK_PATH")
        if part.resolve() == canonical_project:
            break
    require(not output.exists(), "OUTPUT_ALREADY_EXISTS")
    require(output.parent.is_dir(), "OUTPUT_ARTIFACT_DIRECTORY_REQUIRED")
    return output.resolve()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("template", "baseline", "request", "output"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument(
        "--project-root",
        type=Path,
        required=True,
        help="Selected existing project workspace; output must be a new ZIP under its artifacts directory.",
    )
    parser.add_argument("--environment", required=True)
    parser.add_argument("--context", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        output = output_path(args.output, args.project_root)
        content, result = prepare_archive(
            args.template.read_bytes(),
            args.baseline.read_bytes(),
            json.loads(args.request.read_text()),
            environment=args.environment,
            context=json.loads(args.context.read_text()) if args.context else None,
        )
        if result["status"] != "ready_for_preview":
            print(json.dumps({**result, "written": False}, indent=2))
            return 1
        if not args.dry_run:
            write_evidence(output, content)
        print(json.dumps({**result, "written": not args.dry_run}, indent=2))
        return 0 if result["status"] == "ready_for_preview" else 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        code = str(error) if isinstance(error, ContractError) else "INVALID_LOCAL_INPUT"
        print(
            json.dumps(
                {
                    "status": "blocked",
                    "scope": "local_preparation",
                    "failure_class": (
                        "artifact_persistence"
                        if isinstance(error, OSError) or code == "OUTPUT_ALREADY_EXISTS"
                        else failure_class(code)
                    ),
                    "issues": [{"code": code}],
                    **({"missingBusinessInputs": [{
                        "field": "StartDate",
                        "question": "What start date should this financial plan type use?",
                    }], "nextAction": "Ask for the start date; do not infer a date or prepare a ZIP."}
                       if code == "START_DATE_REQUIRED" else {}),
                    "serverValidation": "not_run",
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
