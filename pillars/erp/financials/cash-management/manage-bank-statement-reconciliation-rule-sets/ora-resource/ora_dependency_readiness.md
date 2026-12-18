# Reconciliation rule-set dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Parent rule set | An existing exact parent or an explicitly requested new header must be identified before a child can be attached |
| 2 | Existing matching/tolerance masters | Qualify exact selected-target names and known ambiguity before the candidate; inspect import-time errors and verify persisted references afterward. Do not create reference masters within this task |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CRS_MATCHING | Existing matching rule | Yes | Child carries MatchingRuleName | Verify | Customer-configured target matching master, addressed by MatchingRuleName through the import hook's matching VO and RuleNameAltKey; source: SRC-RULESET-AMIMPL, SRC-MATCH-RESOLVER-VO, SRC-MATCH-RESOLVER-EO | resolve_reconciliation_matching_rule | A child references an existing matching rule | Supply the exact intended reference and qualify it through the selected workflow | Portable input: MatchingRuleName. Only a successful source lookup supplies ReconMatchingRuleId in the import XML; never invent or request the numeric ID from the implementor |
| CRS_TOLERANCE | Existing tolerance rule | Conditional | Child carries nonempty ToleranceRuleName | Verify | Customer-configured target tolerance master, addressed by ToleranceRuleName through the import hook's tolerance VO and AltKey; source: SRC-RULESET-AMIMPL, SRC-TOLERANCE-RESOLVER-VO, SRC-TOLERANCE-RESOLVER-EO | resolve_reconciliation_tolerance_rule | Optional reference when supplied | Do not equate a blank export with update-clearing support | Portable input: nonempty ToleranceRuleName. Only a successful source lookup supplies ReconToleranceRuleId in the import XML; blank identity does not establish clearing support |

These rows define the source of reference values and the fields mapped by the reviewed import hook; they are not evidence that either dependency is satisfied in the selected environment. Keep Status=Verify. CRS.REFERENCES documents the source-confirmed FSM-import fallback and its null/first-row behavior; no standalone public preflight is available. Current target evidence, known ambiguity controls and persisted-state verification remain required. Never embed environment-specific rule names in this reusable skill or treat the hook's successful branch as proof that the branch will run successfully.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Blocked | Target reference evidence or lookup contract remains unresolved | No invented lookup or prerequisite creation |
| Satisfied | Exact target reference and operation evidence have been qualified in the selected workflow | Only the declared read-only lookup; creation remains a separate task |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.DEPENDENCIES | step | 30 | resolve_dependency | success->CRS.DEFAULTS;failure->CRS.ISSUES | CRS.REFERENCES | stop | create or update with related setup |
