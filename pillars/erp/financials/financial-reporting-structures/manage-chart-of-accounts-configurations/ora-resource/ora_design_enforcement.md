# Segment value security design enforcement

Authoring source: FSCR-Segment-Value-Security-Assignment.xlsx,
Inputs and CSV, rows 14, 17 and 23–30; Static mappings, rows 23–31.
This file governs separate assignment and new-policy creation branches. It does not implement the rest of
Manage Chart of Accounts Configurations or widen the requested grant.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SVSA.DESIGN | step | 130 | design_enforcement | passed->SVSA.DEPENDENCIES;failed->SVSA.ERROR | SVSA.EXISTING | stop | Each resolved assignment row |
| SVSP.DESIGN | step | 290 | design_enforcement | passed->SVSP.DEPENDENCIES;failed->SVSA.ERROR | SVSP.DEFAULTS | stop | Policy creation; apply only policy design rows |

## Enforcement Order

Steps 1–4 are the assignment branch; step 5 summarizes the separate policy branch.

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Supported operation | Existing-policy assignment to a specific user only |
| 2 | Business scope | Function/context compatibility and explicit all-values handling |
| 3 | Dates and policy identity | Future start, policy effectivity and optional end-date bounds |
| 4 | Collision handling | New or identical assignment only; no implicit updates |
| 5 | Policy creation branch | New definition only; consistent policy group, valid operands/dates, no baseline collision, delta-only package |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Assignment requests | Error | | Policy change within an assignment request, assignment update/removal/end-dating, all-users grant, role grant or enforcement change requested | Use a separately scoped workflow for these operations | No |
| Assignment resolved rows | Error | | QualifierCode/context pair is incompatible with the table below | Ask for the intended compatible context | No silent correction |
| SecurityContext=ALL_SECURITY_CONTEXTS | Error | | SecContextValue is not exactly All security context values | Require the explicit all-values choice | No widening by default |
| Assignment rows | Error | | StartDate is not strictly later than current run date in the target business timezone | Obtain a future start date; today is invalid for this skill | No date invention |
| Assignment rows | Error | | StartDate precedes PolicyStartDate or is later than finite PolicyEndDate | Choose dates within policy effectivity | No policy editing |
| Assignment EndDate is present after defaults | Error | | EndDate precedes StartDate or exceeds finite PolicyEndDate | Correct the assignment EndDate | No silent truncation of a supplied date |
| Existing assignment or request overlap | Error | | assignment_state=conflict, including a matching natural AltKey with changed QualifierCode or EndDate | Report the conflicting row and require a separately scoped change | No overwrite |
| Multiple assignments for same user and policy | Error | | Non-identical overlapping date intervals cover the same context/value or an All-context/All-value scope intersects a specific scope | Report overlap for explicit review; do not infer that another row is harmless | No automatic merge |
| Assignment output | Error | | Unexpected data rows in a companion CSV, changed metadata/headers, or an unrequested assignment was added | Rebuild a delta-only package from verified target headers/metadata and requested rows; field shape and natural-key mapping remain owned by their input/lookup rules | Rebuild proposal only |
| Policy creation | Error | | Existing-policy edit, adding/removing conditions on an existing policy, end-dating, Match All/AND, role provisioning or enforcement-mode changes requested | Use a separately scoped change workflow; this action creates only a new OR-style definition | No |
| Policy creation dates | Error | | StartDate is before the current date in the confirmed business timezone, or finite EndDate is before StartDate | Policy start may be today or future; assignment start remains strictly future | No invented dates |
| Policy group | Error | | Same exact ValueSetCode + PolicyName has inconsistent RoleCommonName, description or start/end dates across requested conditions | Supply one coherent policy-level definition; this consistency rule is for policy creation, not assignment-role validation | No silently copying another row |
| Policy group operators | Error | | ALL or NOTEQUALTO appears in a group with more than one distinct condition | Use a single condition for those operators; multi-condition policies use OR semantics | No inferred AND or widening |
| Policy operands | Error | | Operand exceeds the resolved value-set maximum length; BETWEEN low is greater than high under the supported VARCHAR2 ordering; a text-pattern operand contains SQL wildcard characters % or _ | Preserve text and leading zeroes; accept future/uncreated range bounds and literal patterns without exact-value existence checks. Wildcard-specific requests need explicit additional contract | No numeric coercion or silent wildcard expansion |
| Resolved exact policy value | Error | | Its StartDateActive is later than policy StartDate, or EndDateActive is earlier than policy StartDate | Select an enabled value effective at the policy start; report later known expiry separately | No value creation |
| Hierarchical policy | Error | | From value is not a summary parent, the exact tree/version/parent lookup failed, version is inactive, or policy StartDate lies outside the selected version dates | Supply a valid parent and explicitly selected version. Report flattening/enforcement as unverified when not established | No hierarchy creation or silent version substitution |
| Policy identity collision | Error | | policy_state=conflict, including an existing partial/different definition or case-only name collision | Choose a new policy name or a separately scoped update; exact complete duplicates are no-ops | No overwrite |
| Policy output | Error | | Delta contains unrequested rows, populated historical/companion data, changed metadata/headers, or a copied/generated grant/status/audit value | Keep only new requested policy conditions; all other known CSVs headers-only; retain source baseline separately | Rebuild proposal before capture only |

## Compatible Contexts

| QualifierCode | Allowed SecurityContext |
|---|---|
| AP, AR | ORA_BU_ID or ALL_SECURITY_CONTEXTS |
| FA | ORA_BOOK_CONTROL_ID or ALL_SECURITY_CONTEXTS |
| GL | ORA_ACCESS_SET_ID or ALL_SECURITY_CONTEXTS |
| FUNICP, FUNICR | ORA_INTERCO_ORG_ID or ALL_SECURITY_CONTEXTS |
| ALL_BUSINESS_FUNCTIONS | Any supported SecurityContext |

All specific contexts may use an explicit All security context values choice.
The future-only start-date rule is the developer's requested assignment rule;
do not relax it to Oracle's documented today-or-later creation rule.
The overlap check treats date-only intervals as inclusive and empty EndDate as
unbounded. This conservative FSCR check is not a claim that every service/UI
version uses identical boundary operators. Exact existing rows are no-ops.

Policy checks above are explicit FSCR preflight. The CSV service bypasses
several ADFdi entity validations; acceptance by import is not proof that these
checks ran in Fusion. CoA enforcement mode, role membership and tree flattening
affect use but are not changed by policy-definition creation.
