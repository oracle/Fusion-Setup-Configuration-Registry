# Balance Group Usages Design Enforcement

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by BGU.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at BGU.RELEASE_BLOCKED before task input validation, balance or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Select supported mechanism | Use HCM Data Loader: MERGE for documented Create or Update shapes and DELETE for target-supported deletion shapes; do not treat HDL as a REST payload. |
| 2 | Establish LDG and balance-group scope | Confirm the LDG and exact supplied code for Create or Update. A failed code lookup blocks preparation; name-to-code resolution requires explicit authorization and separate provenance |
| 3 | Select format at creation | Select TABLE or MATRIX before first save/load and do not plan a later format change. |
| 4 | Define matrix content and sorting for Create or Update | For MATRIX, establish intended dimensions and positions; when sorting is used, establish the report sort and items first. |
| 5 | Protect unconfirmed metadata | Require target-supported attributes/actions/types/keys for selected shapes; record optional position/reference runtime checks as deferred under the declared handoff instead of requiring a waiver. |
| 6 | Protect live execution | Require authorized access, a validated frozen preview, automatic HDL release under the load request, one submission, and required terminal result review. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create or Update is prepared | Error | | A mutation mechanism other than HCM Data Loader is selected | Prepare only the documented HDL MERGE shape and hand it to a separately authorized loader workflow | Yes |
| Create or Update, or Delete using an LDG name | Error | find_legislative_data_group_by_exact_name | The LDG isn't confirmed or more than one exact accessible LDG matches | Resolve one exact LDG from the environment before preparation; the balance-group reference is verified separately before HDL | Yes |
| A Create or Update parent usage is prepared | Error | resolve_balance_group_reference_in_ldg | The exact supplied code is unverified, evidence is incomplete/ambiguous, supplied identities conflict, or name-to-code resolution lacks explicit mapping authorization | Preserve and verify the exact supplied code. Stop on zero matches; request a correction or explicit mapping instead of reinterpreting the value as a name | Yes |
| A Create or Update parent usage is prepared | Error | | FormatType is missing at creation or is changed after save | Select TABLE or MATRIX at creation and preserve it afterward | Yes |
| A MATRIX usage is created or updated | Error |  | Required item values cannot be mapped, target schema/action/type checks fail, or a complete supported lookup proves a reference invalid | Preserve complete supplied item values. Use available confirmed lookups; record unavailable optional reference/position prechecks as deferred to Fusion and continue through the standard loader without a waiver prompt | Yes |
| A new report sort is prepared | Error |  | Sort identity fields are missing or differ under the current environment's convention, their mapping is not explicitly authorized, or BGU ReportSortCode/LDG differs from the verified reference | Preserve supplied fields and resolve missing/conflicting identities with the user. Obtain both fields or explicit authorization for an identical pair; never copy automatically | Yes |
| Sorting is prepared | Error | | A new aligned-key sort has not completed its exact approved source load successfully, a complete supported lookup proves an existing sort reference invalid, or required newly requested Static Order items are missing | Verify terminal success and absence of applicable errors for every expected record in the aligned-key source before dependent BGU submission; use confirmed existing-sort lookups when available and defer unavailable optional reference prechecks to Fusion. Initiation/in-progress status and mismatched source keys do not satisfy this gate | Yes |
| A user-defined balance report type is prepared | Error | | PAY_BALANCE_REPORT_TYPE lookup code or its target HDL value format is unconfirmed | Confirm configured lookup and target metadata before preparation | Yes |
| Update, Delete, or a nonexample HDL shape is prepared | Error | | Target metadata for a selected component has not established its action, key, requiredness, and field behavior | Review View Business Objects or equivalent selected-environment metadata for only the components selected; require both parent and child metadata when both components are selected | Yes |
| Current HDL metadata is prepared | Error | | Withdrawn attributes are used | Use the replacement name and code fields from current metadata | Yes |
| A source-key strategy is proposed | Error | | SourceSystemOwner or SourceSystemId is fabricated or not approved by the integration strategy | Omit source keys unless the integration has supplied its stable values and strategy | Yes |
| Country-specific behavior is presented | Error | | A country-specific attribute, label, type, or validation is invented | Apply the common HDL schema and validate configuration through the selected LDG | Yes |
| A live load is requested | Error | | The execution plan lacks authorized loader access or the standard preview, approval, and result-review path | Validate the planned loader gates during Task Hook evaluation; core.data-loader freezes the preview afterward and releases a validated explicitly requested HDL load automatically before upload/initiation; no second human approval is required. Actual terminal results are required before reporting completed deletion or releasing a parent stage in selected separate-stage mode | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_legislative_data_group_by_exact_name | An LDG establishes parent or child scope | LegislativeDataGroupName | ora_reference_lookups.md |
| resolve_balance_group_reference_in_ldg | Create or Update parent usage preparation | The unchanged verified supplied code, or the separate verified output of an explicitly authorized name-to-code resolution | ora_reference_lookups.md |

## Field-Value Enforcement

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Supplied data is prepared or validated | Error | | A supplied value has been reassigned to another business field or an identifier changed without explicit authorization | Restore the original pairs and literal values; use only documented same-field aliases or the user's explicit mapping | Yes |
| Lookup/export evidence is used to identify a usage | Error | | An unproven name/base-name column is treated as BalanceGroupUsageCode or used to infer code absence, format, or child scope | Establish the actual source-to-key mapping or report the evidence gap; keep code and name fields separate | Yes |

## Delete Design Rules

For prompt-driven parent usage deletion, require `resolve_existing_usage_state` to have completed from the supplied LDG and usage code. Absence of user-supplied FormatType is not a blocker; failed or incomplete automatic resolution is. Keep complete-scope requirements and the execution mode selected below.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Delete is prepared | Error | | A route other than standard HCM Data Loader is selected or DELETE support and the selected component key are unconfirmed | Prepare target-metadata-grounded DELETE rows and hand the source to core.data-loader with the selected task context | Yes |
| Delete is prepared | Error | | Create-only mandatory fields, MATRIX dimension creation, or new-sort prerequisites are imposed on existing-record DELETE rows | Apply Delete validation; include the complete selected identity and all requested supported fields. Preserve SourceType and Position in generated child DELETE rows even when they are not key attributes | Yes |
| Combined child-and-parent deletion is prepared | Error | | Identity or complete child coverage is unresolved, requested supported attributes are omitted, rows are malformed, or actions/fields are unsupported | Prepare one BalanceGroupUsage.dat with every verified child DELETE including SourceType, Position and BalanceDimensionCode before the parent DELETE; validate and submit the combined source once | Yes |
| Separate child and parent loads are selected | Error | | No explicit user instruction or verified BGU-specific requirement selects separate submissions, or the separate parent is released before terminal child success and fresh zero-child evidence | Record the reason for separate stages; in that mode reconcile every expected child and applicable errors, refresh complete zero-child evidence, then validate a fresh parent session | Yes |
| A child deletion source is prepared | Error | | A fabricated parent MERGE, placeholder child, renamed position, or assumed source key was inserted | Preserve actual child identities; require target evidence for any necessary parent context record and never MERGE and DELETE the same record in one file | Yes |
| A native deletion source is selected | Error | | An unsupported filename or archive shape prevents normal loader validation | Use BalanceGroupUsage.dat and normal loader packaging. A child-only source applies to an explicitly selected separate child stage or a child-only requested scope | Yes |
| A parent deletion is prepared | Error | | The action also deletes a balance group, dimension, or report sort without separate requested scope | Limit deletion to the selected usage and applicable items | Yes |
| Any Delete stage is submitted | Error | | Its source has not passed the standard loader session preview and approval workflow | Apply core.data-loader automatic HDL submission after validation; never replay a preview ID across changed data or sessions | No |

Default combined BalanceGroupUsage.dat, usable only after the target confirms the component actions, supported fields, selected keys and actual complete scope:

```text
METADATA|BalanceGroupUsageItem|LegislativeDataGroupName|BalanceGroupUsageCode|SourceType|Position|BalanceDimensionCode
DELETE|BalanceGroupUsageItem|Example US LDG|EXAMPLE_USAGE|Balance Dimension|10|EXAMPLE_DIMENSION_1
DELETE|BalanceGroupUsageItem|Example US LDG|EXAMPLE_USAGE|Balance Dimension|20|EXAMPLE_DIMENSION_2
DELETE|BalanceGroupUsageItem|Example US LDG|EXAMPLE_USAGE|Balance Dimension|30|EXAMPLE_DIMENSION_3
METADATA|BalanceGroupUsage|LegislativeDataGroupName|BalanceGroupUsageCode
DELETE|BalanceGroupUsage|Example US LDG|EXAMPLE_USAGE
```

This is one source and one submission. Keep actual child values and positions; the synthetic rows are examples, not executable evidence. Parent-only deletion uses just the parent section when complete evidence proves zero children. Preserve supported requested nonkey attributes as well as the complete selected key.

When an export encodes SourceType differently from HDL, use a confirmed target mapping or a proven exact prior HDL value in the same environment/reference context, correlated with fresh child evidence. Keep raw export values and HDL values separate; do not invent a translation or omit a requested column to avoid an unresolved mapping.

Child sections precede the parent section in the captured native source. This layout does not claim a runtime processing barrier. Generic HDL instruction-order guidance is not a BGU-specific requirement for separate submissions. Separate-stage result and fresh-state gates apply only when that mode is explicitly selected by the user or verified BGU-specific evidence. Core.data-loader preserves the validated native bytes and submits once after automatic session release.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BGU.CHECK_RELEASE | decision | 2 | design_enforcement | supported->BGU.VALIDATE_INPUT;unsupported->BGU.RELEASE_BLOCKED;blocked->BGU.RELEASE_BLOCKED | BGU.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later balance design rules |
| BGU.ENFORCE_DESIGN | decision | 7 | design_enforcement | pass->BGU.EXECUTE_OR_RETURN;blocked->BGU.HANDLE_ERROR | BGU.RESOLVE_REFERENCES | stop | Any Balance Group Usages request |

## Sources

- User-confirmed V2 diagnostic outcome: creating a new report sort with identical SortName and ReportSortCode, then using that exact key in the BGU after the sort load succeeded, resolved the earlier reference failure in the current environment. This evidence does not establish a universal Oracle name/code equality requirement for existing sorts.

- Developer-provided BalanceGroupUsage-HDL.md.

- Current user instruction: preserve supplied field-value pairs exactly. Do not reassign a code to a name field, change identifier punctuation or case, or copy a value into another business field without explicit user authorization. This supersedes earlier automatic name fallback and single-value sort copying; prior diagnostic outcomes are evidence, not mapping authorization.

- User-requested standard HDL Delete support, including explicit child-first removal for MATRIX usages.
- Oracle, The DELETE Instruction: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/the-delete-instruction.html (DELETE syntax, component support from View Business Objects, and unpredictable instruction processing order).
- Oracle, Example of Loading Payroll Balance Group Usages: https://docs.oracle.com/en/cloud/saas/human-resources/fapus/example-of-loading-payroll-balance-group-usages.html (component and field names; this MERGE example alone does not prove DELETE support or deletion keys).

## Minimum Release Enforcement Source

- Developer instruction: all Payroll Balances tasks must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the tasks.
