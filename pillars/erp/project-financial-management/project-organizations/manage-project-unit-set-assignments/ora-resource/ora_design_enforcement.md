# Project Unit Set Assignment Design Gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and current state | Resolve the unit and both groups before defaulting or write preparation |
| 2 | Guards and preservation | Check expected current values, omitted values and conflicts |
| 3 | Disposition | Return verified no-op before artifact creation; distinguish missing-row create from existing-row update |
| 4 | Native package | Keep exact task members, scoped rows, metadata and current header order |
| 5 | Preview and execution | Bind approval to target, identity, both current/proposed groups and immutable checksum |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any request | Blocker | find_project_unit_identity | Unit is missing, inactive, ineffective, ambiguous or name/code disagree | Correct identity before continuing | No |
| Both groups are evaluated | Blocker | find_project_unit_assignments | Duplicate keyed group, inconsistent reads or failed evidence | Reconcile data and re-read; do not infer absence | No |
| Missing-row initialization | Blocker | find_project_unit_default_set | Omitted requested code and no verified applicable default | Complete the owning project-unit options setup | No |
| Set selected | Blocker | resolve_project_unit_sets | Canonical code has not been uniquely verified | Resolve an existing valid set before preview | No |
| Expected current values supplied | Blocker | find_project_unit_assignments | Any supplied guard differs from current state | Refresh intent and preview | No |
| Existing group omitted | Blocker | find_project_unit_assignments | Proposed value differs from persisted value without an explicit change | Preserve current code and ID | Yes; preserve only |
| Change prepared | Blocker |  | Missing either required proposed group, another unit/group, changed identity/default, invalid native package or unapproved checksum | Produce exactly the approved two-group package | No |
| Both current values equal final intent | No-op | find_project_unit_assignments | No blocking condition after complete verification | Return ALREADY_CONFIGURED; no artifact upload or mutation | No |
| Removal/copy request | Blocker |  | Delete, blank/null clearing, replacement-by-absence or another unit copied | Reject and preserve current assignments | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_project_unit_identity | Always | Verified unique unit identity and current active/effective state | ora_reference_lookups.md |
| find_project_unit_assignments | Always | Both current keyed assignments and baseline | ora_reference_lookups.md |
| find_project_unit_default_set | Missing-row default only | Verified owning-unit DefaultSetCode | ora_reference_lookups.md |
| resolve_project_unit_sets | Supplied or defaulted code | Canonical target set membership | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PUSA.DESIGN | decision | 5 | design_enforcement | compliant->PUSA.GATE;blocked->PUSA.ISSUES | PUSA.DEFAULTS | stop | Apply guards, preservation, complete two-group intent, no-op and native-package gates |
