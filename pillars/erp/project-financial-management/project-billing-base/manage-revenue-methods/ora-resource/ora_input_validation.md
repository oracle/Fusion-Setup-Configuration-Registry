# Manage Revenue Methods — Input Validation

Business fields and rules apply only to this task. Supplied input is an intent, not proof of current target reference validity.

## Required Groups

The create profile covers one or more new custom methods: RATE_BASED, AMOUNT_BASED, AS_INCURRED and AS_BILLED in either mode; PERCENT_COMPLETE and PERCENT_SPENT in Extension Based with their matching required active revenue child. Validate each parent/child and complete current target absence. Existing custom ordinary Process Configurator assignments additionally support event-only updates through event_updates, using complete current state and eligible new events. Every unrelated parent/child/language value and assignment key must be preserved. Other existing-state mutation and explicit translation maintenance remain EXEC_UNSUPPORTED. Create and update packages are separate; never omit unresolved rows or reframe an update as create. Local preparation is implemented by scripts/validate_assignments.py; see ora_assignment_preparation.md for the whole-task boundaries.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| User assignment choice | assignment_choice = NONE, BILLING_EXTENSION or PROCESS_CONFIGURATOR, captured per method; selected identities/details | Stop with MISSING_INPUT and prompt the user | Retain explicit prior user input; never infer choice from missing children, native defaults or available references. NONE for percentage means no extra optional assignment beyond its required child | Every create |  |
| User calculation level | CalculationLevelCode = PROJECT_CONTRACT_LINKAGE (Associated Project) or LINE (Line Level) | NONE: default omitted value to Associated Project; selected billing extension/configurator: prompt with both choices | Retain prior input; reject explicit blank/invalid; preserve existing level during event-only updates | Creation after explicit assignment choice; no create defaults on update |  |
| Task context | Exact task PJB_MANAGE_REVENUE_METHODS, selected target and retained create/update intent | Stop with MISSING_INPUT | Use the owning project/runbook workflow; no inferred target | Every request |  |
| Method identity | BillMethodFlag R and exact nonblank BillMethodName | Stop with MISSING_INPUT | Ask for the missing business name; do not rename or case-fold | Every included parent |  |
| Classification | BillTypeClassCode | Stop with MISSING_INPUT | Choose one of the six reviewed revenue classifications | Create; preserve on unchanged-classification update |  |
| Assignment type | MethodCfgType explicit after documented default selection | Stop before native package handoff | Use the reviewed new-native default only for a new record; never carry a value across parents | Every native parent |  |
| Baseline and readback | Current complete target evidence covering inactive R parents, every assignment and all language rows | Hold automatic writes with VERIFY_UNAVAILABLE | Qualify the declared reader; a template or active-only LOV is insufficient | Create uniqueness; every update; no-op; post-submit verification | find_revenue_method_state |
| Event-only update | Exact R/name, existing Process Configurator Revenue/Name child key and new EventTypeName; qualified custom origin and full native state | Stop with missing input or incomplete evidence; no create fallback | Validate the new event and construct from a deep copy of complete current state; change only EventTypeName and derived transient EventAdjustFlag | Existing ordinary PROCESS_CONFIG_BASED method, at either calculation level | find_revenue_event |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Revenue name uniqueness | Exact R plus Name must be unique. A same-name I method is separate; case/locale collision behavior is a target test. PJB_REVENUE_METHOD_NAME: A revenue method with this name already exists. Enter a unique name. | Every supplied applicable field |  |
| Classification | Must resolve to a revenue-enabled classification; all six delivered classifications above are enabled for revenue. PJB_BILL_TYPE_CLASS: The billing classification doesn't exist. You must enter a valid bill type classification code. | Every supplied applicable field |  |
| Both rate sources | RATE_BASED rejects either missing labor or missing nonlabor, even though the displayed sentence says “either”. PJB_BILL_RATE_TYPE_REQD: You must enter either a labor or nonlabor rate type because the bill type classification is rate based. | Every supplied applicable field |  |
| Labor schedule | Supplied labor code must satisfy the task’s labor schedule lookup and intercompany selection. PJB_LABOR_RATE_TYPE: You must provide a valid labor rate schedule. | Every supplied applicable field |  |
| Percentage assignment type | Percent Complete/Spent cannot be Process Configurator Based; classification change forces Extension Based. Oracle invalid-attribute message names Method Assignment Type; do not invent a percentage-specific error code. | Every supplied applicable field |  |
| Calculation Level | On create, default omitted level to Associated Project for NONE; ask when an optional extension/configurator is selected. Validate supplied LINE/PROJECT_CONTRACT_LINKAGE. Process Configurator Based requires non-null level. On event-only update preserve stored value. | Every supplied applicable field |  |
| Extension identity | Assignment must resolve its existing eligible billing extension; do not replace an unresolved name with a null or first arbitrary ID. PJB_BILL_ASSGN_EXTN_ID: You must enter a valid billing extension ID. | Every supplied applicable field |  |
| Extension duplication | Assignment alternate identity contains method, extension and configurator. Extension Based duplicate validation applies to the extension assignment. PJB_BILL_EXTN_UNIQUE: This billing extension is already assigned to the invoice method. | Every supplied applicable field |  |
| Configurator duplication | Same method/extension/configurator combination cannot be duplicated. PJB_CONFIG_ASSMT_UNIQUE: The selected process configurator is already assigned to the billing method. | Every supplied applicable field |  |
| Active predefined extension count | Extension Based rejects two or more active assignments whose extensions are predefined. This is not a universal one-child limit, nor the percentage completeness test. PJB_MULTIPLE_ASN_INVLD: You can't assign more than one billing extension to this invoice or revenue method. | Every supplied applicable field |  |
| Maximum configurators | Up to ten assignments per method/type. The count has no active-only exception; the eleventh is rejected. PJB_MAX_CONFIG_ASSMT: You can make 10 process configurator assignments for a billing method. | Every supplied applicable field |  |
| Processing order value | Required positive integer for Process Configurator Based; reject 0, negatives and fractions. PJB_NO_ZERO_POSITIVE: You must enter a positive integer value that's more than 0 for the processing order. | Every supplied applicable field |  |
| Processing order collision | Must be unique for one method and process-configurator assignment type. PJB_PRO_ORDER_UNIQ: You must enter a unique value for the processing order of a process configurator. | Every supplied applicable field |  |
| Extension Based field compatibility | Configurator and transaction type null; order null; transaction null or BILLING_EVENT. PJB_BM_ATTR_NOREQ: You must leave the {ATTRIBUTE_NAME} attribute blank. Other incompatible values use Oracle invalid-attribute validation. | Every supplied applicable field |  |
| Process Configurator Based fields | Configurator, transaction, transaction type and order required; status Y; backing extension must be Process Configurator Revenue. Oracle required/invalid-attribute message names the affected attribute. Do not silently replace an explicitly wrong extension. | Every supplied applicable field |  |
| Percentage child combination | The combination validator accepts either invoice or revenue extension name in the matching Percent Complete/Spent pair; ordinary four classifications reject percentage children. Separate extension existence validation uses the parent calling process and active-date reference. Do not mistake the broad name-pair check for complete revenue eligibility. PJB_INVLD_METHOD_EXT_COMB: You can only assign a percent spent or percent complete billing extension to a percent spent or percent complete invoice or revenue method. | Every supplied applicable field |  |
| Nonadjustable event | When adjustment flag is available: PROCESS_CONFIG_BASED + BILLING_EVENT + adjustment Y fails. PJB_CFG_EVT_TYPE_NON_ADJ: Provide a value for event type that doesn't allow adjustments, since automatic events created by a process configurator can't be adjusted. | Every supplied applicable field |  |
| Percentage assignment inactivation | Changing Y to N for any of the four named Percent Complete/Spent Invoice/Revenue extensions is blocked. The setter is not limited to application-delivered parent rows. PJB_BILL_ASGN_EXTN_INACT: You can't update this billing extension because it's assigned to an invoice or revenue method created by the application. | Every supplied applicable field |  |
| Translation values | Language, source language and translated name required; lengths 4/4/30 and description 240. Main Name advertises 50; do not truncate to reconcile. Native required/precision diagnostic identifies the field. Proposed initial 30-character cap is a testing safeguard, not a new universal Oracle limit. | Every supplied applicable field |  |
| Processing-order representation | Canonical positive digit sequence, with a nonzero first digit. Numeric conversion may normalize lexical input before validation; exact 1.0/leading-zero/scientific forms are not promised across routes. PJB_NO_ZERO_POSITIVE is the actual positive-order diagnostic. Proposed FSCR preflight asks for canonical positive integer digits and discloses any normalization; it is not an invented Oracle error. | Every supplied applicable field |  |
| Identity scope | Revenue discriminator must be R in parent and qualified child parent keys; never alter same-name I methods | Every record |  |
| Field presence | Record omitted, empty and explicit values separately. Omission is not permission to clear or delete. Clearing is held | Every request |  |
| Rate codes | BILL_RATE, BURDEN, COST or TRANSFER_PRICE; require both labor and nonlabor for RATE_BASED. TRANSFER_PRICE requires IntercompanyMethod Y | Rate Based |  |
| Parent text limits | BillMethodName parent limit 50 and translation name 30; proposed automated boundary is 30 until precision qualification. Description at most 240 | Every supplied name/description |  |
| Native surface | Use only the inspected native headers. TransactionDesc, source IDs, audit/concurrency and application-only markers are not extra writable input fields | Native package |  |
| Assignment text limits | BillingExtensionName 30; configurator Name and EventTypeName 240; TransactionCode and stored transaction type 30; Language/SourceLang 4 | Applicable supplied fields |  |
| Bulk | Keep explicit type and exact composite identity per parent; reject duplicate requested parents/children/languages and consolidate independent errors. Do not assume whole-batch atomicity | Multiple rows |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Reference read fails or is incomplete | Not assessed for dependent eligibility | Report one implementation-owned lookup cause; preserve customer values |  |
| Exact complete lookup returns zero or several identities | Not found or ambiguous | Do not select the first match or create another task object |  |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.RM.INPUT | step | 10 | validate_input | valid->PJB.RM.REFERENCES;issues->PJB.RM.ERROR | none | stop | Validate supported operation intent and supplied business fields; preserve presence information |
