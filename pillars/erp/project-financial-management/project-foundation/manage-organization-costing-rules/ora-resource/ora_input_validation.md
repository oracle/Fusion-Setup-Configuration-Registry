# Organization Costing Rule Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and intent | Selected implementation project, target and create intent | Hold | Select the exact target and new-rule operation | Every proposal | |
| Rule scope | Business unit Name, organization Name1, or both | Hold | Specify at least one scope and independently verify every supplied scope; leave an omitted scope blank | Create | resolve_organization_rule_scope |
| Labor branch | LABOR and CompRuleSetName; RateScheduleName when method is LABOR_RATES | Hold | Resolve an active Labor rule and its costing method | Labor | resolve_organization_labor_rule |
| Nonlabor branch | NON-LABOR and RateScheduleName | Hold | Supply an existing compatible Nonlabor schedule; no Labor rule | Nonlabor | resolve_organization_rate_schedule |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Supported operation | Accept create and verification only; hold updates, delete, end-date, clearing, branch/key changes and reactivation | Every request | |
| Multiple create review | Route an explicit no-write preview of multiple requested creates to the dedicated review branch; retain each item and its own supplied values | Multiple-create preview | inspect_organization_rule_proposals |
| Verification identity | Require enough supplied scope, schedule type and rule start date to identify one existing alternate key; clarify missing or ambiguous identity. Do not demand create-only inputs | Standalone verification | inspect_existing_organization_rule |
| Schedule type | Accept LABOR or NON-LABOR only | Normalized request | |
| Labor rule name | Maximum 20 characters for this rule model; never truncate. Validate the exact reference and method | Labor | resolve_organization_labor_rule |
| Branch references | LABOR_RATES requires a schedule; LABOR_COST_EXTN requires no schedule; NON-LABOR requires no labor rule | Every new row | |
| Dates | Require valid calendar start and a supplied end on/after it; serialize YYYY/MM/DD, never a host-timezone guess | Every new row | |
| New-key safety | Existing alternate key or any inclusive same-scope/type overlap stops create; no key change or replacement | Every new row | inspect_organization_rule_baseline |
| Overtime inputs | Hold Name2, Name3 and ElementNumber while their optional contracts are unavailable; never infer a task from its display name | Supplied overtime input | |
| Native fields | Preserve all 13 native columns, metadata ownership and row width; reject additional IDs/action/DFF/forecast fields | Package | |
| Numeric identities | Business-unit, organization and rate-schedule identities are positive whole numbers, precision 18 scale 0; never fabricate, round or truncate. Common set ID 0 is valid only with independently verified ProjectRatesSetCode=COMMON | Reference processing | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFOCR.INPUT | step | 10 | validate_input | valid->PJFOCR.DEFAULTS;verify->PJFOCR.VERIFY;preview_multiple->PJFOCR.MULTI_PREVIEW;issues->PJFOCR.ERROR | none | stop | Validate intent and identity; route supported create, standalone verification or explicit no-write multiple-create review |
