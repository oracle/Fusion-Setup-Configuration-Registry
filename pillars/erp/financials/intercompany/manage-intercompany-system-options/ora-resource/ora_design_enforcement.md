# Intercompany System Options Design Enforcement

Sources: supplied Manage_Intercompany_System_Options.md; [Oracle system options](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/intercompany-system-options.html); [transaction types](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/intercompany-transaction-types.html); [period status](https://docs.oracle.com/en/cloud/saas/financials/26a/faigl/intercompany-period-status.html); and the verified EDM pages cited below. This file owns business policy; it does not write Fusion or implement an import route.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Validate supplied task data | Use captured task inputs and supported native representations; Data Loader/native FSM owns application of the submitted update, not an extra FSCR baseline comparison |
| 2 | Enforce applicable policy | Enforce singleton, currency, calendar and dependency requirements |
| 3 | Prepare downstream gate evidence | Require complete technical readiness and requested-update confirmation before handing off to the existing executor |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error |  | The request asks FSCR to create/delete a configuration, fabricate an identity, or force an update outside the selected native route | Use the supported Data Loader/FSM update route. Native application handling owns record resolution and rejects unsupported operations; do not add a separate current-state read or no-change shortcut | No duplicate insertion |
| No configuration is found | Error |  | The native Data Loader/Fusion result reports a missing or incompatible configuration | Surface the actual native failure; no automatic initialization, create/delete fallback or replay. FSCR performs no separate existence lookup | No create or delete in this task contract |
| A positive minimum amount is set | Error | resolve_intercompany_currency | Minimum Entered Currency is missing or invalid | The supplied entity raises FUN_MIN_CUR_NOT_DEFINED; resolve a valid minimum currency. Do not reject zero solely because currency is absent | Correct business input |
| Minimum entered currency is supplied or retained in the proposed configuration | Error | resolve_intercompany_currency | Both currencies are nonblank and resolve to different canonical codes; apply even when minimum amount is absent or zero. If a supplied currency cannot be resolved, reference readiness blocks separately | When both currencies are populated they must match (FUN_MIN_CUR_NOT_EQUAL_SYS_CUR). Reject a mismatch before preview or import; compare resolved codes, not display labels. Clearing Intercompany Currency alone does not clear Minimum Entered Currency. MIN_TRX_AMT_CURRENCY and DEFAULT_CURRENCY are schema references; use only verified FSM mappings | User corrects the minimum currency; never silently replace an explicitly entered conflicting value |
| Conversion Rate Type is selected or retained | Error | resolve_conversion_rate_type | No unique exact reference, incomplete evidence, conflicting selectors or stored conversion code User | Use an Intercompany-eligible conversion type; show the resolved display label and stored code before handoff | User selects a valid reference; no silent fallback |
| An intercompany calendar is selected | Error | resolve_intercompany_calendar | No unique exact identity, Commitment/unknown/null calendar type, incomplete response, or period type conflicting with returned PeriodType | Require an accounting calendar from the documented LOV; use its exact returned period type; confirm separate FSM mapping before serialization | Resolve identity; no period-type override |
| Existing calendar is replaced | Error |  | FSCR attempts to precompute period-status eligibility, force the replacement or claim success without the Data Loader result | Delegate calendar-replacement eligibility to core.data-loader and native FSM import enforcement. Keep calendar identity and returned period-type validation; surface native rejection through the owning Data Loader error/status workflow | No separate period-status precheck, forced replacement or automatic period changes |
| Default transaction type is selected | Error | resolve_default_transaction_type | Reference is disabled, ambiguous or unsuitable for the intended flow | Resolve an enabled eligible type; multitier-enabled types are unavailable to standard flow | Select a suitable reference |
| Technical values are serialized | Error |  | FSCR reconstructs native FSM mappings, invents a missing code/default or replaces an actual exported representation with an unproved UI label | Preserve supported native metadata and values; rely on Fusion application code validation and migrator reference resolution through Data Loader. Unsupported requested edits remain input/mapping issues | Regenerate after resolving evidence |
| Transfer or Receivables summarization choices are changed | Error |  | Business choice, supported option set or target representation is unresolved | Confirm intended behavior and verify task metadata before including these fields | No guessed defaults |
| Any package is proposed | Error | resolve_system_option_export_contract | The standard export failed, applicable source validation or Task Hook validation failed, task-specific import completeness is unproved, or a requested changed value lacks a supported mapping/default/preservation rule. Missing pillar-authored generic package inventories alone do not block standard export. Successful export does not clear task-graph readiness or approval gates. | Complete the first-attempt readiness record; never submit a discovery import | Resolve evidence then regenerate |
| GL_BATCH_FLAG is exposed | Error | resolve_system_option_export_contract | A generated artifact treats this mandatory column as an active business transfer option or invents its missing technical default | XDF marks it Not currently used; keep supplied native artifact content and delegate its application to the native update contract; do not fetch current settings or invent an initial-import value | No invented business option |
| APAR_BATCH_FLAG is interpreted | Error |  | It is mapped to a generic AP/AR transfer mode rather than the documented Receivables-distribution summarization choice | Use the verified summarization option mapping and one-character accepted code | Resolve metadata mapping |
| Existing record is updated | Error |  | Supplied data fabricates or resets an identity/version, or the native result reports a stale-version/conflict failure | Let Data Loader preserve the approved source and native FSM resolve/apply the update. Do not claim an independent current-state comparison or concurrency guarantee; report native conflicts through the owning error/recovery workflow | No manual identity or version fix |
| Internal or audit fields are encountered | Error | resolve_system_option_export_contract | User input invents Who, AI-agent attribution, seed-source or seed-set values from schema defaults | Treat schema defaults as server behavior; preserve or omit only as the supported task contract dictates | No customer override inferred from XDF |
| Optional AR transaction or memo reference is exposed | Error | resolve_system_option_export_contract | DEFAULT_AR_TRX_TYPE_ID or DEFAULT_MEMO_LINE_ID is substituted for DEFAULT_TRX_TYPE_ID, or a foreign-key relationship is asserted from the column name alone | Keep the three identity domains distinct and obtain supported reference metadata for fields actually in task scope | Resolve a documented mapping |
| Update is explained | Warning |  | Impact statement implies retroactive transaction changes | Explain that system-option changes affect new transactions only | Correct the impact statement |
| Minimum amount is supplied | Error |  | Value is negative | Reject with FUN_NON_ZERO_AMOUNT; zero is allowed despite the message identifier | User corrects the amount |
| Amount and minimum currency are supplied | Error | resolve_intercompany_currency | Amount precision is incompatible with currency precision, or precision evidence is unavailable | FUN_SOPT_AMT_PRECISION; supplied ADF analysis uses floating-point string conversion. Resolve currency precision before claiming acceptance; do not assume two decimals | User corrects precision; no silent rounding |
| Hidden SubledgerIntercoCurrency is X in captured task data | Error |  | Intercompany Currency is blank | Apply FUN_SYSOPT_NO_DEF_CURR only when the required facts are explicitly available in captured task data; otherwise leave hidden-state enforcement to native validation without fetching a baseline | User supplies valid currency or resolves approved context |
| Calendar update commits through a future authorized executor | Warning |  | Verification omits calendar synchronization outcome | Supplied entity invokes synchronization copying missing GL-period information into intercompany statuses after calendar change; capture supported verification evidence without inventing a second mutation | Verification only through the selected workflow |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_system_option_export_contract | Before update artifact generation | Successful standard FSM export and the actual returned artifact/metadata when needed; shared artifact and Data Loader source-validation results; Task Hook results for task-specific rules; supported completeness and transformation evidence before import. A user-supplied header/member inventory is not required to invoke standard export. | ora_reference_lookups.md |
| resolve_intercompany_currency | Currency or threshold is present | Valid accepted currency identities and, when amount precision is validated, resolved_currency.Precision from preferredCurrenciesLOV for the exact Minimum Entered Currency. This read-only integer is regular currency decimal precision and maps to CurrencyPEO.Precision; do not substitute ExtendedPrecision or MinimumAccountableUnit. Missing, null or invalid precision blocks applicable validation. Native entity validation also uses float-to-string conversion and needs boundary QA; no claim of exact decimal equivalence | ora_reference_lookups.md |
| resolve_conversion_rate_type | Conversion rate is selected, retained or changed | Unique eligible stored conversion code and display name; separate accepted FSM mapping | ora_reference_lookups.md |
| resolve_intercompany_calendar | Calendar is present or changed | Unique exact calendar identity, Accounting type classification and returned PeriodType; FSM mapping remains separate | ora_reference_lookups.md |
| resolve_default_transaction_type | A default transaction type is present | Enabled and flow-eligible exact reference | ora_reference_lookups.md |

## Native Update Handling

Data Loader captures the selected source, owns its preview/approval and submits through the native FSM path. FSCR does not fetch current options, compare a before/after baseline, skip an identical update, or promise preservation of omitted values based on an independent read. Native application handling determines the update result; report its actual failure or conflict without inventing keys, initialization or retries.

Calendar validation source: Oracle 26D Accounting Calendars LOV, collection GET and item GET. These read-only documentation contracts supply calendar identity and period-type evidence; they do not prove the FSM serialization mapping or calendar-change period status.

## Schema and Source Boundaries

Schema source: Developer-supplied XDF table definition, series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, header revision /st_fusionapps_pt-v2mibfphdev/7 dated 2026-09-17 12:12:44. This is schema evidence for that source revision, not proof of the target environment release, live row values or FSM import shape.

The XDF table comment states one system-level row (line 1712), but the logical FUN_SYSTEM_OPTIONS_PK declaration on SYSTEM_OPTION_ID is disabled (lines 1660-1668). The physical unique indexes are FUN_SYSTEM_OPTIONS_U1 on SYSTEM_OPTION_ID plus ORA_SEED_SET1 (lines 1801-1817) and FUN_SYSTEM_OPTIONS_U11 on SYSTEM_OPTION_ID plus ORA_SEED_SET2 (lines 1856-1872). These indexes distinguish identity/edition combinations; they do not constrain the table to one row or establish a constant SYSTEM_OPTION_ID. Separately, the supplied ADF entity analysis identifies application record SYSTEM_OPTION_ID=0 and disables create/delete; that is application-version evidence, not an import key or XDF constraint. Verify the single logical application configuration through the supported task context, not a naive physical-row assumption.

No foreign-key or check-constraint list is declared in this XDF. The absence of schema checks does not remove documented functional requirements or reference validation; it means this source cannot prove a flag enum, a minimum-amount range, or a declared FK. Existing currency/calendar/transaction-type business rules remain sourced to the functional documentation and developer requirements.

The supplied XDF is used for physical schema facts; the public FUN_SYSTEM_OPTIONS EDM is contextual evidence, and the [FUN_TRX_TYPES_B EDM](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/funtrxtypesb-25728.html) remains the separate transaction-type schema reference. Neither a schema key nor developer updatePermitted metadata proves that an FSM field is writable. Do not generate SQL, database logic or direct service writes from this reference.

## Synthetic Golden Scenarios

These are source-review fixtures, not live Fusion tests. Assume verified target-bound resolver outputs only for the described case. The current task graph is structurally ready; each run must still pass the normal planner and applicable input, reference, mapping and completeness checks before handoff to the existing Data Loader preview/approval workflow. Calendar fixtures use synthetic CAL_A and reference fixtures use synthetic CUR_A/CUR_B identifiers, not real customer values.

| Scenario | Synthetic Facts | Expected Rule Outcome | Expected Branch or Terminal |
|---|---|---|---|
| GC01 native equality handling | Supplied native values happen to match current Fusion settings; FSCR has not fetched those settings | No separate FSCR equality test or no-change shortcut; evaluate supplied data and use Data Loader/native update handling | ICSO.CHECK_DEPENDENCIES ready to ICSO.ENFORCE_DESIGN; eventual ICSO.HANDOFF is not native success |
| GC02 changed option | Native summarization input is supplied and all applicable task checks pass | No extra before/after comparison; hand off to the existing Data Loader preview/approval workflow | ICSO.CHECK_DEPENDENCIES ready to ICSO.ENFORCE_DESIGN to ICSO.READINESS_GATE to ICSO.HANDOFF |
| GC03 native missing configuration | Simulated native Data Loader/Fusion result reports missing configuration | Surface the native error; do not initialize, create or automatically retry | Downstream Data Loader result; no FSCR baseline/existence lookup |
| GC04 currency mismatch | Intercompany CUR_A; minimum CUR_B; amount zero | FUN_MIN_CUR_NOT_EQUAL_SYS_CUR; block even at zero | ICSO.ENFORCE_DESIGN blocked to ICSO.ERROR to RETURN_ISSUES |
| GC05 positive threshold without currency | Amount 10; Minimum Entered Currency absent | FUN_MIN_CUR_NOT_DEFINED | ICSO.ENFORCE_DESIGN blocked to ICSO.ERROR to RETURN_ISSUES |
| GC06 negative threshold | Amount -1 | FUN_NON_ZERO_AMOUNT; zero boundary itself is allowed | ICSO.ENFORCE_DESIGN blocked to ICSO.ERROR to RETURN_ISSUES |
| GC07 ambiguous reference | Two distinct exact currency-name matches | No arbitrary first match; reference resolution blocked | ICSO.RESOLVE_REFERENCES blocked to ICSO.ERROR to RETURN_ISSUES |
| GC08 denied or partial read | Read denied, or hasMore true with paging stopped | Unresolved lookup; never report no match | ICSO.RESOLVE_REFERENCES blocked to ICSO.ERROR to RETURN_ISSUES |
| GC09 native calendar rejection | Approved calendar replacement is submitted through Data Loader; simulated native import result rejects the change | Surface the native failure; no FSCR period-status lookup, forced replacement or automatic retry | Downstream Data Loader result; resource handoff is not import success |
| GC10 incomplete contracts | A deliberately incomplete synthetic candidate registry is supplied; not the current compiled task | Planner rejects the synthetic incomplete candidate; normal current task must plan without override | No executable task plan |
| GC11 clearing currency | Captured source explicitly contains CUR_A in both fields; requested edit clears only Intercompany Currency; amount zero; hidden flag not X | ADF does not clear minimum currency; equality rule applies only if both populated. Native handling of the supplied representation still applies | Source-review behavior; no live approval implied |
| GC12 reset | Explicit reset intent; unchanged default transaction type; unchanged calendar attributes | Transaction type retained; calendar not unconditionally cleared; reset uncommitted until save | Source-review behavior; no implicit import reset |
| GC13 precision | Synthetic currency precision 2; amount 1.234 | FUN_SOPT_AMT_PRECISION; no silent rounding | ICSO.ENFORCE_DESIGN blocked to ICSO.ERROR to RETURN_ISSUES |
| GC14 save failure | Commit reports error | No saved-success result; remain on edit page | Runtime UI behavior not exercised |
| GC15 calendar eligibility not independently determined | Calendar identity and period type resolve; FSCR has no separate period-status evidence | Do not block solely for missing FSCR period-status evidence or assert eligibility. Rely on Data Loader/native import and its result | Normal task handoff remains subject to other readiness gates; native result is authoritative for execution |
| GC16 no minimum currency at zero | Amount 0; both currencies absent; hidden flag not X | Positive-amount currency requirement does not fire; other gates remain mandatory | Source-review boundary; no overall readiness claim |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICSO.ENFORCE_DESIGN | step | 50 | design_enforcement | passed->ICSO.READINESS_GATE;blocked->ICSO.ERROR | ICSO.CHECK_DEPENDENCIES | stop | Evaluate supplied task data and applicable business rules before the existing Data Loader preview/approval handoff; no local current-state comparison |

## Supplied ADF Evidence

Developer-supplied ADF implementation analysis (2026-10-20), inspected series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; runtime behavior was not exercised. SystemOptionEOImpl.java (identity/create/delete: 350; amount/currency/precision: 72; warnings: 213; synchronization: 257; reset: 319), SystemOptionEO.xml (validators: 947), SystemOptionVO.xml (LOV mappings: 59), PeriodStatusVVO.xml (open-period criterion: 143), and FunSystemOptionBean.java (save handlers: 108).

This source establishes inspected application behavior only. It does not establish an FSM field/header, target runtime identity, accepted import code, live read contract or local data authority. Keep unresolved execution contracts blocking.

## Contract Completion Requirements

Use the normal compiled task plan with the existing Data Loader preview/approval workflow. Native field/reference resolution, code acceptance, calendar eligibility and update/existence/conflict handling are delegated to Data Loader/Fusion. This task performs no independent baseline read, before/after comparison or no-change shortcut, and makes no guarantee that Data Loader compares current settings or preserves omitted values through a separate read. Keep supplied native data intact and report actual native results. Structural readiness is separate from behavioral evidence and merge authorization.
