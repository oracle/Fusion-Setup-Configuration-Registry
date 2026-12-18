# Manage Bank Accounts dependency readiness

Task: Manage Bank Accounts / CE_MANAGE_BANK_ACCOUNTS.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| scope | Existing bank/branch, account owner and primary ledger | Yes | Root create or scoped update | Verify | Fresh source-matched prerequisite evidence | verify_bank_account_references | Do not guess scope or transfer an account implicitly | Supply exact names and missing scope | Verified business scope |
| children | Existing BU, document format, method/category, transaction rule or grantee | Conditional | Requested child | Verify | Fresh source-matched prerequisite evidence | verify_bank_account_references | Eligibility differs by child | Resolve the specific missing child prerequisite | Exact child reference |
| accounting | Existing cash/accounting combination and physical COA mapping | Conditional | Accounting input | Verify | Qualified combination and COA evidence | verify_bank_account_references | GL import resolution can create combinations | Use an explicitly intended existing eligible combination | Canonical physical segment slots |
| flex | Deployed flexfield context and value-set contract | Conditional | Requested DFF field | Verify | Exact environment context and segment evidence | verify_bank_account_references | Unqualified additional contexts remain unresolved | Provide missing authoritative configuration evidence | Qualified physical attribute and value |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Fresh exact matching evidence proves eligibility | Read-only only through the active workflow |
| Missing or ambiguous | No match, multiple matches or material input unresolved | Ask a bounded follow-up; no candidate |
| Unavailable preflight | Supported read unavailable but exact FSM import resolution is source-proven | Record unavailable; preserve normal design/approval and import validation boundaries |
| New prerequisite required | A bank, branch, ledger, user or accounting prerequisite must be created | Route a separate explicitly scoped setup; never create here |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEBA.DEPENDENCIES | step | 20 | resolve_dependency | passed->CEBA.REFERENCES;issues->RETURN_ISSUES | CEBA.VALIDATE | stop | Applicable selected-task request |
