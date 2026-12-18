# Balance Group Usages Input Validation

Create, Update, Delete, and HDL load-status review are recognized operations. The implemented create route supports TABLE and MATRIX through standard HDL. New report sorts use identical SortName and ReportSortCode and require terminal successful loading of that exact aligned-key source before BGU submission. Existing sort references use confirmed lookups when available, otherwise optional reference checks are recorded for Fusion validation. Mapping-complete MATRIX items proceed through the declared Fusion-validation handoff when optional local reference/position prechecks are unavailable; unsupported static sort-item shapes remain blocked. Those creation restrictions do not reject DELETE rows identifying existing records.

For DELETE rows, apply the Delete validation sections below. The earlier creation/update reference, format, dimension, and sorting checks apply only to non-DELETE rows; the common operation, applicable LDG, and target-metadata checks still apply.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested operation | Create, Update, Delete, or HDL load-status review | Stop and request one supported operation | Classify the request before preparing any HDL content | Always | |
| Parent usage identity | LegislativeDataGroupName and BalanceGroupCode; an explicitly supplied balance-group name may be resolved to a code only with explicit user authorization; BalanceGroupUsageCode for the documented HDL example | Stop before HDL preparation | Verify the exact supplied LDG and code. Stop on zero matches; do not reinterpret the code as a name or overwrite it | Create or Update |  |
| Format selection | FormatType | Stop and request MATRIX or TABLE | Select the format before first save or load; do not plan to change it later | Create | |
| Matrix item group | BalanceDimensionCode, Position, and SourceType for each intended matrix item | Stop before preparing matrix child rows | Require exact item codes, source types and positions. Validate supported fields/types; preserve positions and defer unavailable reference/position prechecks to Fusion | Create or Update with FormatType MATRIX | |
| Optional report sort | ReportSortCode or new-sort settings: SortName, ReportSortCode, SortMethod, SortLevel, SortOrder | Stop when sorting is requested but its identity/settings are missing | For a new sort, obtain both identity fields or explicit authorization for an identical pair, then validate settings; verify an existing sort reference when a confirmed precheck exists, otherwise retain the supplied reference with explicit deferred-validation evidence. Require items only for Static Order | Any sorting is requested |  |
| New report-sort identity | SortName and ReportSortCode | Stop on missing identity or differing explicitly supplied values | Preserve both fields as supplied. Request the missing counterpart or explicit authorization to copy one exact value; resolve differing supplied values without silently rewriting either | A new report sort is generated |  |
| Update identity and action | Target View Business Objects export showing supported update action and keys | Stop before preparing Update | Export BalanceGroupUsage and BalanceGroupUsageItem metadata from the target release | Update | |
| Target HDL metadata | Target View Business Objects or equivalent selected-environment action, key, and attribute metadata for the selected components | Stop before relying on unconfirmed fields, actions, keys, mandatory flags, types, or value lists | Review only the components in the selected source or stages; require both parent and child metadata only when both are selected | Any shape beyond the supplied documented MERGE example, including Delete | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A LegislativeDataGroupName is supplied | Valid only after one accessible LDG is confirmed and its exact name is retained | Use the exact confirmed name in HDL | find_legislative_data_group_by_exact_name |
| A balance-group code candidate or name is supplied | Valid only after environment data identifies one distinct applicable group identity and actual code in the verified LDG context | Verify the exact code as a code. Only an explicitly authorized name-to-code mapping may derive a code from a supplied name; retain original and derived values separately | resolve_balance_group_reference_in_ldg |
| Create or Update with FormatType MATRIX | Valid when every item maps exactly to supported fields/types and source shape | Use a confirmed code lookup if available; record missing optional dimension/position prechecks as deferred to Fusion and continue without a waiver prompt |  |
| ReportSortCode is supplied | Require complete mapped reference values in the confirmed LDG; reference validity is verified when possible or explicitly deferred to Fusion | For a new sort, require identical SortName/ReportSortCode and terminal successful exact-source loading in the verified LDG with no applicable errors. For an existing sort, use confirmed reference/LDG verification when available; if only optional precheck mechanics are absent, retain the supplied code and defer reference validity to Fusion |  |
| Create uses the supplied parent and child MERGE pattern | Valid only when the LDG and unchanged supplied BalanceGroupCode are verified, or a name-to-code resolution is explicitly authorized and verified, and ordered metadata/data columns match | Prepare the documented HCM Data Loader archive for separately authorized submission |  |
| Update is requested | Blocked until metadata confirms supported operation, key, fields, and requiredness | Export target metadata and supply the relevant contract | |
| A country-specific field, label, or validation is requested | Blocked until target metadata or product-owner evidence confirms it | Use LDG-specific setup context only; do not invent a localization-specific HDL schema | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Operation is Create, Update, Delete, or HDL load-status review | Reject any unclassified operation | Always | |
| Business-object components are BalanceGroupUsage and, for matrix items, BalanceGroupUsageItem | Reject a different component or an unsupported child shape | Create or Update | |
| Record action is MERGE | Reject an undocumented action | Create or Update using the supplied example shape | |
| LegislativeDataGroupName identifies one accessible LDG | Reject a missing, unresolved, or ambiguous LDG; use its exact confirmed name | Create, Update, or Delete using an LDG name | find_legislative_data_group_by_exact_name |
| BalanceGroupCode verification | Verify the exact supplied code against the documented target code field in the verified LDG. Stop on zero, incomplete, ambiguous, or conflicting evidence. No automatic name fallback or substitution | Create or Update | resolve_balance_group_reference_in_ldg |
| FormatType is selected at creation and is not changed after save | Reject an attempted format change | Create or Update | |
| New sort name/code equality | Require the current environment's identical-key convention to be met by separately supplied fields or an explicitly authorized copy; missing or different values require clarification, never automatic rewriting | A new report sort is generated |  |
| BGU sort linkage | Require the BGU ReportSortCode and LDG to match the exact successfully loaded aligned-key source for a new sort, or an existing supplied reference verified when possible and otherwise explicitly deferred to Fusion | Sorting is supplied | |
| ReportSortCode maps to the report-sort key in the selected LDG | Correct a proven invalid/no-match lookup. Defer optional missing reference prechecks for a complete mapped existing-sort input; newly created sort dependencies still require terminal success | ReportSortCode is supplied |  |
| BalanceDimensionCode maps to the supported dimension-key field in LDG context | Use a confirmed lookup when available. Proven no-match/ambiguity requires correction; missing optional lookup mechanics are recorded for Fusion validation without blocking submission | Create or Update with FormatType MATRIX |  |
| Position is supplied and satisfies declared target datatype/shape requirements | Preserve the value, including published 10,20,30 patterns; do not invent a sequential-position rule. If runtime behavior is unconfirmed, record it as deferred to Fusion rather than asking for a waiver | Create or Update with FormatType MATRIX | |
| Parent and child METADATA and MERGE rows have matching ordered fields and delimiter counts | Reject malformed HDL before packaging | Create or Update | |
| Withdrawn attributes are absent | Reject LegislationCode, GroupName, and SortName on BalanceGroupUsage, and LegislationCode, GroupUsageName, and DimensionName on BalanceGroupUsageItem | Create or Update | |
| Source-system keys are used only when the integration has an approved source-key strategy | Reject fabricated SourceSystemOwner or SourceSystemId values | Create or Update when source keys are proposed | |

## Supplied Mapping Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Every supplied field-value pair is preserved | Keep literal identifier case, underscores, spaces, and punctuation; documented same-field label aliases may change the header only | All operations | |
| A field is unknown or ambiguous | Request the user's field mapping or correction before preparation; do not infer a nearby field or populate a missing counterpart | All operations | |
| A code/name substitution or cross-field copy is proposed | Require explicit user authorization for that exact mapping; an older fallback/default rule is not authorization | All operations | |
| Lookup/export evidence is used for a key | Require a documented same-key source mapping; do not use a name-only column to infer code identity, absence, format, or child scope | All operations | |

## Delete Input and Action Validation

Delete uses standard HCM Data Loader DELETE directives, not a REST DELETE or an FSM setup-data import. At BGU.VALIDATE_INPUT, return the delete outcome when a Delete request or captured DELETE row is selected; BGU.VALIDATE_DELETE evaluates the rules below before dependency resolution. Preserve explicitly supplied native HDL and workbook row actions; never reinterpret DELETE as MERGE.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Delete target | LegislativeDataGroupName and BalanceGroupUsageCode for prompt-driven business-key preparation; a supplied loader source may instead use a complete target-supported surrogate or source-system key | Stop with the missing identity fields | Preserve the exact supplied identity and confirm the selected key strategy from target metadata; do not ask for create-only values | Delete | |
| Delete support and identity contract | Current View Business Objects component/action/key details, or equivalent selected-environment metadata proving DELETE support and a complete identity for each selected component | Block preparation or submission of an unconfirmed DELETE shape | Inspect the selected environment metadata through core.data-loader; if it does not expose deletion support or key requirements, request the relevant View Business Objects details | Delete | |
| Existing usage state | Automatically derived exact FormatType and complete child identities from resolve_existing_usage_state | Pending lookup at intake; block HDL preparation only if resolution fails or remains incomplete | Resolve from supplied LDG and usage code through the routed read/export workflow; do not request FormatType or child values as additional business inputs or infer them from a sample | Prompt-driven parent usage deletion, including conditional MATRIX or all-child scope | resolve_existing_usage_state |
| Existing matrix child identity and HDL fields | Complete target-supported child key plus SourceType, Position and BalanceDimensionCode for each existing child | Stop before generating that child DELETE if identity or field mapping remains unresolved | Confirm each row belongs to the selected usage and LDG; retain actual positions and supported HDL values in the generated child rows even when they are nonkey attributes | BalanceGroupUsageItem deletion generated from a prompt | |

Missing derived state at BGU.VALIDATE_DELETE is a pending reference lookup, not invalid user input. Pass complete supplied identity to dependency/reference resolution. Re-evaluate all existing-state, child coverage, and deletion-key checks after resolution and before HDL preparation. This does not let unresolved state pass the final design gate.

BalanceGroupCode and FormatType, when supplied or verified for the existing
usage, are additional exact lookup criteria. Apply them to disambiguation without
redefining the target-supported HDL key. Require a unique correlated parent and
retain any verified BalGrpUsageId separately; do not assume optional-field
presence fixes a prior row-not-found error or triggers an automatic retry.

## Delete Field Validation

The default combined source is validated and submitted once. SourceType and Position may be nonkeys while still being required output columns for generated child rows. Validate all requested supported fields as well as the selected complete key; do not remove a field merely because it is not part of that key. “First” and “then” do not select separate loads by themselves.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Components are BalanceGroupUsage or BalanceGroupUsageItem and the selected component supports DELETE | Reject an unsupported component or action; do not infer deletion support from generic HDL syntax or a MERGE example | Delete | |
| METADATA and DELETE rows have matching ordered fields and delimiter counts, and each row has a complete supported key | Reject malformed or incomplete rows; validate the selected key alternative, not every available key alternative simultaneously | Delete | |
| The selected target is uniquely identified | Reject ambiguous, conflicting, or cross-LDG identity; supplied key rows define their explicit scope, but do not prove complete child enumeration | Delete | |
| The same record has both MERGE and DELETE in one data file | Reject the conflicting actions, including identities expressed using different key alternatives when they resolve to the same record | Delete | |
| A supplied source contains multiple actions for different records | Preserve each row action and evaluate the applicable Create, Update, or Delete rules for that row; do not convert an entire mixed source to one action | Mixed-action source | |
| Create-only fields are absent from a DELETE row | Do not require BalanceGroupCode, GroupUsageName, Description, FormatType, ReportSortCode, or new sort settings unless target deletion metadata actually requires them | Delete | |
| Existing child values are used | Preserve SourceType, Position and BalanceDimensionCode in generated child DELETE rows; do not trim supported requested attributes to minimum keys, renumber positions, create dimensions, or apply MATRIX creation-readiness blockers to existing records | Delete | |
| Child-and-parent deletion is requested | Require complete child evidence and default to one BalanceGroupUsage.dat with all child DELETE rows before the parent DELETE; a supplied subset or TABLE label alone is not complete scope evidence | Prompt-driven parent usage Delete | |
| Separate child and parent loads are selected | Require an explicit user request for separate submissions or a verified BGU-specific requirement; only this mode requires terminal child success and fresh zero-child evidence before the parent stage | Separate-stage Delete | |
| Native source or XLSX row action is DELETE | Preserve native DELETE; for ADF_VO XLSX use DataLoaderAction=DELETE and let core.data-loader serialize it after approval | Delete | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BGU.VALIDATE_INPUT | decision | 3 | validate_input | valid->BGU.RESOLVE_DEPENDENCIES;delete->BGU.VALIDATE_DELETE;invalid->BGU.HANDLE_ERROR | BGU.CHECK_RELEASE | stop | Always |
| BGU.VALIDATE_DELETE | decision | 4 | validate_input | valid->BGU.RESOLVE_DEPENDENCIES;invalid->BGU.HANDLE_ERROR | BGU.VALIDATE_INPUT | stop | Delete request or captured DELETE rows; for mixed sources also validate non-DELETE rows under their own operation rules |

## Sources

- User-confirmed V2 diagnostic outcome: creating a new report sort with identical SortName and ReportSortCode, then using that exact key in the BGU after the sort load succeeded, resolved the earlier reference failure in the current environment. This evidence does not establish a universal Oracle name/code equality requirement for existing sorts.

- Developer-provided BalanceGroupUsage-HDL.md.

- Current user instruction: preserve supplied field-value pairs exactly. Do not reassign a code to a name field, change identifier punctuation or case, or copy a value into another business field without explicit user authorization. This supersedes earlier automatic name fallback and single-value sort copying; prior diagnostic outcomes are evidence, not mapping authorization.

- User-requested standard HDL Delete support, including explicit child-first removal for MATRIX usages.
- Oracle, The DELETE Instruction: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/the-delete-instruction.html (DELETE syntax, component support from View Business Objects, and unpredictable instruction processing order).
- Oracle, Example of Loading Payroll Balance Group Usages: https://docs.oracle.com/en/cloud/saas/human-resources/fapus/example-of-loading-payroll-balance-group-usages.html (component and field names; this MERGE example alone does not prove DELETE support or deletion keys).
