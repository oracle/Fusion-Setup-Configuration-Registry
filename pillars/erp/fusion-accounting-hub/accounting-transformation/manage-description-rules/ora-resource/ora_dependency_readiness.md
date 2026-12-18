# Manage Description Rules Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target contract | Verify REST level, operation, fields and selected Data Loader registration |
| 2 | Application and parent | Resolve application and exact rule; load child scope only when needed |
| 3 | References and impact | Resolve changed source/formula/segment/condition operands and assignment impact |
| 4 | Handoff | Return complete, operation-specific evidence to the authorized workflow |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| DR.DEP.CONTRACT | REST and loader contract | Yes | Before live preparation | Verify | Target metadata | resolve_task_contract | Prevents unsupported operations and child mapping | Complete target and Data Loader metadata | Operation, writable fields, keys and child mapping |
| DR.DEP.APP | Subledger application | Conditional | Named application or rule create | Verify | Target LOV | resolve_application | Requires actual business ApplicationId | Provide exact name, short name or ID | ApplicationId and names |
| DR.DEP.NAMING | New rule identity | Conditional | Root create with missing Name or code | Verify | Intent and target rule inventory | resolve_description_rule_create_naming | Final code is needed for source finder binds and loader artifact | Supply meaningful intent when both fields are omitted | Final Name and code with provenance and absence receipt |
| DR.DEP.RULE | Existing or absent rule | Conditional | Create existence check or existing-rule action | Verify | Target collection | find_description_rule | Avoids duplicate create and wrong parent | Resolve exact full-context identity | DescriptionRuleId, ownership and state |
| DR.DEP.PRIORITY | Priority and siblings | Conditional | Priority/detail mutation or complete verification | Verify | Parent child collection | find_description_priority | Ensures exact parent, order and Conditions | Select returned priority and complete siblings | DescriptionPrioId and sibling state |
| DR.DEP.DETAIL | Detail and siblings | Conditional | Detail mutation or complete verification | Verify | Priority child collection | find_description_detail | Ensures exact priority and concatenation order | Select returned detail and complete siblings | DescriptionDetailId and sibling state |
| DR.DEP.SOURCE | Source or formula | Conditional | New/changed source detail | Verify | Target source evidence | resolve_source_formula | REST setters alone do not establish eligibility | Select one exact eligible source | Full source tuple |
| DR.DEP.FORMULA | Formula definition diagnosis | Conditional | Explicit definition diagnosis or conflicting finder identity | Verify | Exact accountingFormulas definition | resolve_formula_definition | Description Rules source finder supplies assignment tuple | Diagnose formula only when needed | Definition reconciliation and disclosed backend check |
| DR.DEP.SEGMENT | Segment | Conditional | New or changed segment detail | Verify | Selected source flexfield identity and target segment labels | resolve_description_segment | Stores the label's technical code in the detail | Select one exact compatible segment | FlexfieldSegmentCode from SegmentLabelCode |
| DR.DEP.TYPE | Value type | Conditional | New/changed detail | Verify | Detail kind and target REST field metadata | resolve_description_value_type | Literal and source branches differ; secure generic lookup codes may be hidden | Select literal or source/formula | L or S in ValueTypeCode |
| DR.DEP.CONDITION | Condition operands | Conditional | New/changed nonempty Conditions | Verify | Target operand lookups | resolve_condition_sources_operators | Whole-expression replacement requires full validation | Supply resolvable expression | Conditions and operand evidence |
| DR.DEP.ASSIGN | Assignment or lock impact | Conditional | Disable, delete or assigned-rule change | Verify | Exact target state and available usage evidence | resolve_assignment_impact | Backend checks unexposed JERS usage and locks | Disclose impact before preview | Known state and backend-enforced limits |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Required exact evidence and target contract are complete | Use only selected read route; no implicit create |
| Missing | Required selection or object is absent | Stop; separate creation requires its own workflow |
| Ambiguous | Multiple matches or conflicting keys | Stop and clarify identity |
| Missing contract | Required lookup, registration, operation, privilege or mapping cannot be verified on the active target | Stop before preview or mutation |

Existing assigned but unlocked rules may allow edits, which can invalidate associated JERS. Root delete and disable can be blocked by assignments; seeded ownership is protected at every REST level. Preserve these as distinct outcomes.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DR.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | passed->DR.APPLY_DEFAULTS;blocked->DR.HANDLE_ERROR | DR.LOOKUP_REFERENCES | stop | After applicable exact lookups |
