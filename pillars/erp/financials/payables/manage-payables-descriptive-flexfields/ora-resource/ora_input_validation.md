# Payables DFF Input Validation

Sources: enclosing task SKILL.md; core/fusion-api/apps-common/descriptive-flexfields/
references/validations.md and references/descriptive-flexfields.md.
Input omissions eligible for documented defaults are resolved before final checks.
Business policy belongs to ora_design_enforcement.md.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and environment | Confirmed target environment; positive task sequence; AP_MANAGE_PAYABLES_DESCRIPTIVE_FLEXFIELDS / Manage Payables Descriptive Flexfields; Financials XLE_FINANCIALS_JUR; Payables FIN_PAYABLES_DEPLOYED | Stop with input_validation | Obtain calling workflow context; do not choose another task | Initial input check | |
| Requested scope | Business object and create/update intent; global segment, context or context-sensitive segment specification; supplied identities if known | Request the missing intent or scope | DFF code may remain unknown until baseline candidate selection | Initial input check | |
| Alternative baseline evidence | Supplied current setup-page evidence for the selected task/environment; Payables application default 200 and mapped DFF, observation time and assignment coverage as defined in ora_reference_lookups.md | Derive parent fields from SKILL.md without browser navigation or a technical metadata questionnaire; request only missing current scope/assignment evidence; do not require an exported DFF row as an input field | Pass supplied evidence to resolve_payables_dff_baseline; business acceptance is owned by ora_design_enforcement.md | Selected DFF rows omitted from current export and alternative evidence is used | resolve_payables_dff_baseline |
| Segment design | Name, SegmentCode, SegmentIdentifier, ColumnName, ValueSetCode, Prompt, DisplayType, SequenceNumber; resolved Data Type; exact parent ContextCode for context-sensitive segments | Block candidate ZIP; show pending fields | Apply only documented omitted-value defaults; request unresolved decisions | Final design and candidate validation for each changed segment | |
| Context design | Name, ContextCode, ContextIdentifier; selected DFF/application identity; additional required fields from authoritative task format | Block candidate ZIP | Preserve exact existing row for update or resolve a reviewed new context | Final design and candidate validation for each changed context | |
| Candidate format | Nonempty valid task ZIP; exact-case ASM_SETUP_CSV_METADATA.xml; authoritative CSV members/headers; actual required native parent rows and every child foreign-key group, including context/usage/page parents | Block Data Loader handoff | Compare against current task export and report failing member/row/field | Final candidate validation, including supplied ZIP | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Required text and identity | Require nonblank resolved names, codes, identifiers, column, value set, prompt and display control as applicable; update must match one exact existing identity | Final validation | |
| SequenceNumber | Require a positive integer, reject malformed baseline sequence evidence and enforce uniqueness in the global or exact named-context scope | Resolved design and final ZIP | |
| API name and code syntax | Validate supported task syntax, length, reserved words and uniqueness; reject invalid derived identifiers without stripping or truncating; preserve update identity unless supported change requested | Resolved design and final ZIP | |
| DisplayType codes | Primary: TEXT_BOX, DATE_TIME, CHECKBOX, TEXT_AREA, LOV, DROP_DOWN_LIST, POP_UP_LIST, RADIO_BUTTON_GROUP, STATIC_URL, INPUT_SEARCH, HIDDEN. Secondary accepted when explicitly supplied: COLOR, DYNAMIC_URL, MULTI_SELECT_LOV, RICH_TEXT_EDITOR. Require task-format support and value-set compatibility; preserve exact code | Requested segments | |
| DisplayType compatibility | DATE_TIME only for Date; CHECKBOX only for Number; reject incompatible choice and request a valid selection | Requested segments | |
| Parent keys and candidate integrity | Run scripts/prepare_native_parents.py before capture; recheck native parent-row presence and every child parent key against captured sources after capture. Check DFF/application agreement, context links, export-preserved or SKILL.md-derived parent Name/Description/Delimiter, declared CSV fields and unchanged unrelated rows; Data Type is a blueprint value and becomes a CSV header only if the authoritative format declares it | Final candidate ZIP | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.INPUT | step | 10 | validate_input | valid->PDFF.BASELINE;blocked->PDFF.ERROR | none | stop | Check initial task, environment and requested scope groups;permit only documented defaultable omissions |
| PDFF.CANDIDATE | step | 70 | validate_input | valid->PDFF.HANDOFF;blocked->PDFF.ERROR | PDFF.DESIGN | stop | Reapply final required groups and field checks to reviewed design and exact candidate ZIP;require value-set and design results still applicable to these exact bytes |
