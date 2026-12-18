# Payables DFF Input Validation

Sources: enclosing task SKILL.md; core/fusion-api/apps-common/descriptive-flexfields/
references/validations.md and references/descriptive-flexfields.md.
Input omissions eligible for documented defaults are resolved before final checks.
Business policy belongs to ora_design_enforcement.md.
The import field rules below also use the 26D FSM validation report's
declarative rules from the ATGPF Flex-Model.jar context and segment entities.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and environment | Confirmed target environment; positive task sequence; AP_MANAGE_PAYABLES_DESCRIPTIVE_FLEXFIELDS / Manage Payables Descriptive Flexfields; Financials XLE_FINANCIALS_JUR; Payables FIN_PAYABLES_DEPLOYED | Stop with input_validation | Obtain calling workflow context; do not choose another task | Initial input check | |
| Requested scope | Business object and create/update intent; a global segment, context or context-sensitive segment specification, or a header-only update | Request the missing intent or scope | DFF code may remain unknown until baseline candidate selection | Initial input check | |
| Header-only update | One or more documented Payables DFFs with explicit Description or Delimiter update intent. Description may be a replacement, explicit clear, seed restore, or an update using the saved UI value when no text is supplied | Resolve missing exact DFF selection, requested Delimiter, or required saved evidence | Verify each registered parent. Context, segment, column, sequence, display control and value-set inputs are unnecessary | Only DFF header fields are changing | resolve_payables_dff_parent_metadata |
| Create-only empty-export eligibility | Unambiguous request to add a new global segment or create a new context for one documented Payables object. The request may include sensitive segments whose exact parent context is created in the same candidate | Request missing operation, scope or object selection | Evaluate export eligibility automatically through resolve_payables_dff_baseline. Explicit first-time wording is optional. Use the regular baseline workflow for existing contexts and updates | Selected DFF has zero assignments in the current task export | resolve_payables_dff_baseline |
| Alternative baseline evidence | Supplied current setup-page evidence for the selected task/environment; Payables application default 200 and mapped DFF, observation time and assignment coverage as defined in ora_reference_lookups.md | Request missing current scope or assignment evidence; do not require an exported DFF row as an input field | Pass supplied evidence to resolve_payables_dff_baseline; business acceptance is owned by ora_design_enforcement.md | Selected DFF rows omitted from current export and alternative evidence is used | resolve_payables_dff_baseline |
| Segment design | Name, SegmentCode, SegmentIdentifier, ColumnName, ValueSetCode, Prompt, DisplayType, SequenceNumber; resolved Data Type; exact parent ContextCode for context-sensitive segments | Block candidate ZIP; show pending fields | Apply only documented omitted-value defaults; request unresolved decisions | Final design and candidate validation for each changed segment | |
| Context design | Name, ContextCode, ContextIdentifier; selected DFF/application identity; additional required fields from authoritative task format | Block candidate ZIP | Preserve exact existing row for update or resolve a reviewed new context | Final design and candidate validation for each changed context | |
| Candidate format | Nonempty valid task ZIP; exact-case ASM_SETUP_CSV_METADATA.xml; authoritative CSV members and headers with the optional root Description projection; actual required native parent rows and every child foreign-key group, including context/usage/page parents | Block Data Loader handoff | Compare against current task export and report failing member/row/field | Final candidate validation, including supplied ZIP | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Required text and identity | Require nonblank resolved names, codes, identifiers, column, value set, prompt and display control as applicable; update must match one exact existing identity | Final validation | |
| SequenceNumber | Require a positive integer, reject malformed baseline sequence evidence and enforce uniqueness in the global or exact named-context scope | Resolved design and final ZIP | |
| API name and code syntax | Validate supported task syntax, length, reserved words and uniqueness; reject invalid derived identifiers without stripping or truncating; preserve update identity unless supported change requested | Resolved design and final ZIP | |
| DisplayType codes | Primary: TEXT_BOX, DATE_TIME, CHECKBOX, TEXT_AREA, LOV, DROP_DOWN_LIST, POP_UP_LIST, RADIO_BUTTON_GROUP, STATIC_URL, INPUT_SEARCH, HIDDEN. Secondary accepted when explicitly supplied: COLOR, DYNAMIC_URL, MULTI_SELECT_LOV, RICH_TEXT_EDITOR. Require task-format support and value-set compatibility; preserve exact code | Requested segments | |
| DisplayType compatibility | DATE_TIME only for Date; CHECKBOX only for Number; reject incompatible choice and request a valid selection | Requested segments | |
| BIEnabledFlag | Require the native BIEnabledFlag column on included segment rows. Accept only Y or N for new or explicitly changed flags. Preserve an observed blank on an unchanged existing flag | Resolved design and final native global, context-sensitive and context selector segment CSVs | |
| Checkbox fields | For a global or context-sensitive segment using CHECKBOX, require both CheckboxCheckedValue and CheckboxUncheckedValue in the native row. Do not infer either value. The matching required-value rules are FND_DF_GLB_SEG_CHECKED_VAL_REQ (FND-2603) and FND_DF_SEG_CHECKED_VAL_REQ (FND-2604) | Final design and final native segment CSV | |
| DisplayWidth | When supplied, require a positive numeric DisplayWidth for global, context-sensitive and context selector rows. Require it on context-sensitive segment rows using STATIC_URL (FND-2693) | Final design and final native segment CSV | |
| Default and derivation fields | For global and context-sensitive segments, a populated nonconstant DefaultType requires DefaultValue (FND-2839, FND-2848). For the context selector, any populated DefaultType requires DefaultValue (FND-2610). When ReadOnlyFlag and RequiredFlag are both Y, require a populated DefaultType or DerivationValue for global and context-sensitive segments (FND-2926, FND-2949), and a populated DefaultValue or DerivationValue for the context selector (FND-2611) | Final design and final native segment CSV, using the authoritative member role | |
| Parent keys and candidate integrity | Run scripts/prepare_native_parents.py before capture; recheck native parent-row presence and every child parent key against captured sources after capture. Check DFF/application agreement, context links, resolved parent fields, declared CSV fields and unchanged unrelated rows; Data Type is a blueprint value and becomes a CSV header only if the authoritative format declares it | Final candidate ZIP | |
| DFF header Description | Include the column and metadata when at least one selected DFF requests a Description update. Validate one text value up to 240 characters per included parent. Use an explicit value or the exact saved UI value. An observed blank is valid. Block packaging if a required saved value is unavailable. If no selected DFF requests a Description update, omit the column and metadata entirely | Blueprint and final candidate ZIP | resolve_payables_dff_parent_metadata |
| DFF header Delimiter | Require one nonblank character for an explicitly requested replacement. Reject clear requests, null, empty text and whitespace-only values before packaging. Treat an omitted replacement as a request to preserve the saved value. Preserve the native Delimiter column and metadata | Blueprint and final candidate ZIP | resolve_payables_dff_parent_metadata |

Resolve native row roles from the task format and reference keys. A context
selector and a context-sensitive segment use different model rules. If a
selected option requires a companion field missing from the authoritative
format, report the format mismatch and stop without adding a column.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.INPUT | step | 10 | validate_input | valid->PDFF.BASELINE;blocked->PDFF.ERROR | none | stop | Check task, environment and requested scope;accept an explicit header-only Description or Delimiter update or the applicable context and segment scope |
| PDFF.CANDIDATE | step | 70 | validate_input | valid->PDFF.HANDOFF;blocked->PDFF.ERROR | PDFF.DESIGN | stop | Apply format and field checks to the captured native CSVs and metadata before approval;verify parent Description column and metadata against the package-wide request;check each included Description against its explicit value or exact saved UI evidence;verify Delimiter and segment BIEnabledFlag match the reviewed design where applicable;enforce the header-only row policy when applicable;require applicable design and value-set results for these exact bytes;for an assumed empty baseline require only the reviewed creates and their required native parent rows |
