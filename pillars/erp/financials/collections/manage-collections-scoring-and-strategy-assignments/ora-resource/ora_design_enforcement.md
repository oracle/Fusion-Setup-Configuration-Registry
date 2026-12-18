# Manage Collections Scoring and Strategy Assignments

Evidence: refreshed PT source label FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261102.1801.S; deliverable 26.10. Target export observed 27A; deployed compatibility remains unverified. SRC-ADE-REFRESH-VERIFIED and SRC-DEVELOPER-HELPER-CONFIRMATION establish source applicability and trusted framework results; helper internals were not independently reviewed.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::BusinessLevelCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EnabledFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EndDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqDays, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::ScoreName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::StartDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::StrategyAssignMatrixName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::AttributeCategory, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute4, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute5, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute6, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute7, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute8, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute9, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute10, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute11, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute12, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute13, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute14, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute15 -->
<!-- fscr-update-fields: ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::BusinessLevelCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EnabledFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EndDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqDays, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::ScoreName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::StartDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::AttributeCategory, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute4, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute5, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute6, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute7, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute8, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute9, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute10, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute11, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute12, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute13, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute14, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute15 -->

## Task Nodes

|Rule ID|Node Type|Sequence|Action Type|Transitions|Prerequisites|On Failure|Applies When|
|---|---|---|---|---|---|---|---|
| ASSIGN-DESIGN | step | 50 | design_enforcement | success->ASSIGN-GATE | none | stop | Every requested create or update |

## Enforcement Order

|Sequence|Step|What Must Happen|
|---|---|---|
| 1 | Identity | Separate create from update by exact natural key; preserve unrelated baseline fields |
| 2 | References and conditional fields | Verify source-backed rules and target eligibility; stop affected unresolved branches |
| 3 | Preview | Disclose evidence gaps and obtain separate confirmation and candidate-specific approval |

## Design Rules

Apply the task-owned `references/assignment-ui-parity-contract.md` before
candidate generation and independently during candidate validation. Compare
the effective complete batch against preserved baseline rows, not only names.
Keep the literal inspected UI date predicate visible; do not silently replace
its finite-date OR with AND. Require explicit target calendar context for a
changed nonblank EndDate. Do not retry an unknown import or derive a reverse
update from an unverified/drifted selected row.

|Applies When|Severity|Required Lookup|Blocking Condition|Recommendation|Fix Allowed?|
|---|---|---|---|---|---|
| Any amount supplied | Error |  | Low/high amounts must be >0; amount and corresponding group must be paired; when both amounts exist high must exceed low | Request corrected intent; never silently alter thresholds | No |
| Create or supplied reference | Error | assignment_reference_scope | Missing required portable create names, unverified BU/reference, explicit blank/sentinel intent or missing exact operation/value/target/baseline/context proof | Collect exact references and reviewed owner evidence; do not invent defaults or a new execution route | No automatic fix |
| Eligibility context changed | Blocking | assignment_reference_scope | Retained common/group/currency references have no renewed proof for the effective row | Requalify affected retained references using current evidence and the exact supported predicates; preserve unrelated unchanged-context updates | No automatic fix |
| StartDate and EndDate supplied | Error |  | StartDate later than EndDate | Correct date order; UI past-end-date restriction is not an established FSM restriction | No |
| PredelinqFlag Y | Error |  | BU absent or -1; missing/nonpositive predelinquent amount or days; missing predelinquent group | Provide valid existing BU and predelinquent values; days use decimal source type, no invented integer restriction | No |
| Supplied DFF intent | Blocking | assignment_dff_context | Missing exact operation-scoped context/column evidence; unknown effective context, ambiguous segment or unverified clear intent | Preserve omitted values; recheck retained segments on context changes. Separate mapping from other deployed eligibility; retain the exact informed update-validation route for unresolved evidence | No automatic fix |
| Sentinel or blank references | Blocking |  | Import transport for synthetic UI -1 identities unverified | Obtain proven import mapping before candidate generation | No |
| Duplicate assignment eligibility | Review |  | UI enabled-row duplicate predicate uses an unusual date OR; FSM hook does not call UI bean | Expose owner review and application validation requirement; do not invent general overlap or precedence semantics | No |
| Create or update | Error |  | Renaming natural key or physical deletion inferred from end-date/status | Keep key unchanged on update; deletion is not established | No |
| Reference eligibility | Blocking | assignment_strategy_group | Group category, business level, date/enabled or BU set eligibility unverified | Verify separately from import name resolution | No |
| Dependency assessment | Blocking |  | Applicable dependency result is MISSING or BLOCKED, or its prerequisite execution is incomplete or uncertain | Retain the parent request; return the owning-task handoff or evidence blocker before assignment preview or candidate preparation | No |
| Resumed assignment request | Blocking |  | Parent/environment context changed, prerequisite completion is unverified, or assignment/reference evidence is stale | Rerun input and affected dependency checks with fresh evidence; obtain the resumed assignment's normal design and exact-candidate approvals | No |
| Requested manual Profile Classes creation | Blocking until verified | assignment_profile_class | Manual setup is pending, only user-reported, uncertain, or lacks a fresh exact eligible profile match | Retain the parent assignment, guide the user through the owning FSM task and verify completion through the supported read/export route before resuming; do not require an automated Profile Classes package | No automatic creation |

## Design Lookup Requirements

|Resolver|When Required|Values Needed|Source File|
|---|---|---|---|
| assignment_profile_class | Profile supplied or affected eligibility context changed, including after manual creation | One exact eligible profile from a fresh supported read/export; bind the reviewed result through assignment_reference_scope | ora_reference_lookups.md |
| assignment_strategy_group | Group referenced | Confirmed category, level, enabled/date and BU set eligibility | ora_reference_lookups.md |
| assignment_dff_context | DFF intent supplied | Exact operation-scoped assignment DFF/environment/effective-context and physical-column evidence; remaining deployed rules disclosed separately | ora_reference_lookups.md |
| assignment_reference_scope | Reference supplied or eligibility context changed | Exact current baseline and per-field/value/operation/effective-context evidence with one eligible match in complete authorized scope | ora_reference_lookups.md |
