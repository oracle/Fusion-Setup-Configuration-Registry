# Design enforcement

Unlabelled restrictions below are conservative FSCR policy. Oracle documents the electronic-invoice storage reservation in [Set Up UBL 2.1 XML Transaction Delivery](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/xml-ubl-2-1-transaction-delivery-and-final-printing.html).

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Isolate task intent | Restrict changes to financial information on the resolved existing legal entity |
| 2 | Review supplied input and source mapping | Require exact target, parent key, supplied financial values, conditional required context and applicable mapping/reference evidence; no before-state prerequisite |
| 3 | Apply product constraints | Protect reserved financial columns; restrict submitted rows and populated changes to authorized setup |
| 4 | Return validation result | Return applicable rule results to Task Hook; preview, approval and execution remain outside this validation graph |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every financial change | Error | resolve_legal_entity_financial_parent | Missing/ambiguous parent or wrong parent identity | Resolve exactly one existing legal entity; route parent creation separately | No automatic parent creation |
| Native parent country context | Error | resolve_financial_owner_evidence | Existing legal country or compatible native mapping is unresolved, TerritoryShortName is blank/invalid, or supplied country carriers conflict | Fill the exact validated existing-country short name before preview. LeInformationContext and country-code columns do not substitute. Do not require optional GeographyCode or TerritoryCode when TerritoryShortName is valid | Encode established parent context only; no country change |
| Package changes parent legal identity, employer/payroll status, registrations, addresses, reporting units, tax profiles or ledger setup | Error | | Changes exceed this task's financial scope | Use the owning setup workflow and its own package, references and gates | No implicit related changes |
| Any financial segment | Error | | Mapping, actually required supplied input or native representation is missing; a known native conflict exists; multiple submitted rows target the same parent | Resolve mapping and duplicates before preview | No guessed codes or row merging |
| Preferred Electronic Invoice Delivery Method | Error | | LeInformation16 is repurposed, the requested option lacks a source-backed mapping, or known applicable native metadata contradicts the mapping | Reserve XLE_ENTITY_PROFILES.LE_INFORMATION16 for electronic-invoice behavior. For XML delivery along with PDF generation, use the source-backed mapping below; reject unknown options instead of guessing their codes. | Only an explicit source-backed value change |
| Receivables Transaction Completion | Error | | Requested label/code is outside the explicit compatible mapping below, the global field maps elsewhere, or current native metadata conflicts | Use LeInformation17 and the exact tax-authority approval code. Do not substitute transaction-source completion controls, a boolean or an option index. | Only an explicit compatible mapped change |
| Deletion, parent rename, context replacement or clearing | Error | | Destructive/unsupported semantics lack an exact compatible native contract and separate authorized scope | Stop; do not translate omission into deletion or blank into clearing | No |
| Repeated nonempty intent | Information | | No blocker solely because the requested value may already exist | Process the submitted rows normally; do not infer a no-op without state evidence. Header-only input is the separate zero-row no-op. | No synthetic change |

Source-backed mapping: map the explicitly requested XML delivery along with PDF generation option to LeInformation16=ORA_XML_WITH_PDF. The current product guide establishes the field and purpose; the [25D AR_DOCUMENT_TRANSFERS_V query](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/ardocumenttransfersv-7687.html) supplies the literal consumed for the combined XML/PDF branch. This mapping is an FSCR authoring conclusion from those two sources. A current-release view topic and deployment-matched source revision are not established; do not present this as live target acceptance or a universal enum. Require LeInformation16 in the fresh native template with compatible datatype and no known conflicting customization/required context. Absence of a separate deployed-value lookup alone is not a blocker for this source-backed option; let the native import enforce target constraints and retain any actual failure. Never default or enable the option without explicit intent, and do not claim downstream invoice delivery was tested.

The financial task uses only its exact-task template-only export route. Configuration-definition discovery and parent dependency reads may use the separate DFF and qualified scoped Manage Legal Entity owner handoffs declared in reference lookups, with their normal gates and explicit scope. Those receipts do not authorize copying an owner package, unrelated rows or unrequested business values into the financial import. Never initiate a financial-task data/baseline/readback export or direct the user to Fusion UI. Missing required input, unsupported clearing and known native conflicts return precise issues. Blank unrequested optional cells alone do not block an ordinary submitted-row import.

## Receivables completion native mapping

| Requested value | Native field | Stored value |
|---|---|---|
| Tax authority approval required | LeInformation17 | ORA_AR_TAX_AUTH_APPR_REQD |
| Tax authority approval not required | LeInformation17 | ORA_AR_TAX_AUTH_APPR_NOT_REQD |

These are native CSV mappings, distinct from a published Oracle enum list or deployment-matched implementation source. Their applicability requires the exact-task template to expose LeInformation17 as a compatible string field and the current financial DFF contract to identify its global Receivables Transaction Completion segment, LE_INFORMATION17, with value set ORA_AR_TRX_TAX_AUTH_CONTROL storing AR_LOOKUPS.lookup_code. Keep authoring provenance in the project; do not obtain a populated financial export or open Fusion UI during normal skill execution to rediscover these mappings. Current conflicting configuration or a native rejection blocks the affected change; a complete empty Common, Standard, Generic or static lookup view alone does not contradict this AR_LOOKUPS-backed contract. Accept either listed label or its exact code, preserve explicit intent, and reject other values unless a declared supported resolver establishes them. Do not default a blank field to either choice, interpret omission as not required, or claim that import processing proves downstream transaction-completion behavior.

## Configuration and reference safeguards

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Requested custom/context field | Error | resolve_financial_field_contract | Requested field is disabled/read-only, ambiguously mapped, outside the selected context or lacks an exact native header | Resolve current configuration automatically through its owner before declaring a mapping gap; never hardcode a tenant custom prompt | Only an unambiguous supported mapping |
| Reference-valued segment | Error | resolve_financial_reference_value | Stored key, eligibility or uniqueness remains unresolved and no explicit compatible source-backed mapping applies | Use the actual stored identifier and applicable predicates. Show the supplied value and resolved native value in preview | Translate only a unique eligible reference or apply an explicitly declared compatible mapping |
| Value-set definition | Error | resolve_financial_value_set | Requested value violates its applicable datatype/length/format or a proven reference restriction | Keep storage and value-set checks distinct; do not apply character numeric-looking range metadata as a length limit | No silent truncation/coercion |
| Currency | Error | resolve_financial_reference_value | Supplied currency lacks positive supported eligibility evidence | XLE_CURRENCIES can allow enabled and disabled currency rows when CurrencyFlag is Y. Do not claim enabled-only is an Oracle rule when the actual predicate includes both. Preferred-currency absence does not prove global absence. | No synthetic currency creation |
| Specialized calendar/supplier-site/parent context | Error | resolve_financial_owner_evidence | A genuinely required reference/context lacks the exact owner receipt | Preserve configured ID semantics and return the exact owner handoff. Do not block an unrelated optional-field update. | No cross-task mutation |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_legal_entity_financial_parent | Every parent row | Exact validated parent identity | ora_reference_lookups.md |
| resolve_financial_field_contract | Requested field needs configured interpretation | Applicable writable field/context and exact native mapping | ora_reference_lookups.md |
| resolve_financial_value_set | Requested mapped segment references a value set | Complete current validation definition | ora_reference_lookups.md |
| resolve_financial_reference_value | Requested field is reference-valued | Unique eligible native stored code or ID, or a compatible explicit mapping; preserve the supplied input for preview | ora_reference_lookups.md |
| resolve_financial_owner_evidence | Specialized conditional dependency needs an owner | Exact same-target parent/reference receipt | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LEFI.DESIGN | step | 50 | design_enforcement | passed->LEFI.VALIDATED;blocked->RETURN_ISSUES | LEFI.DEFAULTS | stop | Before returning financial validation results |
