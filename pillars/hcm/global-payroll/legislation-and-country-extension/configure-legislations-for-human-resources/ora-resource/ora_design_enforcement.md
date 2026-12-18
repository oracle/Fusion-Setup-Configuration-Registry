# Configure Legislations for Human Resources: Design Enforcement

Apply the operation-specific policy before accepting the proposed final state.
After release eligibility, Preflight rules precede legislation and option
resolver dispatch; after-resolution rules use completed authoritative evidence.
Literal policy and the protected suffix set
are defined here. Lookup mechanics remain in ora_reference_lookups.md.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Release and preflight change confirmation | Resolve the Release gate rule owned by this file, then confirm discarding an existing Create configuration or pending Edit changes before changing legislation. Input validation owns required section/scope shape. |
| 2 | Resolve and preserve identity | Apply the applicable discovery and child-read contracts without redundant sources or arbitrary target selection. |
| 3 | Required Create inclusion before defaults | Include returned protected-suffix Balance Dimensions before Display Name initialization, so an initially unchecked protected row obtains its documented default name. |
| 4 | Apply operation-specific policy | Evaluate only the relevant availability, mapping, selection, protection, sparse-change and target-set rules below. |
| 5 | Preserve accepted proposals | Reject only invalid proposed changes while retaining the target and all previous valid state. Do not apply Create initialization to Edit. |
| 6 | Final supported scope | Apply the Edit collection and mapping policies below before runbook handoff. Revised scope requires confirmation under the mixed-request rule; artifact shape is separately validated by ora_input_validation.md. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Release gate: before every task-specific operation | Error | find_target_environment_release | The actual target release is missing, invalid, unverifiable or earlier than 11.13.27.01.0 | Evaluate the verified releaseVersion as five numeric components and compare the integer tuple inclusively against (11, 13, 27, 1, 0), never lexicographically. A known earlier release makes the task unavailable; missing, malformed or failed evidence blocks it. Stop at CLHR.RELEASE_BLOCKED before task-specific reads, metadata, sample generation, validation, preparation, preview or import. Informational help is not task execution. No waiver, alternate route or readiness override bypasses eligibility. | No bypass; use a supported target or resolve the specific lookup/configuration failure |
| Preflight: Create user requests another legislation after any captured configuration | Error | | No explicit binary Yes/No confirmation of losing every captured value across all five sections | Warn about all-section loss. Yes permits resolving the replacement; discard the original only after the new available target resolves successfully. No preserves original legislation and every value/edit. Failed or ambiguous replacement preserves all original state. | Only after Yes and successful replacement resolution |
| Preflight: Edit target changes with pending modifications | Error | | User has not confirmed discarding the original target's pending changes | Warn and ask whether to discard before selecting another installed target. Cancellation, failed lookup or ambiguity preserves old target and all validated changes. | Only with confirmation and successful new target resolution |
| After resolution: Create target available | Error | find_available_legislations | Target has not been uniquely established as available by a successful complete selection lookup | Preserve other submitted values provisionally. A selected available result suffices; do not query installed records solely to reconfirm availability. | Resolve available identity; no silent route switch |
| After resolution: Create available lookup succeeded with no match | Error | find_installed_legislations | Fallback uniquely finds installed legislation, or both successful searches return no match | An installed match blocks Create; offer Edit, Delete or Search/Discovery and switch only after user chooses. Two empty results mean invalid/unrecognized for this workflow; ask the user to verify. Lookup failures or ambiguity prove neither absence nor invalidity. | User chooses another route or corrects identity |
| After resolution: Create or Edit final mapping uniqueness | Error | | Two retained final rows have identical (systemPersonTypeCode, relationshipTypeId) | Reject the duplicate proposal and retain the last valid collection. Either column may repeat with a different other column; any valid person type can pair with any valid relationship type. No cross-column compatibility restriction or row-count bounds are established. | User changes/removes the duplicate proposal |
| After resolution: Create mapping selection | Error | | User-cleared mapping is restored from defaults, or a proposed row lacking one canonical value is treated as ready | Permit retaining, adding, editing or deleting default/added draft rows in any order, including deleting every row. Empty collection is valid. Preserve other accepted rows when a proposal fails. | Validate a nonempty proposed row or leave it incomplete; never restore explicitly cleared defaults |
| After resolution: Create four selectable collections | Error | | Draft choice operations are applied to unrelated sections, or an invalid/ambiguous name silently replaces an accepted selection | Support Select All over the complete catalog; No additional items preserves initial selections and protected dimensions; Remove all optional items clears all nonprotected selections, including initially checked ones. Names supplied directly are valid proposals. Missing/ambiguous/non-identical names require correction or confirmation. Preserve all other sections. | User selects valid catalog rows or confirms a returned name |
| After resolution: Create draft optional row removal | Error | | Initially Checked=Y is treated as an immutable marker | Classifications, payment types and component groups can be removed. Nonprotected dimensions can also be removed even if initially checked. On deselection the Create input Display Name is empty. | Remove only optional draft selections |
| Required inclusion and after resolution: Create Balance Dimensions | Error | find_balance_dimension_options | Any returned row with a DatabaseItemSuffix in the exact Protected Balance Dimension Suffixes table is omitted or deselected, regardless of Checked | Before defaulting, include every returned protected-suffix row, including Checked=N; after user proposals verify retention. Protection is exact full-suffix membership; do not normalize case, use prefixes/substrings or manufacture an ID for a suffix absent from REST. Evaluate the complete catalog. | Include the resolved protected row; Display Name remains editable |
| After resolution: Edit protected Balance Dimension proposal | Error | read_installed_balance_dimensions | A proposed installed dimension removal has a missing/empty suffix, or its exact suffix is in the Protected Balance Dimension Suffixes table | Reject that removal and preserve the installed selection. Use installed suffix evidence, not a draft protection flag or Checked alone. Display Name remains editable using dimensionUsageId. Do not apply Create required-inclusion defaults to Edit. | Remove only a resolved nonprotected selection or rename the protected row |
| After resolution: Create/Edit collection Display Name | Error | | ID or Base Name is modified when the Display Name changes, or unsupported content restrictions are imposed | Base Name is read-only; canonical ID remains internal and stable. Accept the user's chosen Display Name without invented content restrictions. Preserve custom names on rows that remain selected. | Change Display Name only; validate serialized delimiters separately |
| After resolution: Edit initial and unchanged values | Error | | Create defaults overwrite installed currentState or a current value absent from the selectable catalog is silently removed | Initialize desiredState from the requested installed currentState. Validate proposed changes; preserve unchanged installed attributes, selections and custom names even if absent from today's catalog. | Apply only explicit validated changes |
| After resolution: Edit sparse final state | Error | | A missing row implies deletion, an unchanged section is staged, or no effective changes would still lead to an artifact/load | Maintain immutable currentState, desiredState and pendingChanges. Collection maps contain effective adds/renames, deletion sets contain explicit installed deselections, and a changed mapping is one full-replacement section. Keep the latest valid desired value per scalar/row. Equality with currentState removes the corresponding change; empty pendingChanges means no artifact and no Load. | Undo redundant changes without altering currentState |
| After resolution: Edit collection selection changes | Error | | Removal lacks an explicit resolved target, omission/blank content is treated as deletion, or a filtered/partial section is treated as complete | Permit explicit deselection of installed Element Classifications, Payment Types, Component Groups and nonprotected Balance Dimensions, including initially Checked=Y rows. An installed Y-to-N change is a deletion; undoing a new selection only cancels its pending addition; an already unselected resolved row is a no-op. Preserve the pre-uncheck Display Name separately so undo restores the prior draft, including a custom name. Select All uses the complete option catalog; Remove all optional items uses the complete installed/draft section and preserves protected dimensions. Neither operation changes another section. | Stage explicit validated selections, deselections and renames together |
| After resolution: Edit mapping final-set replacement | Error | read_installed_relationship_mappings | The baseline is incomplete, only changed pairs are retained for submission, or a removed pair remains in the replacement | Allow adding, changing, removing or clearing rows. Begin from every installed pair and apply explicit edits while preserving untouched pairs. Compare sets of (systemPersonTypeCode, relationshipTypeId), ignoring row order, UI row identity and visible-name changes. Equal sets omit the mapping section. Any effective difference, including an addition, requires the entire final set; an explicitly cleared final set is valid. | Stage one validated final replacement, not per-row mapping deletions |
| After resolution: Edit mixed valid and rejected request | Error | | A subset is submitted after excluding a protected, unresolved or otherwise invalid proposal without confirmation | Identify each rejected proposal and preserve independent valid staged changes. Do not silently narrow the requested scope; obtain confirmation of the exact revised set before the Data Loader handoff. | User confirms revised scope or corrects the rejected proposal |
| After resolution: Delete eligibility | Error | find_installed_legislations | Any target has Predefined other than the reliable returned value No | Predefined=Yes protects that legislation; unknown protection blocks inclusion. ImplementedFlag alone is not a Delete prohibition. Eligibility for preparation does not guarantee backend acceptance. | Exclude protected/unverified targets only with confirmation of any revised eligible set |
| After resolution: Delete explicitly named targets | Error | | Redundant target-selection confirmation is imposed for already unique explicit names, or repeated codes produce duplicate targets | One unique eligible explicit name needs no additional selection question. Several explicitly named eligible targets already establish multiple-delete intent. Retain each canonical code once. | Resolve ambiguity only; deduplicate repeated codes without altering the intended set |
| After resolution: Delete criterion-derived target set | Error | find_installed_legislations | Exact eligible target set is unconfirmed after complete discovery | Show resolved names/codes, identify protection, and request explicit confirmation of the exact eligible set before artifact preparation. A filter or wildcard does not confirm its results. | User confirms the enumerated eligible targets |
| After resolution: Delete mixed, missing or conflicting target set | Error | | Requested targets are silently omitted, substituted or added; revised eligible subset is unconfirmed; no eligible targets remain | Explain every unresolved/protected target and request confirmation of any revised subset before preparation. If none remain, produce no empty artifact. Explicit mixed eligible/protected sets require confirmation despite originally named targets. | Resolve identities and obtain confirmation of any scope revision |
| After resolution: Delete operation scope | Error | | Whole-legislation Delete is interpreted as an individual child removal operation | Delete applies to installed legislation records as a whole. Individual child/rule deletions are not defined by that contract. | Retain the documented whole-legislation scope |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Before every task-specific operation under this resource-owned Release gate rule | Verified current releaseVersion from the selected exact target and target identity | ora_reference_lookups.md |
| find_available_legislations | Create availability decision | Unique available legislation and canonical code | ora_reference_lookups.md |
| find_installed_legislations | Create fallback, Delete protection or target-set checks | Canonical installed identity, name, predefined and full applicable candidates | ora_reference_lookups.md |
| find_balance_dimension_options | Create immutable dimension inclusion | Complete option rows, canonical dimensionUsageId and exact suffix | ora_reference_lookups.md |
| read_installed_balance_dimensions | Edit protected dimension policy | Installed dimensionUsageId, inclusion state and exact suffix | ora_reference_lookups.md |
| read_installed_relationship_mappings | Any Edit mapping change | Complete installed canonical pairs for final-set comparison and preservation of untouched pairs | ora_reference_lookups.md |

## Protected Balance Dimension Suffixes

This fixed set contains exactly 98 distinct strings. It defines protection; Checked
does not. Use the actual rows and IDs returned by the applicable resolver.

| Position | DatabaseItemSuffix |
|---|---|
| 1 | _REL_DT_RUN |
| 2 | _REL_DT_YTD |
| 3 | _REL_DT_ITD |
| 4 | _REL_TU_DT_RUN |
| 5 | _REL_TU_DT_YTD |
| 6 | _REL_TU_DT_ITD |
| 7 | _REL_NOCB_DT_RUN |
| 8 | _REL_NOCB_DT_YTD |
| 9 | _REL_NOCB_DT_ITD |
| 10 | _REL_NOCB_TU_DT_RUN |
| 11 | _ASG_DT_RUN |
| 12 | _GRP_DT_ITD |
| 13 | _GRP_DT_RUN |
| 14 | _GRP_DT_YTD |
| 15 | _GRP_TU_DT_ITD |
| 16 | _GRP_TU_DT_RUN |
| 17 | _GRP_TU_DT_YTD |
| 18 | _ASG_ITD |
| 19 | _ASG_NOCB_RUN |
| 20 | _ASG_QTD |
| 21 | _ASG_RUN |
| 22 | _ASG_TU_ITD |
| 23 | _ASG_TU_QTD |
| 24 | _ASG_TU_RUN |
| 25 | _ASG_TU_YTD |
| 26 | _ASG_YTD |
| 27 | _GRP_TU_QTD |
| 28 | _GRP_TU_RUN |
| 29 | _GRP_TU_YTD |
| 30 | _REL_BD_RC_TDPTD |
| 31 | _REL_ITD |
| 32 | _REL_NOCB_ITD |
| 33 | _REL_NOCB_RUN |
| 34 | _REL_NOCB_TU_RUN |
| 35 | _REL_PAYMENT |
| 36 | _REL_PAYSLIP |
| 37 | _REL_QTD |
| 38 | _REL_RUN |
| 39 | _REL_TPP_PAYMENT |
| 40 | _REL_TPP_PAYSLIP |
| 41 | _REL_TU_ITD |
| 42 | _REL_TU_PAYSLIP |
| 43 | _REL_TU_QTD |
| 44 | _REL_TU_RUN |
| 45 | _REL_TU_YTD |
| 46 | _REL_YTD |
| 47 | _TRM_ITD |
| 48 | _TRM_MTD |
| 49 | _TRM_NOCB_ITD |
| 50 | _TRM_NOCB_PTD |
| 51 | _TRM_NOCB_RUN |
| 52 | _TRM_QTD |
| 53 | _TRM_RUN |
| 54 | _TRM_TU_ITD |
| 55 | _TRM_TU_MTD |
| 56 | _TRM_TU_QTD |
| 57 | _TRM_TU_RUN |
| 58 | _TRM_TU_YTD |
| 59 | _TRM_YTD |
| 60 | _GRP_TU_PY_DYNPRD |
| 61 | _ASG_EE_ITD |
| 62 | _ASG_MTD |
| 63 | _ASG_PTD |
| 64 | _ASG_TU_MTD |
| 65 | _ASG_TU_PTD |
| 66 | _REL_MTD |
| 67 | _REL_PTD |
| 68 | _REL_TU_MTD |
| 69 | _TRM_PTD |
| 70 | _ASG_RC_ITD |
| 71 | _ASG_RC_RUN |
| 72 | _ASG_TU_RC_MTD |
| 73 | _ASG_TU_RC_QTD |
| 74 | _ASG_TU_RC_RUN |
| 75 | _ASG_TU_RC_YTD |
| 76 | _ASG_RC_YTD |
| 77 | _REL_RC_ITD |
| 78 | _REL_RC_MTD |
| 79 | _REL_NOCB_RC_RUN |
| 80 | _REL_NOCB_TU_RC_RUN |
| 81 | _REL_RC_PAYSLIP |
| 82 | _REL_RC_PTD |
| 83 | _REL_RC_QTD |
| 84 | _REL_RC_RUN |
| 85 | _REL_TU_RC_MTD |
| 86 | _REL_TU_RC_PAYSLIP |
| 87 | _REL_TU_RC_QTD |
| 88 | _REL_TU_RC_ITD |
| 89 | _REL_TU_RC_RUN |
| 90 | _REL_TU_RC_YTD |
| 91 | _REL_RC_YTD |
| 92 | _TRM_RC_ITD |
| 93 | _TRM_RC_PTD |
| 94 | _TRM_RC_RUN |
| 95 | _TRM_TU_RC_MTD |
| 96 | _TRM_TU_RC_QTD |
| 97 | _TRM_TU_RC_RUN |
| 98 | _TRM_TU_RC_YTD |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLHR.CHECK_RELEASE | decision | 2 | design_enforcement | passed->CLHR.INPUT;failed->CLHR.RELEASE_BLOCKED | CLHR.LOOKUP_RELEASE | stop | Apply only the Release gate rule: compare five verified numeric components of the selected target's current releaseVersion against (11, 13, 27, 1, 0), inclusively. Unknown/invalid/failed evidence or a lower release blocks execution; a readiness override cannot bypass this gate. |
| CLHR.PREFLIGHT | step | 15 | design_enforcement | passed->CLHR.LOOKUP_AVAILABLE;failed->CLHR.ISSUES | CLHR.INPUT | stop | Apply Preflight rules only: pending-target change confirmation before resolver dispatch. Required input scope is owned by CLHR.INPUT. Preserve accepted state when waiting for a decision. |
| CLHR.REQUIRED_INCLUSION | step | 310 | design_enforcement | passed->CLHR.DEFAULTS;failed->CLHR.ISSUES | CLHR.DEPENDENCIES | stop | Create only: apply the Required inclusion rule for returned protected-suffix Balance Dimensions before default Display Name initialization. Other operations pass without initializing their selections. |
| CLHR.DESIGN | step | 330 | design_enforcement | passed->CLHR.OUTPUT;failed->CLHR.ISSUES | CLHR.DEFAULTS | stop | Apply After resolution rules relevant to the operation, using completed lookup evidence and current proposed state. Do not apply Create initialization to Edit or require irrelevant collections for reads. |
