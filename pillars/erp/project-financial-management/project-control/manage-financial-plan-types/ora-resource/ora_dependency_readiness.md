# Financial plan type dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 10 | Project/task/target | Parent implementation workflow selects context, exact task and privileges |
| 20 | Current native exports | Acquire header-only template, complete populated task baseline and applicable Period Profiles export through the declared exporter and its approvals |
| 30 | Selections and evidence | Resolve business choices, applicable GET collections and original intent; bind qualified evidence to target, time and content |
| 40 | Local preparation | Apply create defaults or sparse update merge, validate and close readiness; no preexisting Data Loader session required |
| 50 | Owning session | Use the installed core.data-loader workflow to load independent evidence before the owning source validation; evaluate the final immutable native archive through the owning workflow and return ordered findings before core preview |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| FPT_BASELINE | Existing state | Yes | All operations | Lookup | Complete fresh exact-task populated export | find_financial_plan_type | Collision, sparse merge and preservation | Acquire through shared export; template/failed read is not absence | All eight tables and qualified receipt from the task-local export-evidence adapter |
| FPT_PROFILE | Compatible grouping | Conditional | G/P option included or existing periodic type EndDate changes | Lookup | Complete Period Profiles export | find_period_profile | Calendar, selected children and disclosed date policy | Select compatible profile; None and Award have no profile-selection dependency | Name, dates, complete groups and translations |
| FPT_AWARD_ALIAS | Inherited Award profile alias | Conditional | Sponsored multicurrency Budget Cost-only or combined create | Lookup | Qualified Period Profiles authority | resolve_inherited_award_profile | Native retained identity is distinct from a customer profile selection | Acquire authority through the ordinary task export workflow; do not ask the customer to select an Award profile or supply the observed alias | Derived Name and source/reference provenance |
| FPT_SET | Accessible sets | Conditional | Assignment supplied | Lookup | setIdSetsLOV | find_reference_data_set | Exact assignment identity | No default COMMON or project-unit applicability claim | SetCode |
| FPT_SCALE | Reporting scale | Conditional | Option submitted | Lookup | PJF_DISPLAY_FACTOR standard lookup | resolve_reporting_scale | Valid canonical scale | Failed read does not prove invalidity | FactorByCode |
| FPT_CHOICES | Task choice codes and meanings | Conditional | Any mapped choice supplied or requested candidate list | Lookup | Mapped target standard lookup collections | resolve_task_choice | Correct localized choices and sponsorship/class/side eligibility | No Chrome/test-list fallback; unavailable type is unresolved | Canonical codes and meanings |
| FPT_CONVERSION | Conversion types | Conditional | Conversion type supplied in an effective option | Lookup | currencyConversionTypesLOV | resolve_conversion_type | Canonical code and PLAN_TYPE User exclusion | Select one configured type; fixed dates are user dates | RateType fields |
| FPT_CURRENCY | Transaction currency | Conditional | Currency child supplied | Lookup | currenciesLOV and qualified application date | resolve_currency | Currency identity and effective status | No guessed ISO/name mapping | TxnCurrencyCode and optional display name |
| FPT_LANGUAGE | Installed/source language | Conditional | Translation supplied | Lookup | languagesLOV plus self-source relationship | resolve_languages | Installed codes and source text | Do not infer installed languages from historical rows | Language, SourceLang |
| FPT_GENERATION | Financial source | Conditional | Nonempty Name4 | Lookup | Current task baseline | resolve_generation_source | Source class, version code and availability | Other source kinds remain held | Name4, GenSrcCode, GenSrcPlanVerCode |

Missing GET receipts select capture_lookup_evidence.py at the declared core-client lookup step, with actual timestamps and complete pages. Do not ask for another business input or approval merely to populate this evidence, infer freshness from file dates or replace the reader.

After a successful existing download, missing receipt structure selects qualify_export_evidence.py, not another export request. The helper requires the genuine matching exporter log and native metadata; absent/stale evidence remains blocked with the declared existing-job recovery next action. See references/export-evidence.md.

No missing export/session is reported as an unavailable adapter before the acquisition/startup phase is attempted. Missing business choices ask for clarification or declared candidates; missing evidence returns not_ready. Invalid/expired/wrong-target/incomplete evidence blocks. Only ready_for_preview may produce a loadable local package or passing runtime gate. Core still owns privilege, active context, immutable preview and approval.

Configured-field diagnosis may separately consume inspect_planning_options_dff_metadata.
Acquired metadata and a unique segment match are diagnostic facts, not the missing
native value-execution contract. They cannot satisfy or override the configured
value-loading gate owned by ora_design_enforcement.md. No caller completeness,
deployment or pass flag changes that gate. Duplicate likewise does not become a
supported create/update merely because source configuration can be read.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FPT_DEPENDENCY | step | 30 | resolve_dependency | satisfied->FPT_DEFAULT;missing->FPT_ERROR | FPT_LOOKUP | stop | Task Hook runtime at awaiting_task_rules: verify applicable evidence obtained through the preparation/acquisition phases |

For the installed technical handoff, use references/maintenance-handoff.md in
this task. Source-branch session terminology does not select another provider.
