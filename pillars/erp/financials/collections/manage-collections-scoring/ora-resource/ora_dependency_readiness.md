# Scoring dependency readiness



## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Same-task baseline/template | Acquire fresh exact-task evidence through shared.setup-export.task-level-export and bind environment/release/schema; no cross-task import order is specified. |
| 2 | Requested parent/component references | Resolve exact requested identities and eligibility; preserve unrelated hierarchy and values. |
| 3 | Field and execution readiness | Retain every unresolved prerequisite as a blocker for affected execution; no prerequisite creation is inferred. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SCORING.DEP.01 | Exact parent aggregate linkage | Conditional | Requested operation uses the applicable fields | Verify | Fresh validated same-environment exact-task export snapshot; explicit user setup authority SRC-USER-SCORING-SNAPSHOT-AUTHORITY-20261119 | resolve_scoring_parent | CSV parent-key construction is traced: qualified headers plus alternate attributes form raw concatenated string keys; exact serialized component weight must agree across parent and descendant CSVs. Missing parent mapping and duplicate parent-key messages are in actual converter. EO matching then uses ScoreId+ScoreCompTypeId, excluding weight. Live preservation/collision/error cases remain unqualified. | Resolve the exact source-backed dependency without guessing or creating another setup task | Exact transported identity and preserved parent links from resolve_scoring_parent |
| SCORING.DEP.02 | Existing Collections scoring component | Conditional | Requested operation uses the applicable fields | Verify | Fresh validated same-environment exact-task export snapshot; explicit user setup authority SRC-USER-SCORING-SNAPSHOT-AUTHORITY-20261119 | resolve_scoring_component | Exact name resolver mechanism is established. Its service VO lacks explicit UI level/active/metric filters; UI selection differs. Consumer eligibility requires active definition, enabled component/formula and effective dates. VL language behavior, current target values and stable downstream no-match failure evidence remain unverified. | Resolve the exact source-backed dependency without guessing or creating another setup task | Exact canonical exported component name and definition attributes from resolve_scoring_component |
| SCORING.DEP.03 | Scoring formula type and flags | Conditional | Requested operation uses the applicable fields | Verify | Explicitly authorized local reference snapshot for the selected environment; preserve source identity and observation scope, refresh before import | resolve_scoring_choices | Root EnabledFlag/WeightRequired have source-backed fixed IEX_YES_NO Y/N value contracts. JtfObjectCode uses IEX_OBJECT_CODES with U customization metadata and seeded PARTY/IEX_ACCOUNT/IEX_BILLTO/IEX_INVOICES examples. OutOfRangeRule and other flags lack complete domain/import enforcement evidence; no exhaustive target domain inferred. | Resolve the exact source-backed dependency without guessing or creating another setup task | Exact canonical recorded code plus language/application/set and effective-date evidence |
| SCORING.DEP.04 | Scoring segment view and identifier | Conditional | Requested operation uses the applicable fields | Verify | Explicitly authorized local reference snapshot for the selected environment; preserve source identity and observation scope, refresh before import | resolve_scoring_filter | UI filter EntityName uses IEX_F% ALL_VIEWS metadata excluding four explicit names; column accessor binds EntityName to upper(:bViewName) in ALL_TAB_COLUMNS. Current-target existence, owner ambiguity, object type/name mapping and authoritative import failure semantics remain open. UI helper now establishes level-specific filter view/key defaults, while production buildUniverse selects filter by ObjectId+IEXSCORE and builds the object universe. This UI helper is absent from reviewed FSM importer, so no import default is claimed; consumer lookup does not predicate ActiveFlag. | Resolve the exact source-backed dependency without guessing or creating another setup task | Verified exact EntityName/SelectColumn pair; owner/type retained as evidence only |
| SCORING.DEP.05 | Component-dependent parameter definition | Conditional | A request creates or changes component parameter business values | Blocked | Component-specific consumer/code/value contract is not qualified; do not attempt an invented lookup |  | Complete parameter EO has Code+ScoreComponentId alternate key and scalar Code/Value/Description/ActiveFlag declarations, without a list/domain validator. Focused IEX PL/SQL table-reference query returned 0. Main scoring get1Score consumes definition SQL plus object ID rather than querying this parameter table in the inspected path. Component-specific parameter semantics are not established; no arbitrary parameter/code domain or universal optionality claimed. | Hold affected parameter-bearing requests until authoritative consumer rules are supplied. No-parameter requests continue through all other gates; unchanged baseline parameter rows remain preserved. | None while unqualified; report the missing component-specific contract |
| SCORING.DEP.06 | Transaction formula delinquency status | Conditional | Requested operation uses the applicable fields | Verify | Explicitly authorized local reference snapshot for the selected environment; preserve source identity and observation scope, refresh before import | resolve_scoring_status | UI DelStatus stores LookupCode and displays Meaning from IEX_DELINQUENCY_STATUS via active/date-filtered CollLookupVO. Seed type U has seven shipped examples; current target/custom values, language/set semantics, exact import validation and ambiguity behavior are unverified. | Resolve the exact source-backed dependency without guessing or creating another setup task | Exact canonical recorded code plus language/application/set and effective-date evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Verify | Existing reference needs validation | Read-only lookup only when its exact contract is complete; no automatic prerequisite create. |
| Blocked | Required contract or target value remains TBD | No package handoff for affected operation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCORING.DEPENDENCIES | step | 30 | resolve_dependency | success->SCORING.DEFAULTS;failure->SCORING.RETURN_ISSUES | SCORING.REFERENCES | stop | Requested create or update within this exact task |
