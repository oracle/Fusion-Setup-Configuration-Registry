# Transaction Account Definitions Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Application and owner/context | Resolve definition identity; use DEFAULT accounting context and owner C for a new custom TAD; preserve existing identity on maintenance |
| 2 | Existing definition and relevant usage | Obtain exact parent, status and required ledger/rule compatibility evidence |
| 3 | COA, account types and rules | Resolve each applicable dependency and rule source eligibility before assignment design checks |
| 4 | FSM mapping | Verify portable target references against the current FSM package; no separate TAD activation/compiler prerequisite |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TAD_APP | Owning and rule applications | Yes | All operations requiring application identity | Lookup | Target subledger application LOV through the verified short-name contract | resolve_tad_application | Definition and rule application can differ | Supply each application short name; compare any supplied name/ID with its canonical result | ApplicationId, SegmentRuleApplId and portable application short names |
| TAD_PARENT | Existing definition and details | Conditional | Duplicate detection, existing-target mutation or saved-state check | Verify | Target definition collection and returned item links | find_tad_definition | Composite identity and assignment slots must be exact | Disambiguate every conflicting identifier | Exact parent/detail identities, links and current state |
| TAD_UPDATE_BASELINE | Complete existing definition baseline | Conditional | Description update, replacement of a rule on an existing slot, or qualified COA update | Verify | Current-target populated native FSM export from the declared task-level export workflow and exact saved definition readback | find_tad_definition | Scope and ownership determine which rows the update may carry | Capture the selected parent's complete detail and translation baseline before native update validation | Exact parent, owned row inventory and target/task-specific archive evidence |
| TAD_COA | COA identity | Conditional | COA-specific definition, individual segment assignment or COA change | Lookup | Target chart-of-accounts LOV | resolve_tad_coa | Numeric source IDs are not portable | Resolve the portable COA code to the target structure-instance number; do not substitute its internal structure-instance ID | Canonical COA identity and portable structure-instance code |
| TAD_SEGMENT | Individual output slot context | Conditional | Individual segment assignment only | Verify | Target COA metadata and complete Accounting Flexfield segment-label collection through the declared lookup | resolve_tad_segment_context | Generic qualifiers and physical COA slots have different stored identities | Resolve a generic label code without COA; with COA resolve its physical slot, labels and assigned value set | Canonical slot/qualifier/value-set evidence |
| TAD_TYPE | Enabled account type | Conditional | Every detail or requested assignment coverage check | Verify | Target transaction-account-type LOV in the resolved definition application | resolve_tad_account_type | Type belongs to the definition application | Resolve exact enabled types and complete requested inventory | Canonical type and coverage evidence |
| TAD_RULE | Referenced account rule | Conditional | Detail create/replacement and FSM import | Verify | Target account-rule collection and its returned detail navigation | resolve_tad_account_rule | Rule must be enabled, detailed and output-compatible | Resolve rule application, owner and code together; apply DEFAULT context and every required eligibility check | Rule tuple, details, output mode and COA evidence |
| TAD_SOURCES | Rule source compatibility | Conditional | Assignment changes and migration preflight | Verify | Complete target transaction-account-source inventory plus canonical condition-source receipts from the declared lookups | verify_tad_rule_source_eligibility | A readable rule or source inventory alone does not establish complete type-specific eligibility | For ordinary-source rules verify every direct/input tuple and both condition operands. Unsupported value/dependency branches remain blocked until their own runtime contract is available | Per-detail direct/input/condition membership receipts and complete inventory evidence |
| TAD_CONSTANT | Existing segment constant | Conditional | Selected mode-S rule contains a constant detail | Verify | Assigned segment value set and exact active member from the declared lookup | verify_tad_segment_constant | Constant details use member eligibility rather than an invented direct-source tuple | Verify the constant's exact assigned value set and member; check any condition sources separately | Segment value-set and active constant-member receipt |
| TAD_LEDGERS | Assigned ledger usage | Conditional | Qualified blank-to-populated COA update | Verify | Complete application-scoped native Accounting Options FSM baseline and canonical ledger COA receipts | resolve_tad_ledger_usage | Ledger usage determines eligibility for the qualified COA update | Use the owning Accounting Options FSM workflow; not required for a new TAD create | Complete ledger usage and COA evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All applicable identity, eligibility and completeness evidence is established | Only workflow-selected read-only verification; no incidental dependency creation |
| Blocked | Required authority, endpoint, scope, identity or compatibility evidence is missing or conflicting | Stop affected preparation; do not fabricate a dependency or technical value |
| Not Applicable | The selected operation does not require that dependency | Skip that dependency; do not remove it from the authored contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAD.CHECK_DEPENDENCIES | decision | 40 | resolve_dependency | satisfied->TAD.ENFORCE_DESIGN;blocked->TAD.HANDLE_ISSUES | TAD.RESOLVE_REFERENCES | stop | Evaluate applicable dependencies using their declared resolvers; no dependency creation or cross-task execution |
