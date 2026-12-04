# Collections Strategy Task input validation

## Authority and boundaries

Source IDs refer to the exact reviewed source register below. Package structure establishes serialization only. UI defaults and ListBindings establish UI behavior only. Unresolved import behavior remains TBD and cannot silently become a supported value, operation or default. Run Book owns input and orchestration; core.data-loader owns package processing, immutable preview, approval and writes.

## Required Groups

The current expected-translation-effect evidence is qualified for export release 11.13.27.01.0. A receipt cannot qualify another release merely by repeating that release from a new baseline; obtain release-applicable evidence through the Builder before enabling that effect contract there. Schema-compatible parsing of other releases remains separate from execution qualification.

For a parent Description update with the observed two-row US/KO SourceLang=US pattern and matching baseline Descriptions, require operation.expectedTranslationEffects. The reviewed receipt binds baselineSha256, ProcessEnv, ProcessRelease, reviewed=true, a nonblank sourceRef and sourceIds=[SRC-LIVE-DESCRIPTION-TRANSLATION-20261029]. Its effects array is sorted by Language (KO, US); each entry contains exact Language, SourceLang, before and after. Before must match the fresh child baseline and parent Description; after must equal the requested parent Description. Reject stale, incomplete, duplicate, unrelated or contradictory effects before candidate preparation. Display the complete receipt in the normalized preview. This is a reviewed expected result, not an independent translation write or a general SourceLang propagation rule.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Exact task and environment | Exact task code, current target/release and exact task template | Stop before package preparation | Use current same-task metadata and authorized nonproduction context | Every request |  |
| Root required model inputs | Name, WorkType, CategoryType, EnabledFlag | Ask a bounded question; audit values remain service-owned | Collect all four explicit values and apply field-specific type, domain, length and target-evidence checks; this skill injects no import defaults | Create analysis; do not reinterpret omitted update values as blanks |  |
| Update target and requested values | Exact source-backed identity and explicit requested changes | Ask for exact target/change; no candidate while material ambiguity remains | Name is AltKey in migration VO; hidden primary key is not business input; preserve update/rename uncertainty | Update analysis |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Wait values | Reject negative OptionWaitTime, PreExecutionWait, PostExecutionWait or ClosureTimeLimit; SRC-CODE-EO; FND:::FND_CMN_POSITIVE_OR_ZERO | A specified value for one of these fields |  |
| Unique Name | Duplicate Name violates source EO unique constraint; IEX:::IEX_STRATEGY_TASK_UNIQUE. Fresh export establishes observed identity only; no rename inferred. | Create or conflicting identity |  |
| Transaction-level conditions | When TrxLevelFlag is Y, reviewed EO expression rejects ORA_DAYS_LATE with positive pre/post waits, missing condition value/operator; ORA_NA with positive condition value; or missing condition code. SRC-CODE-BCS; IEX:::IEX_TRX_LVL_WT_CDN_ERR. Do not infer further accepted values. | Transaction-level task |  |
| Audit override | CreatedBy and LastUpdatedBy are service-owned and IsUpdateable=false in migration VO; reject business overrides. Preserve source evidence and key/audit controls. | Every request |  |
| Exact package shape | Use template-generated members and ordered headers; reject short/long rows, header drift, wrong task/release/environment, unsafe archive members, stale baseline and candidate/hash mismatch. Serialize trailing empty values explicitly. | Every package |  |
| Atomic preflight | Resolve material input and conflicting operations before any candidate; one invalid or ambiguous bulk row prevents the entire candidate. No product volume maximum is inferred. | Bulk or mixed input |  |
| Dates and no-op | Use exact metadata types; reject malformed or reversed dates where an evidenced date relationship exists. No-op updates produce no mutation candidate. | Applicable fields and updates |  |

## Complete package-field analysis

| Field | Metadata Type | Required Model Boundary | Input Ownership | Create Contract | Update Contract | Validation Boundary | Evidence |
|---|---|---|---|---|---|---|---|
| ORA_IEX_STRATEGY_TASK.CategoryType | string | Required in EO/VO model | Developer business input or preserved baseline; final import role unresolved | supported | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ClosureTimeLimit | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Nonnegative value; FND:::FND_CMN_POSITIVE_OR_ZERO; SRC-CODE-EO | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.ClosureTimeUom | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.CompetenceId | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.CreatedBy | string | Required in EO/VO model | Service-owned audit; exclude business overrides and preserve recorded baseline | unsupported | unsupported | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.Description | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | supported: non-empty custom-task Description | Exact Name target; confirm non-predefined status; non-empty text only; omission preserves baseline; blank clearing unqualified | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-DESCRIPTION-UPDATE-20261028 |
| ORA_IEX_STRATEGY_TASK.EnabledFlag | string | Required in EO/VO model | Developer business input or preserved baseline; final import role unresolved | supported | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.EscalateYn | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ExecutionTimeUom | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.FulfilTempId | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.FulfilTempName | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.LastUpdatedBy | string | Required in EO/VO model | Service-owned audit; exclude business overrides and preserve recorded baseline | unsupported | unsupported | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.Name | string | Required root business key on create; exact existing Name identifies update target; SRC-CODE-IMPORT-VO, SRC-CODE-EO | Developer-supplied business key; exact Name alternate key in migration VO/EO; no rename | supported | unresolved | Unique alternate-key Name; IEX:::IEX_STRATEGY_TASK_UNIQUE; rename not qualified | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.NotifyYn | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.OptionWaitTime | long | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Nonnegative value; FND:::FND_CMN_POSITIVE_OR_ZERO; SRC-CODE-EO | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.OptionWaitTimeUom | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.OptionalYn | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.PostExecutionWait | long | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Nonnegative value; FND:::FND_CMN_POSITIVE_OR_ZERO; SRC-CODE-EO | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.PreExecutionWait | long | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Nonnegative value; FND:::FND_CMN_POSITIVE_OR_ZERO; SRC-CODE-EO | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.PriorityType | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ProgramApplicationId | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ProgramId | long | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ProgramUpdateDate | date | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.RequestId | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.SameResourceYn | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ScheduleUom | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.ScheduleWait | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.SecurityGroupId | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.TemplateName | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Explicit optional create input for 11.13.27.01.0; omit when unspecified | supported (source-backed; exact persisted observation on 11.13.27.01.0) | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 |
| ORA_IEX_STRATEGY_TASK.WorkType | string | Required in EO/VO model | Developer business input or preserved baseline; final import role unresolved | supported | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.WorkflowItemType | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.XdoTemplateId | decimal | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.TrxLevelFlag | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Source expression enforces days-late/operator/value/wait compatibility; IEX:::IEX_TRX_LVL_WT_CDN_ERR | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ExecutionConditionValue | long | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Source expression enforces days-late/operator/value/wait compatibility; IEX:::IEX_TRX_LVL_WT_CDN_ERR | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ExecutionConditionCode | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Source expression enforces days-late/operator/value/wait compatibility; IEX:::IEX_TRX_LVL_WT_CDN_ERR | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK.ExecutionConditionOperator | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Source expression enforces days-late/operator/value/wait compatibility; IEX:::IEX_TRX_LVL_WT_CDN_ERR | SRC-FSM-PACKAGE, SRC-CODE-IMPORT-VO, SRC-CODE-EO |
| ORA_IEX_STRATEGY_TASK_TRANSLATION.CreatedBy | string | Required in EO/VO model | Service-owned audit; exclude business overrides and preserve recorded baseline | unsupported | unsupported | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-TL-VO, SRC-CODE-TL-EO |
| ORA_IEX_STRATEGY_TASK_TRANSLATION.Description | string | Not marked not-null in reviewed EO/VO; import conditionality unresolved | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-TL-VO, SRC-CODE-TL-EO |
| ORA_IEX_STRATEGY_TASK_TRANSLATION.Language | string | Required in EO/VO model | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-TL-VO, SRC-CODE-TL-EO |
| ORA_IEX_STRATEGY_TASK_TRANSLATION.LastUpdatedBy | string | Required in EO/VO model | Service-owned audit; exclude business overrides and preserve recorded baseline | unsupported | unsupported | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-TL-VO, SRC-CODE-TL-EO |
| ORA_IEX_STRATEGY_TASK_TRANSLATION.Name | string | Required in EO/VO model | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-TL-VO, SRC-CODE-TL-EO |
| ORA_IEX_STRATEGY_TASK_TRANSLATION.SourceLang | string | Required in EO/VO model | Developer business input or preserved baseline; final import role unresolved | unresolved | unresolved | Application validation unresolved except explicitly cited EO rules | SRC-FSM-PACKAGE, SRC-CODE-TL-VO, SRC-CODE-TL-EO |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX_TASK_INPUT | step | 1 | validate_input | success->IEX_TASK_LOOKUPS;failure->IEX_TASK_RETURN_ISSUES | none | stop | Selected exact task before candidate preparation |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_IEX_STRATEGY_TASK::CategoryType, ORA_IEX_STRATEGY_TASK::ClosureTimeLimit, ORA_IEX_STRATEGY_TASK::ClosureTimeUom, ORA_IEX_STRATEGY_TASK::EnabledFlag, ORA_IEX_STRATEGY_TASK::ExecutionTimeUom, ORA_IEX_STRATEGY_TASK::Name, ORA_IEX_STRATEGY_TASK::OptionWaitTime, ORA_IEX_STRATEGY_TASK::OptionWaitTimeUom, ORA_IEX_STRATEGY_TASK::PostExecutionWait, ORA_IEX_STRATEGY_TASK::PreExecutionWait, ORA_IEX_STRATEGY_TASK::ScheduleUom, ORA_IEX_STRATEGY_TASK::TemplateName, ORA_IEX_STRATEGY_TASK::WorkType -->
<!-- fscr-update-fields: ORA_IEX_STRATEGY_TASK::Description -->

<!-- E2E-DISCOVERY:COLLECTIONS-TABLE-DECLARED-STRING-LENGTHS -->
## Qualified database string lengths

User-supplied database metadata declares CHAR_USED=C for both task tables. Use CHAR_LENGTH as the character maximum; DATA_LENGTH and the supplied CHAR_COL_DECL_LENGTH values are not substitute character limits. All numeric CHAR_LENGTH values match the reviewed .table declarations and exported attribute EO precisions. The query environment and execution time were not supplied; no independent pod query is claimed.

| Entity | Field | Maximum characters | Database byte capacity |
|---|---|---|---|
| ORA_IEX_STRATEGY_TASK | CategoryType | 30 | 120 |
| ORA_IEX_STRATEGY_TASK | ClosureTimeUom | 60 | 240 |
| ORA_IEX_STRATEGY_TASK | CreatedBy | 64 | 256 |
| ORA_IEX_STRATEGY_TASK | Description | 255 | 1020 |
| ORA_IEX_STRATEGY_TASK | EnabledFlag | 15 | 60 |
| ORA_IEX_STRATEGY_TASK | EscalateYn | 6 | 24 |
| ORA_IEX_STRATEGY_TASK | ExecutionTimeUom | 60 | 240 |
| ORA_IEX_STRATEGY_TASK | FulfilTempName | 240 | 960 |
| ORA_IEX_STRATEGY_TASK | LastUpdatedBy | 64 | 256 |
| ORA_IEX_STRATEGY_TASK | Name | 240 | 960 |
| ORA_IEX_STRATEGY_TASK | NotifyYn | 3 | 12 |
| ORA_IEX_STRATEGY_TASK | OptionWaitTimeUom | 60 | 240 |
| ORA_IEX_STRATEGY_TASK | OptionalYn | 5 | 20 |
| ORA_IEX_STRATEGY_TASK | PriorityType | 30 | 120 |
| ORA_IEX_STRATEGY_TASK | SameResourceYn | 6 | 24 |
| ORA_IEX_STRATEGY_TASK | ScheduleUom | 60 | 240 |
| ORA_IEX_STRATEGY_TASK | TemplateName | 240 | 960 |
| ORA_IEX_STRATEGY_TASK | WorkType | 30 | 120 |
| ORA_IEX_STRATEGY_TASK | WorkflowItemType | 60 | 240 |
| ORA_IEX_STRATEGY_TASK | TrxLevelFlag | 1 | 4 |
| ORA_IEX_STRATEGY_TASK | ExecutionConditionCode | 30 | 120 |
| ORA_IEX_STRATEGY_TASK | ExecutionConditionOperator | 30 | 120 |
| ORA_IEX_STRATEGY_TASK_TRANSLATION | CreatedBy | 64 | 256 |
| ORA_IEX_STRATEGY_TASK_TRANSLATION | Description | 255 | 1020 |
| ORA_IEX_STRATEGY_TASK_TRANSLATION | Language | 4 | 16 |
| ORA_IEX_STRATEGY_TASK_TRANSLATION | LastUpdatedBy | 64 | 256 |
| ORA_IEX_STRATEGY_TASK_TRANSLATION | Name | 240 | 960 |
| ORA_IEX_STRATEGY_TASK_TRANSLATION | SourceLang | 4 | 16 |

Enforce these character ceilings before candidate creation. Existing value domains, key/audit protection, requiredness, mutability, target lookup evidence and defaults remain unchanged. A string passing length validation is not automatically a valid lookup value or a supported field mutation. Root Name and Description map to the translation table through the VL. No byte multiplier is used as permission to accept additional characters. Sources: SRC-CODE-TABLE-LENGTHS-20261029, SRC-USER-DB-CHAR-SEMANTICS-20261029.

## Optional create fields for 11.13.27.01.0

The four mandatory inputs remain Name, WorkType, CategoryType and EnabledFlag. The root create contract additionally accepts explicit PreExecutionWait, PostExecutionWait, ExecutionTimeUom, ScheduleUom, OptionWaitTime, OptionWaitTimeUom, ClosureTimeLimit, ClosureTimeUom and TemplateName for baseline release `11.13.27.01.0`. Source-backed preparation is supported, and a controlled import verified these explicit persisted values: PreExecutionWait=1; ExecutionTimeUom=DAY; PostExecutionWait=2; ScheduleUom=DAY; OptionWaitTime=3; OptionWaitTimeUom=DAY; ClosureTimeLimit=4; ClosureTimeUom=DAY; TemplateName=Soft Dunning Letter. Source: SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105. Controlled persisted-state observation for explicit inputs on CPTCXCSQY-PKCE release 11.13.27.01.0, WorkType AUTOMATIC, CategoryType EMAIL and EnabledFlag Y. No generalized default, blank/omission rule, optional/escalation activation, other lookup value, additional mutable field or different-release qualification is inferred. The migration VO maps each attribute to the persistent StrategyWorkItemEO field; the task import hook consumes that VO. Source: SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-CODE-IMPORT. Existing field types, nonnegative waits, transaction-condition constraints and string limits apply. No import defaults are introduced; omit unspecified optional values and reject explicit blanks.

Every supplied unit needs its existing exact target lookup receipt. TemplateName is the existing BI Publisher report/template reference and requires reviewed target evidence including reportContext. No report path, numeric template ID or correspondence mechanism may be invented. FulfilTempId and FulfilTempName remain outside the create allowlist; do not treat them as aliases for TemplateName. Unknown correspondence mappings require clarification before a candidate. The update allowlist remains non-empty Description only, with its existing separately governed unresolved-update policy.

A controlled import and fresh export verified the documented explicit create values and preservation (SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105). This is a scoped persisted observation, not completion of the full E2E campaign or merge audit. Downstream Strategies/Assignments still require a fresh exact-task export proving their actual prerequisites after an approved successful import. Test-only execution and retention policies remain in developer noship/campaign evidence, not implementor business rules.

## Correspondence binding decision

For the reviewed correspondence selection, use the exact target `TemplateName` with its existing `resolve_strategy_task_template_name` receipt and non-empty reportContext. Source chain: StrategySetupConfigSearch.jsff binds the automatic-task correspondence control to bindings.TemplateName.inputValue; StrategyWorkItemVO.xml LOV_TemplateName uses DunningTemplateVA and returns TemplateName, deriving display-only TaskTemplateName; the migration VO maps TemplateName to the persistent EO TEMPLATE_NAME attribute. The reviewed correspondence selection has no FulfilTempId/FulfilTempName/XdoTemplateId return mapping. These fields are not prerequisites for this path. Do not ask for them, generate their IDs or make their unqualified independent-write contracts block a valid TemplateName design. An explicitly requested FulfilTemp* mutation still requires separate evidence and clarification; never silently substitute or discard it. TaskTemplateName is a UI display value, not an import field.

ScheduleUom is also an explicit optional create field for 11.13.27.01.0, mapped by the migration VO to persistent SCHEDULE_UOM and exposed beside the strategy waits in the reviewed UI. Require its existing exact target lookup receipt. Do not infer or default either wait UOM from the other.

This corrects correspondence input mapping and prerequisite routing. The documented TemplateName value persisted in a controlled 11.13.27.01.0 create (SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105); source or synthetic tests alone do not establish other service behavior. Independent FulfilTemp* writes, unspecified values and other releases remain separately unqualified.
