# Manage Collections Strategies reference resolution

## Value-specific current-source binding

For every selected ordinary/segment/all-others task link and ordinary transaction
segment, supply `resolvedScope.strategyReferenceVerification` in the design:

- `schemaVersion`: `collections-strategy-references-v1`.
- `environment`: exact `ProcessEnv` from the current Strategies baseline.
- `baselineSha256`: SHA-256 of that exact current-data baseline ZIP.
- `sources`: applicable `task`, `set`, and `transaction` receipts. Each contains
  runtime-input `path`, exact ZIP `sha256`, `outcome=success`, `authorized=true`,
  `complete=true` and `coverage=all-visible-task-rows` from the selected export
  workflow. Do not put machine paths or operational source receipts in this skill.

The task source is the native Strategy Tasks export and
`ORA_IEX_STRATEGY_TASK.csv`. The set source is the native Reference Data Sets
export and `FND_APP_REFERENCE_DATA_SET.csv`. The transaction source is the native
Transaction Types export and `AR_TRANSACTION_TYPE.csv`. Check their embedded
task identity, successful status, same baseline environment and release, exact
CSV contract and immutable hash before resolving selected values. Exact Name is
the reusable task key. Exact transaction Name plus SetCode is required; resolve
that SetCode independently. Do not mutate the source definitions.

Local code reads the real source rows rather than trusting a per-value success
label. Source authorization and complete visibility are workflow attestations;
an export ZIP does not authenticate its producer or prove unrestricted tenant
access. A filtered, unauthorized or incomplete collection cannot establish
absence. Do not mark its receipt complete. Remote changes after collection are
not detected by a local hash: refresh affected sources through the selected
workflow before a new live candidate or after material changes. Changing the
baseline requires rebinding and reviewing the sources; do not mechanically
replace hashes to pass the guard.

The ordinary transaction LOV is `IexTransactionTypeVVO`: TYPE=INV and
NVL(STATUS,'A')='A'. The import resolver does not itself prove those eligibility
conditions. A missing transaction in the selected set is distinct from a name
found only in another set. The explicit all-others entity remains separate;
it does not require a guessed transaction or set row. No rule here invents
additional task-active/date predicates not established by its owning contract.

Group categories PREDELINQUENT and CURRENT additionally require a `features`
entry for ORA_STRATEGY_ASSIGNMENT_MATRIX or IEX_EXTERNAL_STR_TASK_INT,
respectively: `enabled=true`, exact `environment`, `baselineSha256` and a
nonblank `sourceReference` from its supported target workflow. This is assisted
feature evidence, not an implemented live feature reader or proof from code.
If the route/evidence is unavailable, keep that category blocked. DELINQUENT
does not require either feature. Do not use feature attestations as master-list
membership evidence.

Sources: StrategyTemplateGroupServiceAMImpl importData; IEXStrategyTemplateGroupsVO,
CollLookupVO.StrategyLevelCriteria, StryGroupCategoryTypeVO, IexTransactionTypeVVO
and IexLookupTypeSD. The reference member/header identities were verified in
same-task native exports. Source-backed domain checks are distinct from a native
FSM diagnostic and from live product qualification.

These are source-proven import mechanisms, not independent API calls. No supported public GET is declared here. Optional public-preflight unavailability is distinct from a successful zero/multiple-match result. Existing target references may be corroborated from a fresh same-task export; other prerequisite evidence must come through its selected workflow. A missing or ambiguous verified value is a data issue. Absence from a Strategies export is not proof that a reusable task definition does not exist: unreferenced definitions need not appear there. Confirm absence only through complete, current, appropriately scoped evidence from the owning Manage Collections Strategy Tasks workflow; incomplete or unauthorized evidence remains unverified.

## Local Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_strategy_task | Work-item link selected | Exact reusable task Name | Data Loader import -> StrategyTemplateGroupServiceAMImpl.importData -> StrategyWorkItemVO AltKey(Name); no separate preflight endpoint | WorkItemTempId; segment branches also WorkItemTempId1 | MigratorHelper.findByAltKey returns first row or null; no explicit helper ambiguity rejection | Map resolved task ID into internal link FK; do not mutate the task definition | No match leaves XML FK untouched. Reject proven missing/ambiguous prerequisites before submission; do not assume a guaranteed native diagnostic or fabricate an ID. |
| resolve_reference_data_set | Transaction-type segment selected | Exact SetCode | Data Loader import -> SetIdSetPVO over FND_SETID_SETS_VL -> SetIdSetCodeKey -> SetCodeAltKey(SetCode) | SetId | Exact named alternate key; helper returns first row or null | SetId for transaction lookup; do not treat set code as BU assignment | No match writes sentinel -99. Reject proven missing/ambiguous set; sentinel is not an approved business value. |
| resolve_transaction_type | Transaction-type segment selected | Exact TrxName plus resolved SetId from SetCode | Data Loader import -> IexStrategyTrxTypeVO -> TransactionTypePEO AltKey(Name,SetId) over RA_CUST_TRX_TYPES_ALL | CustTrxTypeSeqId | Exact transaction name/set key; helper returns first row or null | StrategySegmentValue from CustTrxTypeSeqId; explicit ORA_ALL_OTHERS uses its separate branch | No match can write -99; native rejection is not guaranteed. Require fresh read-back, including row visibility, before claiming success. Do not silently choose an ambiguous transaction. |

## Choice evidence

The service fields for yes/no, strategy level and category are direct scalars; their reviewed service VOs do not declare the corresponding UI LOV bindings. UI/seed choices remain domain evidence, not a claimed native enum validator or mandatory live resolver. The input/design owners use explicitly selected codes. No generic FND endpoint is inferred from the IEX_LOOKUPS_V mapping.

## Source and execution boundary

Source contracts: exact-task FSM metadata/template, task import AM/VO/EO, declared view links, migration helper and ADF XML/entity lifecycle. Source-level support is distinct from a successful live import. Run Book and the selected Data Loader own processing, approval and writes. These rules do not create a separate execution route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STRATEGY_RESOLVE_REFERENCES | step | 20 | reference_lookup | pass->STRATEGY_CHECK_DEPENDENCIES;missing->STRATEGY_RETURN_ISSUES;failed->STRATEGY_RETURN_ISSUES | STRATEGY_VALIDATE_INPUT | stop | When this task is selected |
