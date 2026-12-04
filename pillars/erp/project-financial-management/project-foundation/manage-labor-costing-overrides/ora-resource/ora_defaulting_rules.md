# Labor Costing Override Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| StartDateActive | Preserve a supplied date. If omitted, ask for From Date and offer today's application date; wait for the user's choice. Only after that choice use the confirmed workflow timezone or declared Core GET calendar, once per batch | Create omits start and user explicitly chooses today; blank/null remains invalid | No | resolve_override_date_context |
| OverrideMethod | Rate | Create omits business method; explicit Rate schedule remains authoritative. Resolve the default business meaning through PJF_EMP_RATE_OVERRIDE_TYPE; never default the native code | No | resolve_override_type |
| OrganizationName | On create only, the uniquely associated department for the selected person/job when organization was omitted; explicit blank means job-only create. On update, omission preserves the exact target snapshot and never redefaults from current assignment | Create job selected; resolve association before defaulting. Multiple eligible defaults require a business choice or explicit blank | No | resolve_override_organization |
| CompRuleSetName | For create only, omitted or blank means an empty native rule cell; explicit null is not a supported clear operation | Direct-rate create; supplied nonblank rule requires independent resolution | No | resolve_override_rule |
| Rate, schedule, currency and flexfield | No invented defaults. Preserve supplied codes or resolve explicit currency names through resolve_override_currency; never choose a currency default. Derive selected type and normalize requested rate under Number Contract. Importable schedule creates omit direct rate/currency. Retained UI currency is not a default: preserve requested intent and hold native_schedule_currency_unsupported rather than silently blank it | Create or change proposal | No | |
| Update values | Materialize every unchanged native cell from the independently read target row, then replace only an explicitly requested rate or bounded end date. Do not serialize omissions as blank preservation | Explicit supported update | No | resolve_override_current_state |

## From Date Resolution

Use the task-owned `scripts/resolve_from_date.py` helper during assisted preparation. Its optional context acquisition delegates a read-only GET to Core; it never builds a ZIP, writes Fusion records or submits imports.

If a create start is omitted, ask: "What From Date should I use? Would you like to use today's application date?" Return from_date_required and wait. Existing timezone/calendar context is not consent. Pass use_today=True (CLI --use-today) only for the user's explicit choice for the selected omitted starts, retaining that choice with the frozen proposal. A supplied date always wins, including when that flag is present. Batch requests accept from_date or native StartDateActive; duplicate start spellings must represent the same valid date. Blank/null start is invalid, never omission. No historical assignment dates are needed to resolve the supplied override date.

1. Allow an omitted create StartDateActive through LCO.INPUT. Normalize unambiguous customer business dates to ISO/native notation before passing them to the helper; do not guess ambiguous locale notation. Reject invalid supplied dates, blank/null and clear intent; never use person/job/organization effective dates as an override start.
2. Reuse confirmed `business_date_context_when_create_from_date_is_omitted` from the selected workflow/project first, following the expenditure-category policy. If absent, acquire current application context using `resolve_override_date_context` below. The authenticated user's configured calendar is the declared fallback policy, not an inferred customer business preference or proof of the DB transaction timezone. Retain its source and show the resolved date in the normal preview. Explicit workflow business context takes precedence and must not be overwritten by a discovered preference. Conflicting explicit workflow choices require resolution. Never use the computer timezone, another project, template timestamps, reference dates or a manual counterpart's export. Failure to acquire usable context holds only requests needing this default.
3. For a batch, call `resolve_batch_from_dates(requests, timezone_name=confirmed_zone, discover_context=True, project_id=selected_project, use_today=confirmed_today_choice)` once for the entire selection; pass `None` for an absent confirmed zone and False when no today choice was made. It acquires at most one fresh application context for confirmed omitted starts. With confirmed business context, capture one aware instant for the batch. With discovered context, use that response's aware ServerTime and configured TimeZone together. Convert the instant to the selected zone and return YYYY/MM/DD with supplied/defaulted/preserved provenance and use_today_confirmed for an applied today choice. UTC is an instant representation, not an implicit calendar. Never acquire a clock or context per row. Frozen preparation remains valid evidence after midnight; intentional re-preparation must acquire fresh context.
4. A valid supplied create date wins without timezone context. At LCO.DEFAULTS, an update records preservation intent only; after LCO.REFERENCES resolves its exact complete target, require the helper to preserve that target's start date. An explicit selector must equal the baseline date; changing start identity remains unsupported. No update is defaulted to today or enabled merely by this helper.
5. Validate a bounded end against the final resolved start, then perform independent mapping, exact-identity duplicate and operation checks. Rule-date coverage and existing-record overlap remain deferred to Fusion. Omitted/unbounded-end handling and explicit-clear holds retain their existing contracts; call `validate_interval` only with an actual bounded end or omit its end argument. A failing member does not authorize silently dropping it or submitting a partial selection.
6. Before ZIP creation and during the installed Task Hook's final-artifact validation before preview, require a populated native StartDateActive matching the frozen proposal/default evidence. Consume timezone/capture/provenance as workflow context, never native columns. Show the final date and its source in the existing Core approval workflow; no extra approval envelope is introduced. Crossing midnight after preparation does not recalculate or modify the source. Re-preparation captures a new instant and uses normal new capture/preview/approval.

For automatic context discovery, first resolve the framework version from the selected owning workflow's documented policy. Supply it as framework_version=resolved_version in the batch call above, or --framework-version in the CLI below. The task forwards this value through Core's public CLI; it does not import internal functions or hardcode a version. Missing/invalid policy stops discovery before file reads or network calls. Explicit dates, updates and an already confirmed business timezone do not invoke discovery and remain unchanged.

CLI example after the user chooses today and the workflow has confirmed the timezone:

```bash
python3 scripts/resolve_from_date.py --operation create --use-today --timezone "$business_timezone"
```

After the user chooses today, when no confirmed business timezone exists, the assisted workflow uses:

```bash
python3 scripts/resolve_from_date.py --operation create --use-today --discover-context --project-id "$project_id" --framework-version "$workflow_rest_framework_version"
```

### Application context acquisition

`resolve_override_date_context` uses the existing OAuth-backed `core.fusion-api.rest-api-client` with `core/auth/fusionEnv.properties` unchanged:

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/11.13.18.05/selfDetails \
  --query fields=TimeZone,ServerTime --query onlyData=true --query limit=2 \
  --header "REST-Framework-Version=${workflow_rest_framework_version:?resolve from owning workflow}"
```

Require exactly one complete result (`count=1`, `offset=0`, `hasMore=false`), a usable IANA TimeZone, and an offset-aware ServerTime. Retain only these fields, the selected project and configured environment origin as ordinary date provenance. The optional helper invokes this exact Core GET and validates the response; it does not implement authentication or an alternate transport. Read failures, missing/malformed values or multiple results return `default_context_unresolved`; diagnose the owning Core read instead of treating failure as absence or guessing a date. Do not persist/replay selfDetails as live context for a new preparation. Explicit override dates and updates must not trigger create-date defaulting. A separate lookup eligibility need may acquire this same context at LCO.REFERENCES without replacing the explicit/preserved override date.

[Oracle selfDetails documentation](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-selfdetails-get.html) defines TimeZone as the user's preferred timezone and ServerTime as session server time. Neither establishes DBTransaction.currentDbTime equivalence. A UI acceptance check may compare the independently prepared date with the manual saved date, but must never feed that UI/export date into this resolver. If they differ, report the scoped parity gap; do not rewrite the date to make the comparison pass. RV13 additionally verifies that supplied reference effective dates never become the override date. No Core configuration changes or reliance on blank-date FSM defaulting are introduced.

At LCO.REFERENCES the type lookup also requires the current application calendar. Reuse the selected workflow's current confirmed context, or acquire TimeZone/ServerTime through the same declared Core GET; retain the current application date separately from StartDateActive. Future override dates never determine current lookup availability. This does not default explicit dates or prove universal DB/UI rollover equivalence.

LCO.DEFAULTS is a local apply_default action: the task helper applies supplied/defaulted/preserved-value policy. Only an omitted create start lacking confirmed workflow context invokes the separately declared resolve_override_date_context fusion-rest acquisition through the existing Core GET client. The local action label does not replace or broaden that read contract; supplied starts and updates require no create-default acquisition; an independently missing current lookup calendar may require its separately declared read. Freeze the resulting provenance before source preparation and reuse it for captured-row checks.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Execution Route | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LCO.DEFAULTS | step | 2 | apply_default | local | recorded->LCO.DEPENDENCIES;unresolved->LCO.ISSUES | LCO.INPUT | stop | Preserve supplied dates; hold an omitted create start until a date or explicit today choice is supplied; resolve confirmed today through the declared calendar; preserve update start identity |


## Default and numeric source provenance



[selfDetails](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-selfdetails-get.html) exposes ServerTime and preferred TimeZone. Those are not a documented DBTransaction.currentDbTime calendar-date provider. Even matching a UI date in one sample does not establish equivalence for every session, timezone or rollover. Version 0.3.2 retains confirmed workflow business timezone precedence and adds a declared authenticated-user-calendar fallback: acquire these two fields through the existing Core GET client, bind provenance to the current project/environment, and explicitly serialize the resolved date under ora_defaulting_rules.md. Do not reuse another preparation's response as a live clock. Missing/invalid context still holds affected omissions. Business-calendar support and exact native UI default parity remain separate; do not edit Core timezone/auth settings or copy UI dates to mask a mismatch. RV10/RV13 require fresh saved-state import/export/UI evidence before their historical Blocked verdicts can change.

### Reference dates versus override dates

RV13 is a skill-only contradictory-reference-constraint test. Its exact UI comparison is Not executed because the task has no editable equivalent field, rather than because an ordinary UI lifecycle path is incomplete. A correctly rejected constraint does not establish a mapping defect or an importer failure.

`LaborCostingOverrideEO.xml`, lines 427–441, defaults the actual override StartDateActive using DBTransaction.currentDbTime. The task JSFF exposes override From/To dates, without editable person-reference dates. `setup/rates/service/src/oracle/apps/projects/foundation/setup/rates/service/LaborCostingOverrideService/applicationModule/LaborCostingOverrideServiceAMImpl.java`, line 407, notes removal of person effective-start query criteria (Bug 14020136). A contradictory supplied reference constraint is therefore a skill input-policy hold, not proven task-UI validation. It must not supply an omitted override start. Calendar-default equivalence still requires live saved-state evidence.
