# Transaction Account Definitions Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Owning application | Exact ApplicationShortName; any supplied application name/ID must agree with its canonical target result | Block unresolved application | Use the verified short-name lookup. Numeric IDs are validation evidence, not substitutes for portable application short names in FSM CSV | Header and scoped detail operations | resolve_tad_application |
| Header create identity and text | ApplicationShortName, AccountDefinitionCode, AccountDefinitionTypeCode=C, Name and AmbContextCode=DEFAULT under the current FSM specification | Block missing required identity/text or a conflicting owner/context | Apply the declared custom owner and DEFAULT context before required-value checks; preserve portable fields without adding REST numeric IDs | New custom FSM definition | |
| Existing target | ApplicationId, AmbContextCode, AccountDefinitionTypeCode, AccountDefinitionCode and returned item navigation | Block missing or ambiguous saved identity | Resolve exact target before an existing-target update or detail lookup | Existing header or saved-parent detail operation | find_tad_definition |
| Detail slot and rule | Exact portable parent keys, AccountTypeCode, FlexfieldSegmentCode, SegmentRuleApplicationShortName, SegmentRuleTypeCode, SegmentRuleCode | Block incomplete portable tuple | Resolve account type and rule independently; retain numeric resolved rule-application ID as validation evidence and preserve the FSM parent-reference columns | FSM detail create/replacement | resolve_tad_account_rule |
| COA-specific migration | ChartOfAccountStrInstCode plus flexfield context | Block unresolved intended COA | Resolve exact target structure instance; generic definitions may omit COA | FSM COA-specific import | resolve_tad_coa |
| Translation | Language, SourceLang, Name and optional Description in exported child structure | Block incomplete requested translation | Preserve supplied language keys and intended text | FSM translation migration | |

## Field Validation

For an FSM import, use the final native ZIP at `approvedArtifactPath` in the
persisted task-routed Data Loader preflight. Evaluate the package during the
file-based Task Hook rule execution before building the approval preview.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Final FSM upload package | Require the project artifact reference and its preparation or export evidence for the selected task, target and operation. Verify that the ZIP bytes being inspected match the persisted preflight archiveSha256. Reconcile the members, keys and values in those bytes with the intended change and applicable FSM contract. Block preview for missing evidence, a mismatch or unexpected data | Every FSM import, during Task Hook validation | |
| Accounting context | Default omitted AmbContextCode to DEFAULT and reject a conflicting non-DEFAULT value; do not require a context attribute on a rule response that does not expose one | All TAD operations | |
| Code format | Require AccountDefinitionCode to match [A-Z][A-Z0-9_]{0,29}; no leading digit, silent truncation or fabricated replacement | New definition | |
| Text lengths | Require Name up to 80 characters and optional Description up to 240; preserve intended text and language | Header or translation text supplied | |
| Rule and slot fields | SegmentRuleCode and FlexfieldSegmentCode are at most 30 characters; SegmentRuleTypeCode is one character; require complete replacement rule tuple | Detail create/replacement | |
| Parent identity preservation | Reconcile the exact application/context/owner/code and account-type/segment slot before preparing a change. Preserve existing identity keys and reject any proposed key move | Existing-target FSM operation | find_tad_definition |
| Existing-key description and rule update | Preserve ApplicationShortName, AmbContextCode, AccountDefinitionTypeCode and AccountDefinitionCode. For rule replacement keep AccountTypeCode and FlexfieldSegmentCode fixed and require the full replacement SegmentRuleApplicationShortName, SegmentRuleTypeCode and SegmentRuleCode tuple. A missing or blank rule tuple is invalid | Description update or replacement of a rule on an existing slot | find_tad_definition |
| Scoped update package comparison | Compare the proposed native package with the verified populated baseline before preview. Restrict it to the selected parent and its owned rows and retain the declared members, metadata and column order. Allow only the approved differences. For a description and rule update, limit them to Description, any qualified translation projection and the replacement rule tuple. For a qualified blank-to-populated COA update, change only the parent ChartOfAccountStrInstCode and preserve every other business field. Preserve the saved name and all unrelated assignment and translation business values. Reject missing or duplicate baseline slot keys, extra rows, unintended changes and a package with no effective change | Existing-key description update, rule replacement or qualified COA update | find_tad_definition |
| Server-owned fields | Do not invent service-owned status or audit values. FSM templates may include service-managed fields; retain their declared package layout and supported service-supplied values rather than applying REST field-exclusion rules to CSV | FSM create/update | |
| Duplicate input slots | Require one detail per AccountTypeCode/FlexfieldSegmentCode pair under a definition; reject conflicting repeated assignments | Multi-detail input | |
| New definition using an existing definition's assignments | Bind every imported detail to the new parent identity. Compare its account type, segment, rule application, rule owner and rule code with the selected source assignment. For a generic definition keep the chart of accounts blank. Include only the new definition and its intended rows in the native package | Create using an existing definition as the assignment source | find_tad_definition |
| Portable FSM fields | Preserve exported definition/translation/detail shape; use owning ApplicationShortName and independently resolved SegmentRuleApplicationShortName, and ChartOfAccountStrInstCode when applicable | FSM migration | resolve_tad_application |
| FSM archive scope | The verified template has XLA_TAB_ACCT_DEF.csv, XLA_TAB_ACCT_DEF_TRANSLATION.csv, XLA_TAB_ACCT_DEF_DETAIL.csv and ASM_SETUP_CSV_METADATA.xml. Preserve exact column names, parent-prefixed references, hierarchy and package metadata. Use the actual current FSM template rather than an internal representation. For populated exports verify intended definitions/assignments, export scope and Include Seed Data setting | FSM package validation | find_tad_definition |
| Numeric target remapping | Current CSV headers use ApplicationShortName, SegmentRuleApplicationShortName and ChartOfAccountStrInstCode. Resolve and compare target IDs through declared reads, but do not inject ApplicationId, SegmentRuleApplId or source numeric COA IDs into portable CSV columns | FSM package preparation | resolve_tad_application |
| Unused REST registration controls | Reject TadLookupKey, TadDetailLookupKey, TadRestItemKey and TadDetailRestItemKey as additions to this FSM CSV contract. No REST business-object registration, DAT discriminator or REST loader sample is required by the selected mode | FSM package preparation | |
| Read versus import contract | Successful REST metadata, header and child reads establish only those validation reads. Validate import shape through the current FSM template/specification and selected core.data-loader FSM workflow; do not require untested direct REST writes | FSM preparation | inspect_tad_rest_contract |
| Template/spec evidence | A completed template export and valid header-only ZIP prove template retrieval and shape only; they do not prove populated export selection, imported row success or write authorization | Export/import result assessment | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Header create | Exact scoped code and name duplicate evidence required | Resolve existing state before design checks; never convert a duplicate create silently into update | find_tad_definition |
| Existing detail operation | Exactly one saved parent and selected slot required | Retain returned navigation and exact identity; do not substitute a first row | find_tad_definition |
| FSM import with different numeric IDs | Portable codes must resolve in target | Require target application, COA and rule-application identities rather than copying source IDs | resolve_tad_coa |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAD.VALIDATE_INPUT | decision | 10 | validate_input | valid->TAD.APPLY_DEFAULTS;invalid->TAD.HANDLE_ISSUES | none | stop | Validate supplied shape and intended operation. For FSM imports verify the final ZIP against the persisted preflight digest and reconcile its contents with the project artifact evidence, FSM contract and intended change during Task Hook validation before preview. Check required resolved values after declared defaults and lookups |
