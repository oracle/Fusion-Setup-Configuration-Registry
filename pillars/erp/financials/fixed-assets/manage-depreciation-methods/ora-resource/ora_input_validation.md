# Input Validation

Database names identify design concepts only. The current same-task FSM metadata
must establish import field names. Keep internal identifiers out of chat previews.

UI Name identifies METHOD_CODE; UI Description identifies NAME. Use the supplied
UI Name as the method-code selector and keep Description separate. Resolve BOSS
property names only from the supported target view contract.

## Creation Scope

This pass supports creating new definitions and verifying an exact existing
match as a no-op. An existing-method update, delete or addition of rate/formula
details stops before lookup or packaging as out of scope; no update-eligibility
claim is made. If comparison discovers missing requested details on an existing
parent, return the same scope restriction instead of preparing an amendment.
The deferred update contract must not block an independent create request.

Creation capability is evaluated per definition, not inferred from a globally
ready graph. Calculated, Table and Flat use the proven same-task members;
Formula additionally requires the complete approved source below. Production's
import-batch mapping is still unproven in the inspected seven-member export,
which contains no Production record. Return an actionable unsupported-mapping
block for Production until a completed same-task Production specimen or an
Oracle mapping contract proves its batch. Do not invent a Calculated-batch
substitution, asset capacity, or production transaction.

Oracle recommends planning and testing company formulas before business use
(Implementing Assets).
This creation workflow imports the approved formula as supplied and verifies the
saved definition. Supplied or requested calculation examples use Formula
Calculation Checks in ora_reference_lookups.md; standalone local tests do not
create/import a method. Local results and Fusion Test Formula results remain
separate. A Fusion calculation-test receipt is not an import prerequisite.
Actual/parsed expression generation requires a supported parser and is not inferred
from the displayed formula. Production batch mapping remains a separate limitation.

The 26D Units of Production guidance
explains usage-based depreciation, not this task's FSM batch mapping.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Existing-method mutation | Return out-of-scope and stop before live calls; do not silently create a replacement | Update or delete requested | |
| Formula creation evidence | Require approved displayed/actual/parsed expressions; do not derive Oracle engine expressions from user text | Formula create | resolve_method_formula_design |
| Formula calculation examples | Recover only referenced test inputs and supplied expected rates; validate each through Formula Calculation Checks. Do not treat a local result or missing expected rate as a Fusion test pass | Samples supplied or local calculation validation requested | resolve_formula_calculation |
| Flexfield creation evidence | Discover ordinary DFF requirements through the shared definition export; validate configured required fields and optional supplied values using Method DFF Resolution | Every new definition and immutable create-ZIP validation; regional fields only when a regional context is supplied | resolve_method_flexfield_design |

## Required Client Inputs

| Input | Required When | Validation |
|---|---|---|
| Name / Method Code | Every definition | Supply one exact code; UI Name maps to Method Code, not Description. |
| Description | Optional on create | Preserve supplied text; otherwise use ora_defaulting_rules.md. |
| Reference Data Set | Every definition after defaulting | Preserve the supplied set name. When omitted, apply the Reference Data Set default in ora_defaulting_rules.md. Resolve the selected set in the target; do not replace an explicit selection. |
| Method Type | Every definition | Select Calculated, Table, Flat-rate, Formula, or Production; do not infer it from Name. |
| Calculation Basis | Selected type requires it | Use supported Cost or NBV; verify the exact target encoding. |
| Definition fields | Every definition | Supply only fields in the selected FSM Definition Field Matrix row. |
| Life | Life-based design | Supply consistent years/months or explicit total whole months. |
| Rates or formula | Requested scope includes method details | Supply selected-type details with explicit units and the approved formula source when applicable. |
| Depreciable Basis Rule | Supplied for Flat-rate only | Validate the exact fixed UI label through resolve_depreciable_basis_rule. For another method type, report that this field is not applicable; do not request it or invent an ID. |
| Execution context | Every runtime request | Use confirmed target/action from the project/runbook; export-only discovery skips create inputs. |

## Calculated Life Intake

For a Calculated method, resolve the life unit before asking for a missing count.
Use the business choices **Life in Months** and **Life in Periods**; the former
corresponds to the UI's Life in years and months option.

| Supplied input | Next action |
|---|---|
| Neither a unit nor a life amount | Ask: Should this method use Life in Months or Life in Periods? After the choice, ask only for the positive whole count in that unit. |
| A life amount without a unit | Ask which of the two units applies to the supplied amount; retain the amount and do not ask for it again. |
| Life in Months selected, amount absent | Ask: How many months should this method use? Also accept explicit years and residual months. |
| Life in Periods selected, amount absent | Ask: How many periods should this method use? |
| Explicit total months or years/months | The unit is resolved to months. Validate and normalize the supplied amount; do not repeat the unit question. |
| Explicit periods | The unit is resolved to periods. Preserve the count unchanged; do not repeat the unit question or convert it to calendar months. |
| Conflicting units or inconsistent amounts | Identify the conflict and request correction before lookup or packaging. |

Do not choose a life unit from the method name, a prior method's design, or the
UI's initial selection when the request provides no unit. Do not ask about life
for method types where it is not applicable. Follow Life Normalization below
only after the unit and amount are resolved.

## DFF Input Intake

Preserve supplied method-header and Flat-rate-row contexts and segment values
separately. Discover configured requirements through resolve_method_flexfield_design
even when DFF input is omitted. Recover values from the current request before
asking only for missing required business values; use segment prompts and the
affected method or rate pair. Do not ask the customer for a technical field design.
The successful empty-export outcome and definition/value checks belong to
Method DFF Resolution in ora_reference_lookups.md.

## FSM-Supported Client Choices

### Immediate Invalid-Value Rejection

Reject overlength codes, inconsistent life, unsupported type/basis, duplicate
rate coordinates, invalid numeric types, and incompatible annuity options as
soon as received. Do not truncate, rename, guess units, or perform a live lookup
to hide invalid input. Repeat checks on final normalized rows before packaging.

| Field | Allowed Client Choices | Applies When |
|---|---|---|
| Method Type | Calculated, Table, Flat-rate, Formula, Production | Every definition; Production import-batch mapping remains unestablished |
| Calculation Basis | Cost, NBV | Target-supported type/basis combination |
| Life | Nonnegative whole years; residual months 0 through 11; positive total | Month-based life |
| Prorate periods per year | Supported positive whole number | Table method |
| Applicable flags | Explicit Yes/No business choice; verify CSV string encoding | Selected type/export supports the field |
| Annuity | Formula subtype only | Formula header contains Annuity Method |
| Rate units | Explicit percentage/fraction convention | Any supplied rate; no silent conversion |

## Technical Identifier Validation

The FSM identity is Method Code, Life in Months, Reference Data Set; MethodId is not an input
header. Keep numeric IDs and technical keys internal. Apply Field-by-Field
Validation for code and description limits and report passed, failed, or
unresolved results. Do not copy ValueSetIdentifier or PascalCase derivation rules.

For explicit month-based life, total months = 12 × years + residual months.
Five years and zero months becomes 60; four years and six months becomes 54.
This arithmetic is a representation conversion, not a default useful life.
Use [Life Normalization](ora_reference_lookups.md#life-normalization) for the
local Python check. An explicit Calculated period count is stored unchanged
in LifeInMonths with UseLifeInPeriodsFlag Y; it is not a month count to convert.
Do not supply a life for Flat-rate or Production merely to fill a nullable column.

## FSM Definition Field Matrix

Ask only for fields in the selected row and applicable explicit customer options.
An irrelevant field stays blank unless approved design or proven target metadata
requires it. A header-only template does not establish flag literals/rate units.
Use the CSV mappings in ora_reference_lookups.md when the current schema supports
them; populated target examples are not required.

| Method Type | Calculation Basis | Required definition fields |
|---|---|---|
| Calculated | Cost | Name; set; positive life in the selected month/period unit; applicable supported flags. No invented FA_RATES rows. |
| Table | Supported selected basis | Name; set; life; prorate-period count; approved Year/Period Placed in Service/Rate matrix. Table header plus rate-service member. |
| Flat-rate | Supported selected basis | Name; set; Basic Rate/Adjusting Rate pairs; explicit units; proven Adjusted Rate handling. Flat header plus qualified child. |
| Formula | Supported selected basis | Name; set; life when required; approved displayed/actual/parsed expressions. Formula header plus qualified child. |
| Formula / Annuity | Supported annuity design | Formula fields plus applicable Annuity Method; book/category enablement is a separate workflow. |
| Production | Target-supported production design | Name; set; supported header fields. Production batch mapping is unresolved: resolve mapping before readiness; no asset capacity/production transactions. |

## Field and Cross-Field Checks

### Field-by-Field Validation

Use business-friendly labels for each field. Exact export column names and parent
mappings belong to Business Fields and Export Mapping in ora_reference_lookups.md.
A header-only export supplies no existing values, required/nullability rules,
flag literals, rate units, context definitions or populated date examples.
Do not infer those contracts from a column's presence or XML type.

| Check | Applies When | Validation |
|---|---|---|
| Method Code | Method definitions and applicable table-rate rows | Text. Required exact code; preserve case and leading zeros. Documented length 12 applies after target mapping is confirmed. |
| Life in Months | Method definitions and applicable table-rate rows | Whole number. Whole months; positive for life-based methods. Require equality with supplied components. Flat life is a true empty field in the verified create profile; retain that representation and never invent zero. Other subtype representations require their own target evidence. |
| Reference Data Set | Method definitions and applicable table-rate rows | Text. Accept the selected set after target verification. Resolve its exact target code internally; do not derive it from the display name. Resolver: resolve_method_reference_set. |
| Depreciate in Year Retired | Applicable method definitions | Text. Applicable retirement-year choice only; encode with the verified per-field serialization profile; a header-only template alone is insufficient. Resolver: resolve_method_export_metadata. |
| Straight-Line Method | Method definitions | Calculated: fixed Yes, serialize StlMethodFlag as YES. Flat-rate, Formula and Production: fixed No, serialize as NO only through a supported subtype mapping. These UI controls are disabled; never offer an override. Reject a conflicting explicit value before lookup or packaging. Table: control is enabled, default No, accept explicit Yes or No and serialize as YES / NO. Production import mapping remains unresolved. Resolver: resolve_method_export_metadata. |
| Method Type | Method definitions and applicable table-rate rows | Text. Supported mapping CALCULATED, TABLE, FLAT, FORMULA, PRODUCTION; require selected batch compatibility. Production batch mapping is TBD. Rate-service value must agree with its parent. Resolver: resolve_method_export_metadata. |
| Calculation Basis | Applicable method definitions | Text. Cost or NBV business selection; exact CSV code and supported type/basis combination require target evidence. Resolver: resolve_method_export_metadata. |
| Prorate Periods per Year | Method definitions and applicable table-rate rows | Whole number. Positive whole number for table design; supported count and rate-service agreement with parent are required. Not a depreciation-calendar period count. |
| Description | Applicable method definitions | Text. Description, distinct from UI Name / Method Code. Preserve supplied text; documented length 80 applies after target mapping is confirmed. |
| Created By | Every applicable definition and detail row | Text. Apply Audit-Field Defaults for Created By. No fabricated user, timestamp, spaces or null text. XML type is string; template establishes no populated format. |
| Creation Date | Every applicable definition and detail row | Date and time. Apply Audit-Field Defaults for Creation Date. No fabricated user, timestamp, spaces or null text. XML type is dateTime; template establishes no populated format. |
| Last Updated Date | Every applicable definition and detail row | Date and time. Apply Audit-Field Defaults for Last Updated Date. No fabricated user, timestamp, spaces or null text. XML type is dateTime; template establishes no populated format. |
| Last Updated By | Every applicable definition and detail row | Text. Apply Audit-Field Defaults for Last Updated By. No fabricated user, timestamp, spaces or null text. XML type is string; template establishes no populated format. |
| Last Update Login | Every applicable definition and detail row | Text. Apply Audit-Field Defaults for Last Update Login. No fabricated user, timestamp, spaces or null text. XML type is string; template establishes no populated format. |
| Additional Information Fields 1 through 15 | Method definitions and flat-rate details; each has its own context | Text. Apply the resolved per-owner field map independently to every configured segment: length, format, requiredness and allowed values. Do not infer business labels from column numbers. Exact individual column mappings belong to Business Fields and Export Mapping. Resolver: resolve_method_flexfield_design. |
| Additional Information Context | Method definitions and flat-rate details; each has its own context | Text. Require exact enabled target context when flexfield values are requested; template supplies no context codes, requiredness or value-set rules. Use the resolved shared definition and exact enabled context code. Resolver: resolve_method_flexfield_design. |
| Polish Adjusted Calculation Basis | Applicable method definitions | Text. Require applicable Polish design and supported choice; explicit nonblank encoding must come from the current field profile; omitted values follow applicable create policy. Resolver: resolve_method_export_metadata. |
| Depreciable Basis Rule | Flat-rate method definitions only | Client input is an exact fixed display label validated by resolve_depreciable_basis_rule. DeprnBasisRuleId is an internal whole-number import field; its selected-label mapping must be established by resolve_method_export_metadata. Never substitute calculation-basis text or a UI option token for that ID. |
| Exclude Salvage Value | Applicable method definitions | Text. Applicable salvage-exclusion choice only; do not infer from Cost/NBV. Use the verified per-field serialization profile; unsupported explicit values require new target evidence. Resolver: resolve_method_export_metadata. |
| Delete Request | Applicable method definitions | Text. Reject a requested deletion in this create/update workflow. Header presence does not establish safe N/false/blank encoding; unresolved marker serialization blocks packaging. Resolver: resolve_method_export_metadata. |
| Use Life in Periods | Applicable method definitions | Text. Require supported explicit life-in-periods design; do not reinterpret Life in Months as a period count. Use the verified per-field serialization profile; do not apply another flag's literals. Resolver: resolve_method_export_metadata. |
| Disabled | Applicable method definitions | Text. Distinguish Enabled from Disabled; invert only the business meaning with a proven target encoding. Omitted create value follows Create Blank Defaults; a supplied nonblank value requires its own target encoding evidence. Resolver: resolve_method_export_metadata. |
| Guarantee Rate Method | Applicable method definitions | Text. Require applicable guarantee-rate design; do not infer from the presence of Guarantee Rate. Use the verified per-field serialization profile; do not apply another flag's literals. Resolver: resolve_method_export_metadata. |
| Japan Impairment Calculation Basis | Applicable method definitions | Text. Require applicable Japan design and supported choice; explicit nonblank encoding must come from the current field profile; omitted values follow applicable create policy. Resolver: resolve_method_export_metadata. |
| Annuity Method | Formula method only | Text. Formula only; reject enabled annuity on other types. The internal N/null non-Formula behavior does not authorize adding this column to other CSVs. Require Formula-specific nonblank encoding evidence when explicitly enabled; do not infer it from other flags. Resolver: resolve_method_export_metadata. |
| Formula Parent Method Code | Formula details | Text. Must equal Method Code of its own formula method definition parent, including proven null-life representation. Retain this qualified column name; do not use the other subtype prefix. Resolver: resolve_method_child_configuration. |
| Formula Parent Life in Months | Formula details | Whole number. Must equal Life in Months of its own formula method definition parent, including proven null-life representation. Retain this qualified column name; do not use the other subtype prefix. Resolver: resolve_method_child_configuration. |
| Formula Parent Reference Data Set | Formula details | Text. Must equal Reference Data Set of its own formula method definition parent, including proven null-life representation. Retain this qualified column name; do not use the other subtype prefix. Resolver: resolve_method_child_configuration. |
| Formula Actual Expression | Formula details | Text. Do not assume identical to Formula Displayed Expression. Documented length 4000 requires target confirmation; require the actual expression from the approved design; no local engine-expression generation. Resolver: resolve_method_formula_design. |
| Formula Displayed Expression | Formula details | Text. Preserve approved expression. Documented length 4000 requires target confirmation; require matching approved representations. Resolver: resolve_method_formula_design. |
| Formula Parsed Expression | Formula details | Text. Accept only output from proven supported parsing or exact eligible existing value. Documented length 4000 requires target confirmation; require the parsed representation from the approved design. Resolver: resolve_method_formula_design. |
| Original Rate | Formula details | Decimal number. Finite decimal if applicable; explicit units and approved formula design required. No substitution from another rate field. Resolver: resolve_method_child_configuration. |
| Revised Rate | Formula details | Decimal number. Finite decimal if applicable; explicit units and approved formula design required. Do not copy Original Rate automatically. Resolver: resolve_method_child_configuration. |
| Guarantee Rate | Formula details | Decimal number. Finite decimal if applicable; explicit units and compatible guarantee-rate design required. Do not infer from Guarantee Rate Method. Resolver: resolve_method_child_configuration. |
| Flat-Rate Parent Method Code | Flat-rate details | Text. Must equal Method Code of its own flat-rate method definition parent, including proven null-life representation. Retain this qualified column name; do not use the other subtype prefix. Resolver: resolve_method_child_configuration. |
| Flat-Rate Parent Life in Months | Flat-rate details | Whole number. Must equal Life in Months of its own flat-rate method definition parent, including proven null-life representation. Retain this qualified column name; do not use the other subtype prefix. Resolver: resolve_method_child_configuration. |
| Flat-Rate Parent Reference Data Set | Flat-rate details | Text. Must equal Reference Data Set of its own flat-rate method definition parent, including proven null-life representation. Retain this qualified column name; do not use the other subtype prefix. Resolver: resolve_method_child_configuration. |
| Basic Rate | Flat-rate details | Decimal number. Finite decimal with explicit units; validate each basic/adjusting pair without guessing fraction versus percentage. Resolver: resolve_method_child_configuration. |
| Adjusting Rate | Flat-rate details | Decimal number. Finite decimal with explicit units and association with Basic Rate; no implicit zero adjustment. Resolver: resolve_method_child_configuration. |
| Adjusted Rate | Flat-rate details | Decimal number. Require a finite value consistent with the Adjusted Rate derivation in Standard Defaults and the verified serialization profile; do not duplicate the derivation or assume importer calculation. Resolver: resolve_method_export_metadata. |
| Period Placed in Service | Table-rate details | Whole number. Positive integral coordinate within the selected Prorate Periods per Year; unique with Year within its parent. |
| Table Rate | Table-rate details | Decimal number. Finite decimal with explicit units; validate approved matrix coverage. No universal 100-percent-sum constraint. Resolver: resolve_method_child_configuration. |
| Year of Asset Life | Table-rate details | Whole number. Positive integral year of asset life, not a calendar year; within approved life/schedule scope. |

### Cross-Field and Batch Checks

| Check | Applies When | Validation |
|---|---|---|
| Rate-source enumeration | A method type is supplied | Map Calculated to CALCULATED, Table to TABLE, Flat-rate to FLAT, Formula to FORMULA, and Units of Production to PRODUCTION. Do not invent other rate-source values. |
| Calculation basis | Calculation basis is required | Accept documented Cost or NBV business choices; serialize only the exact target-supported code. A named depreciable basis rule is a separate selection. |
| Life components | Month-based life is supplied | Require nonnegative integral years and months; normalize months to 0 through 11 when years/months are supplied, with a positive total for life-based methods. If total months and components are both supplied, require equality. FA_METHODS documents a four-digit life precision; confirm target limits. |
| Table coordinates | Table methods | Require integral positive year-of-life and period coordinates, period within the selected prorate-period count, unique coordinates, and numeric rates. Distinguish fiscal year of asset life from a calendar year label. |
| Rate units | Any rate input | Keep customer percentage versus fraction units explicit. No silent multiplication/division by 100 and no blanket 100-percent sum rule for NBV/table designs; target serialization and approved schedule determine interpretation. Resolver: resolve_method_child_configuration. |
| Formula representation | Formula methods | FA_FORMULAS distinguishes displayed, actual, and parsed expressions, each documented at length 4000. Do not require the user to manufacture Oracle's parsed expression or infer one from SQL. Resolver: resolve_method_child_configuration. |
| Flags | Optional method flags supplied or required by target metadata | Collect only applicable retirement-year, straight-line, salvage-exclusion, disabled, guarantee-rate, Japan/Poland, life-in-periods, and annuity options. Serialize each from current task metadata; do not assume Y/N and YES/NO are interchangeable. |
| Multiple methods | A table/file contains multiple methods | Validate each code/life/set group independently and associate child rows with one parent. Report conflicting duplicates and row-level errors before any package is approved. |
| Production import mapping | A Production method would be imported | No supported Production batch mapping is established. Obtain explicit target-supported mapping before package readiness; do not assume the Calculated batch accepts PRODUCTION. Resolver: resolve_method_export_metadata. |

## Invalid Definition Response

For an invalid combination, explain the exact conflict before any proposal,
live lookup, package, or Fusion action. Show each supported correction path and
the next applicable validation; do not infer a replacement type, life, rate,
formula, basis, or identity.

For example, annuity enabled on a Table method is incompatible: keep Table and
remove annuity, or explicitly select Formula and supply its required design.
Revalidate the customer's selection rather than changing it automatically.

When valid input is incomplete, render Definition Proposal Preview from
ora_defaulting_rules.md with new depreciation method when Name is absent and
Required for unresolved fields. Request only missing inputs, then stop before
lookup/package/import. Export-only discovery uses the shared exporter directly.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEPM.VALIDATE_INPUT | decision | 10 | validate_input | valid->DEPM.LOOKUP_REFERENCE_SET;missing_required_input->DEPM.REQUEST_REQUIRED_INPUT;invalid->DEPM.HANDLE_INPUT | none | stop | Every create/validation request; reject update/delete as out of scope before any lookup. Export-only discovery bypasses this graph. |
| DEPM.REQUEST_REQUIRED_INPUT | step | 15 | validate_input | stopped->DEPM.ISSUES | none | stop | Missing required inputs with otherwise compatible selections; render Definition Proposal Preview and request only missing inputs. No lookup/package/import. |
