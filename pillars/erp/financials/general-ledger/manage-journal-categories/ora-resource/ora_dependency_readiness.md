# Manage Journal Categories Dependency Readiness

These are task-local prerequisites. No ledger, business-unit, legal-entity or
reference-set dependency is established by the supplied sources. Do not borrow
one from another task. Lookup mechanics belong only to ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Operation and identity | Validate supplied request shape before resolving an existing record. |
| 2 | Existing category evidence | Use the applicable named read-only resolver through the selected runtime workflow. |
| 3 | FSM contract and runtime business intent | Apply the confirmed task/package contract and require actual operation, scope and values before marking a create/update ready. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|
| MJC_EXISTING_CATEGORY | Existing category identity | Conditional | Review or update of an existing category | Lookup | Fusion journal category LOV | find_journal_category_by_identifier | Requires unambiguous existing identity | Supply the identifier, or use the separate displayed-name alternative | Lookup identity and observed attributes |
| MJC_DISPLAYED_NAME | Display-name resolution | Conditional | Existing-category request lacks JeCategoryName | Lookup | Fusion journal category LOV in observed language | find_journal_category_by_display_name | Displayed names require exact candidate resolution | Supply a unique identifier if the name is absent or ambiguous | Candidate identity and match evidence |
| MJC_FSM_SHAPE | Export package structure | Yes | Offline baseline or candidate validation | Verify | Developer-designated attached local FSM export and confirmed release range 26.10 through 27.01 inclusive | inspect_journal_category_fsm_package | Package metadata supplies exact member names, ordered headers, XML types and task identity; FSM owns translations | Designate the package, verify the target is within the supported range and validate structure; no separate manual translation initialization | Validated structural contract, supported release check and package provenance |
| MJC_BASELINE_IDENTITY | Exported category identity and translations | Conditional | Baseline review, business-key resolution or update preservation | Lookup | Developer-designated attached local export at its export time | find_journal_category_in_package | LOV does not expose the business key or all translations | Identify the exact field/key and desired translation scope | Parent identity, distinct business key, translations and retained values |
| MJC_UPDATE_MATCH | Exact update selection | Conditional | Updating an existing category | Lookup | Developer-designated local baseline and developer-confirmed exact name/key matching rule | find_journal_category_for_update | Either original Name or original Category Key must uniquely match exactly; if both are supplied, they must resolve to the same category. Internal ID stays immutable | Supply at least one original selector and language context when matching Name; retain requested changes separately | One matched internal ID and exact supplied selector with provenance |
| MJC_FSM_IMPORT | FSM-managed fields | Yes | Create/update CSV preparation | Verify | Developer-confirmed task contract; managed-field list in ora_defaulting_rules.md | | Audit/version/seed/language fields are managed by FSM; no caller initialization is needed | Preserve package shape and delegate managed values to FSM | Confirmed ownership, blank new ID and validated task fields |
| MJC_BUSINESS_INTENT | Runtime proposed change authority | Yes | Applying new business values | Verify | Explicit operation, intended values, scope and stated authority from the authorized caller through the active workflow | | Attachment is a baseline, not a request to load or change all exported rows; actual category values are runtime inputs | Supply intended operations and fields; absent inputs block that run without making the authored contract incomplete | Validated runtime operation, proposed values, scope and authority |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Lookup | Existing-category identity needs evidence | Read only through an explicitly selected workflow; no create. |
| Blocked | Missing authority, unknown contract, ambiguous identity or incomplete evidence | No preview-ready result or mutation; report the gap. |
| Satisfied | Verified evidence meets every applicable dependency | Continue task rules; core Data Loader still owns mutation preview and approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJC.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | satisfied->MJC.CHECK_DEFAULTS;blocked->MJC.HANDLE_ISSUES | MJC.LOOKUP_CATEGORY | stop | Verify package/release scope, applicable identity evidence, confirmed FSM field ownership and actual runtime change authority before mutation readiness. |
