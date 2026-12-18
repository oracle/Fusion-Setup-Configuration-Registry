# Invoice method input validation

Input checks validate supplied shape and required information. Target choice eligibility, classification mappings and identity resolution belong only to the named resolvers in ora_reference_lookups.md. Keep accepted lookup values in that owning resource rather than repeating them here. Its maintained invoice classification catalogue is the approved product-classification authority; it never establishes a target-owned method identity or current editable state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.IM.INPUT | step | 10 | validate_input | valid->PJB.IM.IDENTITY;issues->PJB.IM.ERROR | none | stop | Any requested preparation |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request identity | Exact environment/project, operation and method name; invoice discriminator I | IM_INPUT_REQUIRED | Ask for missing business intent; do not trim, case-fold or invent a name | Any operation | |
| Method design | Classification, status, intercompany purpose and assignment mode | IM_INPUT_REQUIRED | Collect explicit choices and apply only documented conditional defaults | Create or requested change | |
| Rate sources | Separate labor and nonlabor schedule types | IM_INPUT_REQUIRED for either missing value | Collect both values | Rate Based | |
| Configurator assignment | Configurator name, processing order, transaction, event type and parent calculation level | IM_INPUT_REQUIRED identifying each missing field | Collect the intended child and parent values | Process Configurator Based child | |
| Language intent | Requested language, source language and text | IM_INPUT_REQUIRED | Identify requested language scope; preserve other rows | Explicit text/translation request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Parent text limits | Name required, parent width 50; Description at most 240. Translation Name required width 30; Language/SourceLang required width 4. Native package names are capped at 30 by the required translation member; never truncate | Supplied parent or translation fields | |
| Flag representation | Status/intercompany and child status use Y/N, one character; child status required | Supplied flags | |
| Classification representation | Code width 30. Pass the supplied code or label to the named resolver for accepted invoice classifications and mappings | Supplied classification | resolve_invoice_method_choices |
| Mode/level representation | Code widths 30. Pass each supplied code or label to the named resolver for current assignment-mode and calculation-level choices | Supplied mode or level | resolve_invoice_method_choices |
| Rates representation | Both code fields width 30. Pass the separate labor and nonlabor values to the named resolver for current choices and eligibility | Supplied rate sources | resolve_invoice_rate_sources |
| Child widths | Extension reference name width 30; configurator/event reference names width 240; TransactionCode and stored TransactionType width 30; optional non-advertised transaction description width 2000 | Supplied child fields | |
| Order representation | Require positive whole digits. Reject zero, negative, fractional and nonnumeric input; no extra numeric maximum or lexical 1.0 normalization established by decimal storage | Configurator child | |
| System fields | Do not accept fabricated identifiers, audit values, version values or an adjustment indicator override. Exclude non-advertised transaction description from native preparation | Any preparation | |
| Explicit native presence | Every native parent must include nonblank supported assignment type. Required Name/Flag/Class elements and expected nonempty parent root must exist; no root is not successful completion | Supported native preparation | |
| Complete batch input | Validate every row and retain its source row number and exact requested identity. Collect all established input errors; one invalid row rejects the entire proposal before upload. Do not skip rows, infer a valid subset or reuse preceding-row values | Any multi-parent preparation | |
| Duplicate batch identities | Reject repeated exact invoice parent keys, duplicate parent-language keys and orphan joins. Preserve exact supplied names; business collision policy is owned by ora_design_enforcement.md | Any multi-parent preparation | resolve_invoice_method_state |
| Configurator group cardinality | Supported ordinary Amount/Rate configurator creates require one through ten distinct eligible configurators per parent, with unique positive whole processing orders. Reject eleven or more before upload. Count each parent separately and retain its complete native assignment/language groups; do not cap the whole archive at ten child rows | Configurator create preparation | resolve_invoice_billing_configurator |

## Native member contracts

Use these to validate a supported native package. Bind the actual target template and original metadata before preparation; stop on a release/schema mismatch rather than silently adding, dropping or reordering fields.

| Member | Exact header order | Identity and interpretation |
|---|---|---|
| ORA_PJB_BILLING_METHOD.csv | BillMethodFlag, BillMethodName, ActiveFlag, BillTypeClassCode, BillMethodDesc, IntercompanyMethod, LaborRateTypeCode, NlRateTypeCode, AsmFlag, CalculationLevelCode, MethodCfgType | Invoice parent key is BillMethodFlag=I plus exact BillMethodName. AsmFlag is a native control field, not a customer-selected business value. Blank exported values do not establish create defaults or update preservation |
| ORA_PJB_BILLING_ASSIGNMENTS.csv | ORA_PJB_BILLING_METHOD.BillMethodFlag, ORA_PJB_BILLING_METHOD.BillMethodName, BillingExtensionName, ActiveFlag, ProcessingOrder, TransactionCode, Name, EventTypeName, EventAdjustFlag | Both dotted columns join the exact parent. Name is the configurator reference, not the method name. Native preprocessing resolves extension/configurator names before assignment-key reconciliation. EventAdjustFlag is derived from the eligible selected event and is not an override |
| ORA_PJB_BILLING_METHOD_TRANSLATION.csv | ORA_PJB_BILLING_METHOD.BillMethodFlag, ORA_PJB_BILLING_METHOD.BillMethodName, Language, BillMethodName, BillMethodDesc, SourceLang | Dotted columns identify the parent; unprefixed BillMethodName is translated text. Match language rows by resolved parent plus Language; preserve SourceLang relationships and independent translations |

Each member is UTF-8 comma-separated CSV with quoted fields handled by a CSV parser, including embedded commas, quotes and line breaks. Require unique headers and the exact number of cells per row. Retain a header-only child member as empty observed data; do not convert it into a delete instruction. The original ASM metadata owns member order, hierarchy and XML paths. Validate every dotted parent join before assessing any child. Reject orphaned or duplicate identities instead of relying on the converter to skip, collapse or misassociate them.

## Bulk input

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Explicit per-parent values | Every parent supplies its own supported nonblank MethodCfgType, invoice discriminator, name, classification, status, intercompany choice and deliberate remaining fields. Never carry a previous row's working value or treat blank rates as preserve instructions | Supported bulk native operations | resolve_invoice_method_choices |
| Operation shape | Derive each parent operation and supported profile from the business request and manifest matrix; persist both explicitly before native preparation. Customers supply business intent, not technical profile identifiers. Ask only if that intent is ambiguous; reject an unsupported combination and stop if the prepared binding is missing or inconsistent | Bulk native preparation | |

## Assigned create input

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Parent and child groups | Require the workflow-derived operation/profile identifiers, explicit class/mode/status/intercompany/rates/level, complete native parent columns and expected child and translation groups | Assigned create preparation | |
| Explicit child serialization | Populate all nine native assignment columns deliberately. Preserve exact resolved extension, status and parent joins; use the assignment-specific TransactionCode rules below. Reject duplicate child keys or orphan joins | Nonempty supported create profiles | resolve_invoice_billing_extension |
| Required percentage child TransactionCode | Serialize TransactionCode as deliberately blank for the resolved required Percent Complete or Percent Spent invoice extension. Keep ActiveFlag Y and inapplicable order/configurator/event/adjustment fields blank. This rule applies only to that corresponding required child under a new supported percentage parent; it does not clear an existing assignment or apply to an optional ordinary fee | Required percentage create child | resolve_invoice_billing_extension |
| Ordinary fee child TransactionCode | Serialize explicit BILLING_EVENT, including an optional ordinary fee under a percentage parent; leave inapplicable order/configurator/event/adjustment fields blank. Classify each child by its resolved role, never copy the required percentage child value onto other rows | Ordinary fee create child | resolve_invoice_billing_extension |
| Configurator child TransactionCode | Require explicit BILLING_EVENT together with exact resolved extension, active status, positive whole unique order, exact configurator/event names and derived adjustment flag. A blank percentage value is never a configurator default | Configurator create child | resolve_invoice_billing_extension |
| Per-parent rate and language presence | Each Rate Based parent supplies both separate rate fields regardless of assignment mode. Every parent has complete resolved installed-language rows and deliberate SourceLang joins; no previous-row inheritance or sample language codes | Supported assigned create preparation | resolve_invoice_method_languages |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Existing name/reference needs target confirmation | Pending until complete actual evidence exists | Invoke the selected resolver; do not convert missing technical capability to invalid input | resolve_invoice_method_state |
| Reader unavailable or incomplete | Block the affected automated check | Report implementation-owned capability gap and dependent checks Not assessed | resolve_invoice_method_state |
