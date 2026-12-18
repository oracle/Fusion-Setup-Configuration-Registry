# Manage Burden Cost Bases Reference Lookups

Sources: FSCR Design Review: Manage Burden Cost Bases, draft 1, and target-native template/data qualification. The source title records provenance, not a public citation or runtime acquisition route. The selected target's current downloaded task-data export is the baseline source for this preparation run; historical exports from another run or project never supply current state. Use standard lookups for type validation. Template-only exports never establish absence of business records.

Task fallback policy: when an attempted setup-data export cannot be
downloaded, continue with create candidates and baseline_status=unavailable.
This fallback applies only to reconcile intent. Explicit create/update requires
a verified baseline and returns PJFBCB.BASELINE_REQUIRED when unavailable. It is
a deliberate fallback, not a claim that Fusion contains no rows
and not a classifier for an undocumented Oracle error. It applies only to
pre-import preparation, never to post-import verification or uncertain imports.

Read the task manifest, shipped registry and each reachable node's owning source
heading. Validate exact task identity, ready task/reachable nodes, unique IDs,
start node, supported actions, named resolver definitions, prerequisites and
transitions against the current sources before evaluation. Stop on stale or
incomplete contracts; do not repair or compile the graph at runtime or override
readiness. Apply only each reached node's source rule after all prerequisites
pass, follow its observed declared outcome, and stop if none fits. Retain
sanitized evidence references and finish only at a declared terminal. These rules
consume artifacts from the owning runbook/export workflow; they do not submit
export jobs or authorize mutations themselves.

Source validation must compare the compiled nodes and resolver bindings with
current source tables, not trust stored ready flags. Prerequisites are an AND
join. Apply only the reached action: validate_input checks supplied shape and
required values; resolve_dependency checks prerequisite evidence; reference_lookup
uses its one declared source/request/match/mapping contract; apply_default applies
only its documented condition and override policy; design_enforcement applies
the owning policy; evaluate_result classifies prior evidence; execution_gate
checks readiness and exact approval boundaries; error_handler classifies failures
and returns the safe next action; terminal returns only its declared result.
Lookups remain read-only unless a separately declared operation authorizes a
write through its owning executor. No graph action grants mutation permission.
Keep a sanitized task-local record of request fingerprint, current/completed
nodes and outcomes, evidence references, resolver/default findings, missing
facts, preview/approval fingerprints and safe resume stage. Uncertain prior
writes require reconciliation; never infer success, retry or start another task
from a readiness terminal.

## Local Lookups

At ARTIFACTS, apply the declarative checks below to the current template,
baseline and acquisition outcome supplied by the owning export workflow.
These are explicitly named local evidence sources for inspection, not a new
Fusion client. During Data Loader Task Hook inspect the exact final native
upload artifact through the installed owner's supported validation workflow;
do not rewrite it or import internal framework Python functions. After approval,
the Loader verifies its persisted artifact and envelopes without rereading the
original source or rerunning task rules. Invalid downloaded artifacts never become unavailable.
Controlled negatives qualify the guard only, not a live export failure.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_cost_base_fsm_artifacts | Package preparation or candidate validation | Downloaded native template ZIP, setup-data export outcome and ZIP if available, selected target/task, artifact provenance | Verify task PJF_MANAGE_BURDEN_COST_BASES, target, matching release and business object PJF_COST_BASE; for each downloaded ZIP require exactly ASM_SETUP_CSV_METADATA.xml and PJF_COST_BASE.csv, completed native metadata and exact header CostBase,CostBaseType,Description,StartDateActive,EndDateActive,ReportSortOrder; reject unsafe paths, duplicate members, malformed CSV, extra/missing columns or ambiguous metadata; template remains mandatory schema evidence | Verified template metadata/header/release/digest plus baseline_status=available with rows, or baseline_status=unavailable and recorded fallback evidence | Header-only completed setup-data CSV is verified empty; no downloaded data ZIP invokes resolve_cost_base_export_fallback; invalid downloaded artifacts still block rather than conceal corruption |
| resolve_cost_base_export_fallback | An attempted pre-import task-data export produces no downloadable data ZIP | Owning export outcome, selected target/task, retained operation intent, authorized fallback policy and ProcessLog when available | Record unavailable download and unknown state, not zero rows; stop polling without resubmission. Only reconcile may continue; explicit create/update blocks | For reconcile only: baseline_status=unavailable, operation_basis=user_authorized_create_fallback, existing_state=unknown and risk warning | Missing target/task/attempt evidence or explicit create/update returns PJFBCB.BASELINE_REQUIRED; no ZIP for the requested batch |
| find_cost_base_in_fsm_baseline | After ARTIFACTS before TYPE when an explicit update omits type; otherwise after type resolves to native code | Verified downloaded PJF_COST_BASE.csv or recorded fallback, requested exact composite key and operation_intent | For explicit update with type omitted, first compare the exact name across the complete baseline: one match retains its saved native type, several require selection, none returns PJFBCB.TARGET_NOT_FOUND; never use the burden-create default. Then compare exact case-preserving composite keys for every requested row. Create: zero permits create, one rejects PJFBCB.DUPLICATE_CREATE even if values match. Update: zero rejects PJFBCB.TARGET_NOT_FOUND, one permits merge. Reconcile: zero permits create, one permits merge/no-op. Multiple/duplicate requested or exported keys block. Apply this decision as a Codex directive with retained evidence; do not invoke a Python function | Retained intent, exact match count/current row when available, permitted decision or specific rejection; unknown state only for reconcile fallback | Unavailable baseline blocks explicit create/update; multiple matches block every intent. Never rewrite create as update/no-op or invent absence |
| resolve_cost_base_create_start | DEFAULTS for a permitted new row only | Explicit ISO business start or confirmed workflow business IANA timezone and one shared aware captured_at instant | Preserve supplied dates; otherwise convert the one shared aware captured_at instant to the confirmed business_timezone and select its calendar date using the Codex defaulting directive. Local computation only; capture once per batch before source freeze | Business date, YYYY/MM/DD native value, supplied/defaulted provenance, business_timezone and captured_at | Missing/invalid timezone or capture returns PJFBCB.DEFAULT_DATE_UNAVAILABLE; ask for context or explicit date. No implicit host timezone, copied manual date, UI-parity assertion or new external acquisition |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_cost_base_type_parent | Every package preparation/validation; not template-only export | Selected target and fixed lookup type PJF_COST_BASE_TYPE | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_COST_BASE_TYPE | LookupType,Meaning,links | Returned LookupType exactly equals PJF_COST_BASE_TYPE | Confirmed parent identity and canonical link | Missing, wrong parent or failed read blocks; never create the parent |
| resolve_active_cost_base_type | Once for the entire preparation batch, including single-row requests and empty-baseline creates | Verified parent, all supplied/defaulted native codes or exact meanings with input row references; verified target application date/source/timezone when available for a bounded match | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_COST_BASE_TYPE/child/lookupCodes; read the complete unfiltered collection across all pages through the shared capability before classifying dates | LookupCode,Meaning,Description,EnabledFlag,StartDateActive,EndDateActive,DisplaySequence,links and collection pagination evidence | Match exact code or uniquely matched meaning after complete acquisition. Retain EnabledFlag but do not reject solely for N. An empty start is inactive with date_check=excluded_null_start, matching the ADE SQL predicate, without requiring a clock. For a populated start with verified target database date, check inclusive bounds; only an empty end is open. If target-date alignment is unavailable, retain resolved native code and bounds with effectiveness_deferred and date_check=deferred_to_fusion; preparation may continue without claiming verified effectiveness. Invalid date data still blocks | Shared snapshot, per-type native code/meaning, enabled/bounds evidence, affected rows, date_check and result; excluded_null_start, evaluated with date/source/timezone, or deferred_to_fusion with reason and warning. Do not use the client create-default date as proof of target-date alignment | Complete absence proves missing_custom/missing_seeded; missing parent is missing_parent; verified expired/future match is inactive; ambiguous identities are ambiguous; failed/incomplete read is lookup_failed. Deferral applies only to unresolved date alignment of an otherwise resolved type, never these failures. No code-to-meaning fallback, auto-create or auto-enable |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| ARTIFACTS node | Run inspect_cost_base_fsm_artifacts; when data download is unavailable run resolve_cost_base_export_fallback and select create_fallback; template validation and active-type checks still apply |
| TYPE node | Run resolve_cost_base_type_parent once then resolve_active_cost_base_type once for all requested/defaulted types through core.fusion-api.apps-common.lookups after its preflight; same environment as exports/import; authentication and transport remain owned by the shared capability. Do not issue a child GET per row or per distinct type during parent batch validation |
| Complete collection | Retrieve every page without code, meaning, enabled or date filters. Retain same target, parent, evaluation date and language context. Use collection pagination evidence through the shared client; a continuation must remain in the selected target collection. Failed pages, missing or contradictory completion evidence, repeated pages, duplicate code identities or inconsistent records make the snapshot unusable. Never infer absence from the first page, a truncated response, an item 404 or a partial read |
| Batch resolution | After collection completion, resolve each distinct input identity once against the shared snapshot and map its finding back to every affected row. Keep inactive entries for classification and all exact meaning matches for ambiguity checking. Finish all type findings before returning; do not stop at the first missing type or package only the passing rows |
| Batch outcome | All types verified active or effectiveness_deferred under this contract returns resolved, retaining every deferral warning. Only missing_custom alongside these acceptable results returns dependency_required. Any missing_seeded, missing_parent, inactive, ambiguous, invalid date data or lookup_failed finding returns issues; retain all findings and affected rows. A failed collection read overrides absence conclusions for the entire batch. Resolved is preparation readiness, not proof of deferred native effectiveness |
| Missing custom types | Return grouped missing_custom findings with exact requested identities or unresolved meanings, shared absence evidence, affected row references and parent request reference; follow dependency_required only under the batch outcome rule. Offer one consolidated set of resolution questions, not one question per cost-base row. Do not perform a child write or mark validation passed |
| Type omitted | For explicit update, apply find_cost_base_in_fsm_baseline to resolve the saved update identity on the complete current ARTIFACTS baseline before TYPE: retain the saved code for one exact name, ask for type selection on multiple matches, stop on no match/unknown baseline. Validate the retained code through the normal lookup; do not infer purpose or default a different type. Explicit blank/null is invalid. For create/reconcile only, established burden-calculation purpose may select INDIRECT COST; unresolved purpose still needs clarification |
| BASELINE node | Run find_cost_base_in_fsm_baseline for every requested key and retained intent; reject explicit duplicate create or absent update before defaulting. Only reconcile may use unavailable-baseline fallback. No partial package when any row fails |
| Evidence lifetime | Keep sanitized target/task, parent, language context, read timestamps, pagination/completion evidence, snapshot reference, resolver, per-type match count, bounds, date_check and results; record evaluation date/source/timezone only when a date comparison ran. Null-start exclusion uses excluded_null_start; deferred effectiveness uses deferred_to_fusion with unavailable-alignment reason and preview warning, not a fabricated evaluation date. Reuse only within the same preparation run and target/date/language context; refresh date-dependent findings if evaluation context changes. Obtain fresh evidence for a later run. This is a bounded collection read, not a guaranteed atomic database snapshot |
| Dependency changes | Invalidate the parent snapshot after any type mutation or target/date/language change. When prerequisite work is settled and the parent is resumed, fetch one fresh complete collection and revalidate every requested type together. This batching rule does not remove the type owner's exact pre-write and post-write verification reads or its approval gates |

The task's UI source `CostBaseTypeLookupVVO.xml` uses effective-date predicates
without an EnabledFlag predicate. In bounded target-specific qualification,
a synthetic type was returned as EnabledFlag N and was offered and saved
through the UI. These facts justify retaining the flag as evidence rather than a
standalone rejection; they do not prove the result of an FSM import or establish
that an expired or future-dated type is eligible. See
[date evidence](ora_reference_lookups.md#date-and-source-evidence) for
source-label and target-build limitations.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCB.ARTIFACTS | step | 20 | reference_lookup | verified->PJFBCB.TYPE;create_fallback->PJFBCB.TYPE;issues->PJFBCB.ERROR | PJFBCB.INPUT | stop | Inspect native template and available data, or record authorized create fallback after unavailable download |
| PJFBCB.TYPE | step | 30 | reference_lookup | resolved->PJFBCB.BASELINE;dependency_required->PJFBCB.DEPENDENCY_REQUIRED;issues->PJFBCB.ERROR | PJFBCB.ARTIFACTS | stop | Resolve parent once and all requested/defaulted types from one complete paginated collection per batch; apply Batch outcome precedence after gathering all findings; never package while any type is unresolved |
| PJFBCB.BASELINE | step | 40 | reference_lookup | resolved->PJFBCB.DEFAULTS;create_fallback->PJFBCB.DEFAULTS;issues->PJFBCB.ERROR | PJFBCB.TYPE | stop | Match exact keys with retained create/update/reconcile intent; reject duplicate create or absent update; unknown-state fallback is reconcile-only |

## Native artifact and date evidence

| Evidence check | Codex directive |
|---|---|
| Acquisition authority | Owning task-level export outcome must identify the selected task/environment and distinguish template, completed data, attempted-unavailable and no-attempt. A caller flag or filename is not proof. |
| Native archive | Require exactly the two documented members; reject unsafe/duplicate paths, encrypted or unreadable members, unsafe XML declarations, malformed CSV, ambiguous metadata and unexpected fields. Native metadata identifies TASK, EXPORT, COMPLETED, PJF_MANAGE_BURDEN_COST_BASES and PJF_COST_BASE and matches selected environment/release/template header. |
| Data baseline | Require complete parsed rows with unique nonblank composite identities; reject duplicate keys, malformed rows and invalid populated dates. A completed header-only data export is empty; a template alone is not. |
| Date representation | Compare populated dates from the current export with zero-padded YYYY/MM/DD. Business ISO dates and native strings are distinct. A conflicting target format blocks contract review rather than silently rewriting preserved values. |
| No populated date evidence | Header-only/unavailable data supplies no observed format. Retain the documented YYYY/MM/DD contract with that limitation and all baseline/fallback gates; never infer format from XML timestamps, REST dates or UI locale. |
| Final upload artifact | Before preview, check the same member metadata, six-column header, row widths, identity uniqueness and native-date shape on the exact artifact supplied by the installed Loader workflow. Do not rewrite it. The Loader owns protected artifact persistence, integrity and approval verification; do not create alternate approval files or rerun source checks after approval. |

## Date and source evidence

The retained development source query is
TRUNC(SYSDATE) BETWEEN START_DATE_ACTIVE AND NVL(END_DATE_ACTIVE,SYSDATE).
An empty start cannot satisfy it; only the empty end is open-ended. The query
has no EnabledFlag predicate. UI defaulting separately uses
ApplSessionUtil.getCurrentLocalSqlDate(); the session day and database day
are distinct authorities. No source review proves a target pod's current build
or clock. HTTP Date, an export timestamp and a user timezone do not establish
the database application date. Do not add a SQL/browser/API clock acquisition
route when the selected workflow lacks one.

Retained public sources are the [26D lookup-code contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-get.html),
the [26D CSV package guide](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
and the [26D burden cost base object](https://docs.oracle.com/en/cloud/saas/project-management/26d/fabpm/bo_oraErpCoreProjectRatesSetup_ProjectBurdenCostBase.html).
They describe fields/package conventions, not a supported current-time
acquisition operation or universal target default. These are retained source
references, not an assertion that 26D is the current target release.
Current-target artifacts and the owning documentation workflow must establish
release alignment when needed.

## LOV source trace

All following source paths are relative to
fusionapps/prj/components/projectsFinancials/foundation/setup/burdenRates/.
The retained direct review used source label
FUSIONAPPS_11.13.26.10.0_LINUX.X64_261031.1200 on 2026-11-10.

| Layer | Source and finding |
|---|---|
| UI | publicUi/public_html/oracle/apps/projects/foundation/setup/burdenRates/publicUi/page/BurdenCostBase.jsff:100-106 binds selectOneChoice to row.bindings.Meaning.inputValue and Meaning.items. |
| Page binding | publicUi/adfmsrc/oracle/apps/projects/foundation/setup/burdenRates/publicUi/page/BurdenCostBasePageDef.xml:13-17 exposes Meaning from CostBaseVO. |
| List mapping | protectedUiModel/src/oracle/apps/projects/foundation/setup/burdenRates/protectedUiModel/view/CostBaseVO.xml:24-38 uses LOV_Meaning and ListRangeSize10; displays Meaning and derives CostBaseType from LookupCode. |
| Validation | protectedModel/src/oracle/apps/projects/foundation/setup/burdenRates/protectedModel/entity/CostBaseEO.xml:43-44,153-162 uses the CostBaseTypeLookupVVO accessor for list validation. |
| Eligibility | protectedModel/src/oracle/apps/projects/foundation/setup/burdenRates/protectedModel/view/CostBaseTypeLookupVVO.xml:19-22 contains the database-date predicate, FETCH_AS_NEEDED and FetchSize11. |

The configured ten-item range is a candidate explanation for truncated options
and blank labels, not verified runtime causality or proof a type is absent.
Resolve the complete lookup, keep inactive entries for classification, and
preserve exact saved native codes even when the UI label is blank. Never create
a lookup, clear/change its type, or substitute Burden cost because of display
behavior. A UI comparison gap does not block an otherwise validated native
preparation/import/readback. No ADE/source edit, build or deployment belongs to
this task. Source snippets and historical OTHER imports are not fresh parity.
