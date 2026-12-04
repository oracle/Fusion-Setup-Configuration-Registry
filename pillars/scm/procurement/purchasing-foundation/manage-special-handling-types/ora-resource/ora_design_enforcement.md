# Client-Side Code Rule and Backend Enforcement

Sources: developer-provided AC: Manage Special Handling Types, page 1,
Acceptance Criteria 3(c)(i); [Manage Special Handling Types — Oracle Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/manage-special-handling-types.html).

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Basic input checks | Complete required-field, data-type, length, and batch-local duplicate checks |
| 2 | Code prefix | Apply the acceptance criterion to the supplied Code |
| 3 | Requested default | Default Requires Single Supplier only when omitted on create |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Code is supplied | Error | | Code starts with the literal ORA_PO prefix | Supply a user-defined code without the reserved prefix; do not rewrite the code automatically | Yes, by correcting the input |

The prefix comparison uses the literal acceptance-criteria spelling; no
undocumented case folding or additional reserved prefixes are introduced.
Existing-record uniqueness, flexfield-context validity, and persisted-record
lifecycle enforcement remain backend responsibilities. Do not add live lookups
or local lifecycle checks.

## Product Guidance

Header Context and Line Context select the flexfield segments shown on
documents. The 26D documentation explains configuration through Manage
Descriptive Flexfields and the behavior of the purchasing flags. Product
guidance does not authorize a direct Fusion operation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SHT.CHECK_CODE_PREFIX | step | 20 | design_enforcement | pass->SHT.APPLY_DEFAULTS;fail->RETURN_ISSUES | SHT.VALIDATE_INPUT | stop | Basic input checks passed; check Code when supplied |
