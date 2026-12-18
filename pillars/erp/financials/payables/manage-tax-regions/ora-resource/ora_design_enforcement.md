# Manage Tax Regions — Design Enforcement

This file owns record-maintenance policy and pre-preview checks.
Reporting behavior, tax-year correctness and filing eligibility are outside
this skill. Their absence does not block an otherwise valid region record.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm requested record operation | Keep the request within Payables income tax region creation or same-State maintenance |
| 2 | Validate fields and baseline | Apply input validation and compare intended changes with complete current records |
| 3 | Validate the package | Preserve the full exported schema and explicit unchanged/set/clear intent |
| 4 | Review and verify execution | Use Data Loader preflight, Task Hook evaluation, exact-load approval and post-import read-back |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Requested object is a tax regime, jurisdiction, zone, VAT/GST rate or geography hierarchy | Blocker | | Request is outside Payables income tax region record maintenance | Return the scope mismatch and use the appropriate separate task | No automatic rerouting execution |
| Request includes State renaming, cross-scope migration, deletion or automatic rollback | Blocker | | Operation is outside this skill's supported contract | Preserve State for every existing row, including customer-created and application-supplied rows; report the affected unsupported operation without blocking unrelated supported rows | No inferred write contract |
| Requested package omits CSV columns, uses alternative clear markers or populates audit/control-total fields | Blocker | | Package departs from the supported full-schema contract | Use the original 27 headers and metadata; populate only the seven mapped business fields and keep remaining columns blank | Only supported package preparation |
| Request changes related options, suppliers or transactions | Blocker | | Region maintenance would enable combined filing/withholding or rewrite related records | Separate those changes into their own workflows | No automatic related changes |
| Baseline has changed since review | Blocker | find_income_tax_regions | Fresh values differ from the approved before-state | Recompute the comparison and obtain renewed approval for material changes | No reuse of stale approval |
| Package is prepared for preview | Blocker | | Wrong task/object/environment, schema mismatch, missing immutable Data Loader preflight or failed Task Hook evaluation | Validate AP_MANAGE_TAX_REGIONS, AP_INCOME_TAX_REGION, the exact archive digest and Run Book context through core.data-loader and its Task Hook lifecycle | Correct and revalidate the candidate |
| Package is ready for submission | Blocker | | Exact-load approval is missing or its archive digest, environment or execution context no longer matches | Use the route's approval and archive-verification helpers; submit the unchanged taskValidationEnvelope with the approved package | No mutation before required approval |
| Import outcome is reported | Blocker | find_income_tax_region_by_state | Import status is failed/uncertain, a fresh post-import data export is absent/incomplete or any persisted field differs from the intended after-state | Retrieve status through the selected Data Loader status/results route, obtain a new populated task data export, and reconcile all seven fields for exactly one matching State plus unrelated-row preservation; do not claim success before verification. REST is optional | No blind retry |

## Existing rows and audit metadata

Apply the same field and operation validations to every saved row. Do not block
or require a separate waiver because CreatedBy or LastUpdatedBy contains
SEED_DATA_FROM_APPLICATION or any other audit value. State cannot be renamed on
any saved row. Every update still requires a fresh baseline, all applicable
field checks, immutable Data Loader preflight, Task Hook, exact-package approval
and independent persisted-value verification. Test completion does not authorize
restoration or any additional update. Retain operational evidence in the selected
project's persisted-verification.json rather than copying tenant exports into
the skill. Reporting and audit-policy assurance remain outside this task.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_income_tax_regions | Creation/update planning and concurrent-change detection | Complete fresh populated task data export for State identity, Code uniqueness and before-state comparison; no mandatory REST read | ora_reference_lookups.md |
| find_income_tax_region_by_state | Post-import verification | A new populated task data export captured after the import; persisted seven business fields for the exact State and unrelated-row comparison | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR.DESIGN | step | 50 | design_enforcement | passed->TR.GATE;blocked->TR.ERROR | TR.DEFAULTS | stop | Evaluate applicable policies using verified authoritative evidence |
