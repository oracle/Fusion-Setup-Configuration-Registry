# Financial plan type outcomes and recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing business input | Ask for the missing choice or present candidates through the declared reader; no substituted class/calendar. Omitted or blank create StartDate returns START_DATE_REQUIRED with missingBusinessInputs identifying StartDate and its question; no guessed date or ZIP. Preserve omitted StartDate on sparse updates |
| Missing template/baseline | Obtain the exporter approval and acquire through shared.setup-export.task-level-export; do not call the adapter unavailable merely because files are absent |
| No session before preparation | Expected; finish preparation, then start scripts/run_load_session.py through the declared core Data Loader step |
| Invalid input/catalog | Return blocked with safe field/member code; no payload values in routine errors |
| Batch record failure | Return the failing record index and safe task code; no ready subset or loadable batch ZIP. Mixed-mask holds identify the member/field. A partial or uncertain server outcome requires per-identity reconciliation, never automatic replay of the complete batch |
| Missing evidence | Return not_ready with exact missingDependencies and resolver; CLI writes no loadable package and exits nonzero |
| Qualification hold | Name CALENDAR_DERIVATION_SETTER_PRECEDENCE and the requested setting. Sponsored status alone is not a qualification hold. It is not an invalid business value or an implicit production waiver |
| Missing retention intent | An unselected-source N cell that differs from the source initializer requires its exact original retained setting or the independently validated existing typed customer-selected profile; otherwise block as EXPLICIT_RETENTION_CHOICE_REQUIRED. Do not infer intent from calendar/currency/mode, another batch record or a past customer decision. Omitted choice keeps the source initializer owned by ora_defaulting_rules.md |
| Configured flexfield value loading | Exact option Attribute1 through Attribute30 or AttributeCategory cells, including supplied blanks, block with TARGET_QUALIFICATION:CONFIGURED_FLEXFIELD_VALUE_LOADING before a loadable ZIP or passing captured validation. A configuration-metadata reader is available through inspect_planning_options_dff_metadata; missing evidence, successfully resolved configuration and unqualified value-loading/deployment scope are distinct facts. Do not call the business value invalid, claim metadata is unavailable, discard the requested extension or suggest metadata alone removes this hold. Other held option columns keep their existing diagnostic |
| Duplicate operation | Exact operation duplicate blocks with TARGET_QUALIFICATION:DUPLICATE_NATIVE_OPERATION in preparation and captured operation validation. Preserve the complete source/target intent for the manual handoff. This is unsupported native-operation qualification, not a duplicate-name collision, invalid customer name or retryable import failure. Do not synthesize a create by copying an export. Other unsupported operation strings keep their generic diagnostic |
| Export selection scope | Outside the bounded raw-cost-total exclusion return TARGET_QUALIFICATION:RAW_COST_TOTAL_EXCLUSION_PROFILE with no loadable ZIP. Do not silently ignore the choice, emit a standard substitute or load a ready subset |
| Representation and copy disclosure | Budget summary blank versus N is a native route difference, not exact equality. Duplicate intentionally resets header dates/default designation and runs a distinct option/Excel-copy lifecycle; the create route requires Budget null summary and qualified generated Excel profiles. These are separate execution contracts. Report exact native differences without describing Duplicate as exact copy or FSM import corruption |
| Single-currency assignment default | Return not_ready with qualified_single_currency_assignment_default_mapping and affected parent/option; no ZIP. Explicit/captured create Y with multicurrency N blocks as ASGN_SINGLE_CURRENCY_REQUIRES_MULTICURRENCY, reflecting native PJO-2205503. Do not invent N/null/omission, alter multicurrency or retry an accepted batch. Existing unchanged update values do not acquire this create guard |
| Reference failure/zero/many | Failed/partial/expired/wrong-target read blocks; never call a value absent on that basis. Only a qualified complete result establishes no exact match |
| Capture/handoff failure | Local preflight returns an allowlisted task code, sanitized task/target, failure_class and code-specific nextAction; filesystem errors are artifact_persistence. Unknown exception text, paths, credentials and payloads are excluded. Record actual phase/command/error and known IDs. Use the documented public core session; the host evaluates its current capture and independent evidence. The optional task launcher only replaces its process with the public CLI. Cancel through the existing handle before changing source/evidence. No fabricated event, source reread, capture file or alternate importer |
| Auth/authz/transport/API | Use owning core client diagnostics and permitted read-token refresh only; redact secrets |
| Persistence failure | Preserve input exports; refuse output overwrite and report failed artifact write |
| Uncertain initiation/timeout | Retain target, task, process/request ID, last status, elapsed wait and next status/reconciliation action; no automatic retry |
| Failed job/skipped child | Retrieve process logs through owner, retain partial successes and errors; reconcile both native passes |
| Independent comparison | Reconcile every requested parent in the batch and require its own actual option cardinality/PlannedForCode to match its approved amount mode. Report per-parent findings plus global preservation issues; one failed comparison prevents aggregate acceptance. No blanket exemption for rows belonging to the new plan: extra sets, currencies, options, rates, Excel or control rows require reconciliation. Generated translations are accepted only for the corresponding requested new parent, unchanged approved source Name/Description and a language/source pair demonstrated by the independent baseline or explicitly submitted self-source pair. Defaults within requested new identities may fill omitted fields; they do not authorize new relationships. matched_requested_delta/already_matches are comparison findings. Business acceptance also needs terminal status, row-log review and fresh authorized readback evidence |

Before classifying an export outcome as indeterminate, reconcile the approved invocation with existing project exports and the owning exporter log. Validate/reuse an already downloaded matching artifact or resume a known process through its result helper. Missing terminal output alone does not authorize a new export. Preserve redacted command/exit diagnostics when no usable evidence is found.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation | Operation, original selections, masks, defaults/copies/normalizations, artifact hashes, qualified references and any exact remaining hold |
| Runtime | Preserve sanitized issues, exact missingDependencies, ordered ruleResults, task/target identity, failure class and safe next action in the existing core failure response. No captured rows/reference payloads or secrets. blocked/not_ready cannot reach preview or submission |
| Core approval | Display core's prescribed user-facing Markdown and use its same-session contextual approval; no second approval gate |
| Preservation | Compare every existing row/field across all eight components and every requested supplied value; identify skipped/missing rows and unexpected additions requiring reconciliation |
| Inherited Description comparison | Apply only the exact qualified branch in references/inherited-description-readback.md. Derive inherited blank Description expectations from the approved submitted header, never the actual answer. Expose each expected/actual value and qualification profile. All other cells, translations and identities remain strict; a matching comparator does not prove terminal execution or acquisition |
| Repair | Original receipts, known persisted effects and exact separately approved repair delta; no blind import/POST replay |

Persist runtime evidence, redacted diagnostics, durable run records and token usage in the selected project. Offline preparation and validation helpers perform no login, network access, upload, import or live polling. The declared lookup acquisition wrapper delegates read-only GET requests and authentication to the core REST client; the public persistent Data Loader session owns preview, approval, upload and initiation. The task launcher never imports core internals, marks rules passed or sends approval.

CURRENCY_DISPLAY_UPDATE_HELD means the request would change the display option on an existing record. Preserve the existing value; the supported currency-display change in this version applies to new options only.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FPT_GATE | step | 60 | execution_gate | ready->FPT_READY;blocked->FPT_ERROR | FPT_DESIGN | stop | Task Hook runtime at awaiting_task_rules only when status is ready_for_preview after prior rules passed with qualified evidence and that session's task binding; return findings before core preview; not a pre-preparation session requirement |
| FPT_READY | terminal | 65 | terminal | none | FPT_GATE | stop | Return runtime validation findings to the same Data Loader session before preview; no write or business PASS implied |
| FPT_ERROR | step | 70 | error_handler | reported->FPT_FAILED | none | stop | Evaluated Task Hook runtime failure; collection and acquisition pending actions use their declared earlier phases |
| FPT_FAILED | terminal | 80 | terminal | none | FPT_ERROR | stop | Return FAILED or MISSING with exact missing contract and no side effects |
