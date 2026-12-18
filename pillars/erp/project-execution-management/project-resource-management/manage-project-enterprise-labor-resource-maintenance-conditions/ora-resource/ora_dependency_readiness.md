# Maintenance Condition Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->MCC.DEFAULTS;invalid->MCC.ISSUES | MCC.LOOKUPS | stop | Evaluate applicable implemented reference evidence |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Condition scope and native source | Confirm target, task, condition identity and affected native members |
| 2 | Implemented reference facts | Resolve the applicable currency, role, pool, job, department, BU and language selections |
| 3 | Native handoff | Preserve supplied native values and exact business intent; native import evaluates configuration and condition persistence |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MCC.CURRENCY | Bill/cost currencies | Conditional | Corresponding amount or currency supplied | Lookup | Common currency collection | resolve_condition_currency | Populated rates require their own currency | Supply rate currency when not derivable from approved intent | BillRateCurrencyCode and CostRateCurrencyCode |
| MCC.ROLE | Primary project role | Conditional | ProjectRoleName supplied | Lookup | Common project role collection | resolve_condition_role | Project role differs from enterprise security role | Select the intended role | Canonical ProjectRoleName |
| MCC.POOL | Resource pool | Conditional | Explicit Name supplied | Lookup | Common pool collection | resolve_condition_pool | Pool choice belongs to this condition's own source/default contract | Resolve the explicitly selected pool; do not manufacture a pool value for an omitted field | Canonical pool Name |
| MCC.JOB | Selected HCM job | Conditional | JobBasedFlag=Y or child job supplied | Lookup | Common jobs LOV and applicable current slice | resolve_condition_job | At least one job and correct parent association are needed for job-based selection | Select the intended job(s) and actual distinguishing business context | Child JobName and reference dates |
| MCC.DEPT | Department criterion | Conditional | Name1 supplied | Lookup | Common departments LOV | resolve_condition_department | Parent effective dates describe department reference slice | Supply intended organization/department | Name1 and department effective dates |
| MCC.BU | Business-unit criterion | Conditional | Name2 supplied | Lookup | Common business-unit identity collection | resolve_condition_business_unit | BU identity alone does not prove every HCM selector predicate | Supply intended BU name | Canonical Name2 |
| MCC.LANGUAGE | Translation language | Conditional | Translation rows supplied | Lookup | Common language collection | resolve_condition_language | Parent linkage, translated name and source language differ | Supply intended target/source language business choices | Language and SourceLang codes |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable reference uniquely verified | Only the active workflow's declared read-only lookup |
| Needs input | A required business choice is genuinely absent or ambiguous | Request that business choice with actual candidates |
