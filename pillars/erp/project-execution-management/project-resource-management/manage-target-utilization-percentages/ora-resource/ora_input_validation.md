# Target Utilization Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TUP.INPUT | step | 10 | validate_input | valid->TUP.LOOKUPS;invalid->TUP.RETURN_ISSUES | none | stop | Every target-utilization request |

## CSV Column Intent Resolution

Resolve the business field before resolving its value. Accept business names,
codes, meanings, translations and ordinary wording when one column is identified.
These qualified labels describe positions in the native header-bearing FSM CSV;
do not reorder them or add columns for enterprise, resource or pool targets.

| CSV Column | User Intent |
|---|---|
| PJT_PROJECT_TARGET_UTILIZATION_PERCENTAGE.csv.JobName | Existing HCM job whose resource target should override the enterprise percentage. A code or business description is a lookup aid; serialize the uniquely resolved canonical job name. |
| PJT_PROJECT_TARGET_UTILIZATION_PERCENTAGE.csv.UtilizationPercentage | Expected percentage of available labor time for resources assigned the selected HCM job, such as a 50 percent target. It is not a utilization result or a resource-pool percentage. |
| PJT_PROJECT_TARGET_UTILIZATION_PERCENTAGE.csv.EffectiveStartDate | Effective start of the referenced HCM job slice, obtained from the job reference. It is not a requested override activation date. |
| PJT_PROJECT_TARGET_UTILIZATION_PERCENTAGE.csv.EffectiveEndDate | Effective end of that same HCM job slice, obtained with its start date. It is not a request to end-date the target override. |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task intent | Selected target, enterprise/job scope and create/update intent | Collect the missing business choice once | Keep enterprise and job changes distinct; no individual-resource or pool target is supported by this task | Every request | |
| Job identity | Existing JobName, or supplied code/name/context resolvable to one job | Record missing business job choice; do not ask for an internal ID | Resolve canonical current job name and its reference slice | Job override row | resolve_target_job |
| Job percentage | Numeric UtilizationPercentage from 0 through 100 | Collect the required business percentage unless an explicitly requested inherited value is already supplied in current context | Preserve the explicit percentage, including zero; never invent 100 or require an additional setup read | Job override create/change | |
| Job reference dates | EffectiveStartDate and EffectiveEndDate already supplied in the native row, or returned for the resolved job | Resolve needed reference values through the supported job lookup | Keep the pair from one job slice; do not invent activation dates or sentinel values | Native job row | resolve_target_job |
| Enterprise change | Explicit enterprise target percentage | Collect only if enterprise change requested | Coordinate with the implementation-options owner; the four-column job member has no enterprise percentage field | Enterprise-target change | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Member and header | Require PJT_PROJECT_TARGET_UTILIZATION_PERCENTAGE.csv with exactly JobName, UtilizationPercentage, EffectiveStartDate, EffectiveEndDate in that order, plus native package metadata in the FSM archive | FSM source | |
| Native types | JobName is string, UtilizationPercentage decimal, both effective-date fields date. Validate by attribute name, not the metadata attribute-list order | Native row | |
| Required job and percentage | Job and percentage cannot be empty in a completed native import row; zero is a real value, not missing | Native row | |
| Percentage range | Require a finite numeric percentage in inclusive range 0 through 100. Do not clamp, wrap, silently round or convert 0.8 into 80 | Explicit enterprise/job percentage | |
| Decimal and UI difference | Native job migration uses decimal numeric values; do not impose an invented integer-only CSV restriction. The task UI uses integer entry; preserve the exact requested native value and never silently round | Fractional percentage supplied | |
| Date meaning | Keep the two resolved HCM job dates together; verify start is not after end. Preserve native date serialization and metadata, with no user-invented override interval | Native row | resolve_target_job |
| Current job scope | Match the intended job in the target-current effective slice. An active-status or rate-schedule exclusion is not added merely because another task uses it | Job reference | resolve_target_job |
| Duplicate candidate job | Detect duplicate resolved job identity within the candidate and report conflicting row numbers; do not silently retain the first or last | Multiple overrides | |
| Presence on update | Keep user change intent and any supplied existing-state carrier. Preserve unrequested supplied values; never turn omission into a reset to 100 or an implicit clear. Native import enforces its field semantics | Updates | |
| Source identity | Matching is on resolved job identity in enterprise context, not the percentage or a user-entered activation interval. No job master data is created | Job create/update | resolve_target_job |

## Native Member Contract

| Position | Column | Type | Handling |
|---|---|---|---|
| 1 | JobName | string | Canonical current HCM job name; preserve exact target representation |
| 2 | UtilizationPercentage | decimal | Required finite numeric percentage, inclusive 0 through 100 |
| 3 | EffectiveStartDate | date | Referenced HCM job-slice start; do not invent an activation date |
| 4 | EffectiveEndDate | date | End of the same HCM job slice; not override end-dating |

The task's acquired native template is header-only and has one data member.
Template acquisition establishes shape, not populated export, accepted import,
transaction atomicity or target-release parity.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Supported job lookup fails | Actual acquisition error | Report the actual service/access/paging failure without inventing no-match or ineligibility; do not add another validation-definition prerequisite | resolve_target_job |
| A complete lookup returns multiple distinct current job identities for one native name | Ambiguous reference | Explain the native name-based resolution constraint; obtain a business discriminator only if it can identify a representable target, never choose by row order | resolve_target_job |
| Enterprise percentage changed | Coordinated owner handoff | Use the implementation-options package containing EnterprisePercentage and preserve its other settings | |
