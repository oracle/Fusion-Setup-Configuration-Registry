# Resource Class Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and action | Selected project, target, release, exact existing Resource Class and requested field changes | Hold request | Supply an existing class and precise update intent | Every change | |
| Spread request shape | Exactly updates containing one to four objects with only resource_class and nonblank spread_curve; unique seeded classes; legacy single object remains accepted | Hold duplicate classes, mixed/unsupported fields, empty/oversize list or any invalid entry before preparing any artifact | Preserve the complete class/curve mapping in one batch; all other values preserve current export | Spread request | |
| Additive seeded-class request shape | Exactly resource_class selecting any of the four seeded classes, explicit project_unit_code, optional exact project_unit_name and explicit expenditure_type | Hold mixed/unsupported request | Supply one new class/unit association; no caller IDs/dates, existing-pair replacement or master creation | Additive request | resolve_expenditure_association |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Class identity | Accept Labor, Equipment, Material Items or Financial Resources; retain resolved class identity 1, 2, 3 or 4 | Every request | |
| Reference input | Reject blank names, conflicting business identities, unknown fields and unsupported null-clearing requests; preserve omitted existing values | Every supplied value | |
| Numeric identities | Resolved identities are positive whole numbers with precision 18 and scale 0; reject fractional, negative, zero, fabricated and overprecision values; never round or truncate | Identity handling | |
| Native rows | Require exact current headers and widths; preserve metadata; both child parent/class columns must agree; no extra internal-ID column | Native proposal | inspect_resource_class_artifacts |
| Completion shape | Return target, affected class/unit business keys, outcome, final checksum, process IDs, errors and independent comparison evidence | Results | |
| Current eligibility ownership | Validate exact curve/date shape and order; check any supplied qualified date; if absent disclose deferred_to_fusion and pending native validation through the existing FSM route, never guess a clock | Spread-only preparation | inspect_resource_class_spread_curve_artifact |
| Additive references and identity date | Require exact four owning schemas, active implemented unit, current native organization qualifier, unique PJF_TRANSACTION_TYPES assignment and explicit class-eligible type in that exact set. Derive child date from the same organization start | Additive seeded-class preparation | resolve_expenditure_association |

Reference-name limits must follow the selected native schema and reference definition. Do not truncate. The task does not require user-entered monetary amounts or new effective dates.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFRC.INPUT | step | 10 | validate_input | valid->PJFRC.ARTIFACTS;invalid->PJFRC.ERROR | none | stop | Select disjoint spread or additive seeded-class request shape; reject mixed fields and unsupported operations |
