# Intercompany Transaction Type Input Validation

Scope: task reads/comparison and native FSM create, explicit existing-record
update, enable/disable, and standard or multitier definitions with supported
template evidence. This rule set does not authorize submission. Transaction
types have their own keys and fields; organization association rules do not apply.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and environment scope | Exact task, explicit read/create/update intent and selected project/environment; active Run Book for import | Block dependent execution | Resolve through implementation router and the selected core workflow; a read does not authorize import | Every request | |
| Native FSM source | Authorized exported task XML and both original CSV files, including header-only unmodified objects | Block preview | Validate captured source against the same-task contract | Every import | resolve_intercompany_fsm_import_contract |
| Definition | Nonempty TrxTypeCode and TrxTypeName plus explicit supported processing and flow choices | Block affected row | Obtain business inputs; preserve original names/case without truncation | Create | resolve_intercompany_processing_decisions |
| Existing-record selection | Exact existing code, uniquely resolving name or verified existing internal ID, plus explicit changed business fields | Block update, not read lookup | Resolve identity and complete target baseline; resolved code is retained internally and a new generated ID is never requested | Update, enable or disable | resolve_existing_intercompany_transaction_type |
| Optional translations | Supported parent code, Language, SourceLang and explicit translated values | No translation row required when omitted | Preserve the template member; validate supplied child records | Translation rows requested | resolve_intercompany_translation_contract |
| Optional DFF values | Context and only the enabled segments exposed by the same-task template, with deployed metadata | No DFF input required when omitted | Validate supplied fields against deployed metadata; missing metadata blocks only applicable requests | DFF input supplied | resolve_intercompany_flexfield_metadata |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Code and name | Code maximum 15, name maximum 25, description maximum 240; reject whitespace-only required identities and oversize values. Do not silently uppercase, trim, truncate or generate a code from the name | Each populated field; preserve omitted update fields from baseline | |
| CSV schema | Match original headers and metadata; preserve UTF-8, quoting, row width, number/date formats and parent-qualified child keys | Each package | resolve_intercompany_fsm_import_contract |
| Main flags | EnabledFlag, ManualApproveFlag, AllowInvoicingFlag accept evidenced Y/N representation; validate supplied literal values here and route business choices to the owning resolver | Supplied values or prepared retained values | resolve_intercompany_processing_decisions |
| Other flags | VatTaxableFlag and AllowInterestAccrualFlag have observed Y/N/blank values; never map a user decision to blank. DFFTransferFlag has only blank evidence; MasterIntercoTrxFlag has blank/Y evidence, which does not establish N encoding. Require additional same-task evidence before assigning unobserved values | Any additional flag supplied | resolve_intercompany_fsm_import_contract |
| Identifiers and audit values | Validate authoritative retained technical values against Database Shape Validation; never request generated keys/audit/version values from the user or copy another record's values into a create. Confirm service-managed handling from the same-task contract | Create and update | resolve_intercompany_fsm_import_contract |
| Translations | Preserve FUN_INTERCO_TRANSACTION_TYPE.TrxTypeCode as the child parent key, Language and SourceLang. Keep header-only translation CSV when no child rows are imported; preserve authoritative omitted translations for updates | Translation member | resolve_intercompany_translation_contract |
| No invented Disabled field | Reject unknown fields; disabling uses EnabledFlag=N only when the user requests it | Input mapping | |
| Conversion-type input shape | Accept a nonblank text UserConversionType or internal ConversionType / ConversionTypeId as lookup input, preserving exact text including numeric-looking codes. Lookup-only inputs are not extra CSV columns; preserve the original same-task header contract | Conversion type supplied; do not require it when omitted | |

## Database Shape Validation

Reviewed against Oracle's 26D FUN_TRX_TYPES_B and the accessible 25D
FUN_TRX_TYPES_TL reference on 2026-10-28. These bounds supplement same-task
template evidence; database columns are never a CSV schema or import-default
contract. Target length semantics and stricter application rules take precedence.

| Field or Field Family | Database Shape | Validation Rule | Missing or Invalid Behavior |
|---|---|---|---|
| TRX_TYPE_ID | NUMBER(18), primary key | Exact decimal integer; retain as text or exact integer | Generated create handling is internal and must follow the same-task import contract; reject fabricated/conflicting existing IDs |
| TRX_TYPE_CODE | Required VARCHAR2(15), unique | Nonblank code within bound; retain original key on update | Block missing create code or key mutation |
| MANUAL_APPROVE_FLAG, ENABLED_FLAG, ALLOW_INVOICING_FLAG, VAT_TAXABLE_FLAG, ALLOW_INTEREST_ACCRUAL_FLAG, DFF_TRANSFER_FLAG, MASTER_INTERCO_TRX_FLAG | Nullable VARCHAR2(1) | One character when supplied; use only independently evidenced encodings | Nullability supplies no default or blank-to-No meaning |
| EXCHANGE_RATE_TYPE | Nullable VARCHAR2(30) | Bound applies only to a supported internal-code mapping; use the conversion resolver | Do not serialize an unverified label as code |
| ATTRIBUTE_CATEGORY; ATTRIBUTE1 through ATTRIBUTE15 | Nullable VARCHAR2(30); VARCHAR2(150) each | Check storage bounds and deployed segment metadata | Missing metadata blocks supplied DFFs; do not copy Organizations' twenty-segment family |
| ATTRIBUTE_NUMBER1 through ATTRIBUTE_NUMBER5 | Nullable NUMBER | Finite exact Oracle-compatible decimal, preserving precision | Reject NaN, infinity, invalid numbers and rounding |
| ATTRIBUTE_DATE1 through ATTRIBUTE_DATE5 | Nullable DATE | Valid calendar/time through seconds in the template's supported format | Reject impossible dates, fractional seconds or unhandled zones |
| CREATED_BY, LAST_UPDATED_BY; LAST_UPDATE_LOGIN | VARCHAR2(64); nullable VARCHAR2(32) | System-managed; validate retained values without user overrides | Never prompt for create audit values |
| CREATION_DATE, LAST_UPDATE_DATE; OBJECT_VERSION_NUMBER | TIMESTAMP; NUMBER(9) | Retain supported existing timestamp precision and exact version; never fabricate or increment | Do not infer a create version or timestamp default |
| TL LANGUAGE, SOURCE_LANG; TRX_TYPE_NAME; DESCRIPTION | Required VARCHAR2(4) language keys; VARCHAR2(25); VARCHAR2(240) | Validate requested translations and supported parent/language identity | The 25D TL bounds are reference evidence; verify target compatibility before import |

## Shape and Bulk Semantics

| Case | Required Handling |
|---|---|
| Missing versus explicit null | Track omission separately from requested clearing. Preserve existing omitted values on update; nullable storage does not prove FSM clearing semantics. Required business identity cannot be cleared |
| Numeric fidelity | Never convert IDs, versions or DFF decimals through binary floating point; preserve leading zeros in textual codes and distinguish numbers from identifier strings |
| Character lengths and empty text | Enforce the target's character/byte semantics without truncation. Follow template null encoding; never emit literal None/null/NULL accidentally |
| Batch uniqueness | Reject repeated parent codes and duplicate parent-code/language child tuples, including conflicting create/update rows for one code; report affected row references before preparation |
| Parent/child scope | Every populated translation has a submitted or authoritatively verified existing parent under the selected template relationship; do not invent IDs or unrelated child records |
| Mixed operations | Record operation and field differences per code; preserve source/member provenance and requested row order. Skip verified identical records; remove unrelated baseline data. Core decides supported batching and artifact grouping |
| Supplied files and tables | Runbooks/Core normalize conversational, table, CSV, XLSX or native-package inputs only through supported Core intake. This task owns validation, not a new file converter or workbook generator |
| Changed source | Resolve names, references and retained update values before final capture. A changed captured row requires a fresh source/preflight and new Core preview; never patch a live frozen package |

## UI, REST and FSM Mapping Boundaries

| Input or Representation | Required Handling |
|---|---|
| Enabled, Manual Approval and Allow Invoicing | Accept explicit business choices; use the selected CSV's evidenced flag encoding. REST booleans and CSV strings are separate representations |
| Multitier/master flow | The observed CSV field is MasterIntercoTrxFlag; the REST field is MasterIntercompanyTrxFlag. Preserve each contract's exact name and map only with verified task evidence |
| Conversion selection | Use the verified name/code pair from resolve_intercompany_conversion_type; serialize the column actually present in the selected template |
| Technical and display fields | Database TRX_TYPE_ID, REST TrxTypeId and exported natural/parent keys are not interchangeable column names. Name-only existing selection may resolve the code, but a create needs an explicit business code |
| Organization UI rules | Organization short code, legal entity, business units, balancing associations and organization-specific error codes have no transaction-type mapping and are not additional required inputs |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Conversion-type name or internal code is supplied | Requires verified conversion-type reference evidence | Resolve through the declared conversion-type lookup before readiness | resolve_intercompany_conversion_type |
| Any flexfield attribute is populated | Conditional deployed metadata validation | Validate supplied context/segments; do not block omission | resolve_intercompany_flexfield_metadata |
| Update, enable or disable requested | Requires exact existing identity and complete retained-value baseline | Resolve comparison and explicit changed fields; native usage checks follow the disclosure/eligibility gate | resolve_existing_intercompany_transaction_type |
| Multitier requested | Requires explicit flow intent and accepted template representation | Validate the master-flow setting without borrowing organization-only fields | resolve_intercompany_processing_decisions |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICT_INPUT | step | 10 | validate_input | success->ICT_LOOKUPS;failure->ICT_ISSUES | none | stop | Validate applicable read/create/update identity, field shape, bulk rows and optional translation/DFF input; reject unsupported delete, key rename or rate maintenance |

## Sources

- Same-task exported XML and CSV schema as documented in ora_reference_lookups.md.
- Manage Intercompany Organizations conversion-type contract copied through ora_reference_lookups.md; conversion input is optional and requires lookup evidence when supplied.
- [Oracle 26C LOV attributes](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-intercompanytransactiontypeslov-get.html): code/name/description bounds; this read-only schema does not define import requiredness.
- [Oracle 26D CSV editing](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html): preserve package members and formats.
- [Oracle 26D base-table reference](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/funtrxtypesb-9810.html) and [25D translation-table reference](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/funtrxtypestl-8408.html). Latest accessible base-table source is 26D; a 26D TL page was not found. No transaction-type code-source inspection or live schema verification is claimed.
