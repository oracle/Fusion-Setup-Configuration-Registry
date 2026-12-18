# Manage Products Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPR.INPUT | step | 10 | validate_input | valid->MPR.IDENTITY;invalid->MPR.ISSUES | none | stop | Required inputs, supplied types/lengths, candidate consistency and native file shape only |

Initial validation checks supplied input and file shape only. Reference existence,
eligibility, language installation, current-product identity and target uniqueness
are deferred to Fusion FSM's business layer; no reference query runs here.

## CSV Column Intent Resolution

Resolve business wording to a field before resolving its value. Names, codes,
descriptions and ordinary wording in any language are accepted when context
identifies one intended field. Each actual native CSV column has one row below.
Preserve the acquired CSV header order even when metadata lists attributes in a
different order. Parent-reference names and translated names are separate fields.

| CSV Column | User Intent |
|---|---|
| PJT_PROJECT_PRODUCT.csv.ProductName | Main product name of the requirement-owning product. Keep current and requested names separate for a name change; apply Product Name Change Policy in ora_defaulting_rules.md before serialization. |
| PJT_PROJECT_PRODUCT.csv.ProductCode | Product code and native migration matching identity for the requirement-owning PJT product; this is not an SCM item number. Preserve supplied case and text. An existing product-code change is an invalid unsupported operation for this task. |
| PJT_PROJECT_PRODUCT.csv.ProductDesc | Product description or explanatory text; separate from its display name and product-family description. |
| PJT_PROJECT_PRODUCT.csv.ProductFamilyCode | Native product-family code. Preserve a supplied code; for name-only input apply Native Representation Boundary in ora_reference_lookups.md. |
| PJT_PROJECT_PRODUCT_TRANSLATION.csv.PJT_PROJECT_PRODUCT.ProductName | Relationship reference to the parent product, not the translated display name. Preserve the exact header and prefix. During a name change, its cell value follows the qualified native parent-binding contract; do not assume it must contain either the old or the new name. |
| PJT_PROJECT_PRODUCT_TRANSLATION.csv.Language | Native code for this translation language. Preserve supplied code; a display name needs established native representation, not a guessed value. |
| PJT_PROJECT_PRODUCT_TRANSLATION.csv.ProductDesc | Product description in the selected translation language. |
| PJT_PROJECT_PRODUCT_TRANSLATION.csv.ProductName | Product name displayed in the selected translation language; keep separate from the main product name and parent reference. Change only the explicitly selected translated names under Product Name Change Policy. |
| PJT_PROJECT_PRODUCT_TRANSLATION.csv.SourceLang | Source language for this translated row; it need not equal Language. |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request context | Exact task, selected target, create/update intent, product details | MPR.INPUT_MISSING | Collect genuinely missing business facts once | Every request | |
| Product code | ProductCode | MPR.INPUT_MISSING | Supply the intended code; do not invent it or derive it from a name | Product create or identity selection | |
| Product name | ProductName | MPR.INPUT_MISSING | Supply the intended product name | Product create; complete update carrier | |
| Product-family choice | Native ProductFamilyCode or business selector | MPR.INPUT_MISSING only when business choice absent | Apply the reference resource representation boundary before serialization | Every product | |
| Preservation context | Supplied code and established original/current/requested values | Unknown comparisons remain Not assessed | Hold only unsafe update serialization; no initial target query | Update serialization or later verification | |
| Name-change context | Unchanged ProductCode, current and requested main names, affected translation-name scope and established before-state | MPR.INPUT_MISSING for absent business intent; MPR.EXECUTION_UNSUPPORTED for an unqualified native binding | Apply Product Name Change Policy in ora_defaulting_rules.md; do not infer translation propagation | Product-name change | |
| Translation context | PJT_PROJECT_PRODUCT.ProductName parent reference, Language and SourceLang | MPR.INPUT_MISSING for genuinely missing language choice | Require native representation; parent reference and translated name stay distinct | Translation requested | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Product code | Required string, maximum 30 characters; preserve case/text without silent truncation or forced uppercasing | Supplied ProductCode | |
| Product name | Required string, maximum 80 characters | ProductName, including translated name | |
| Name-change intent | A name change is distinct from a product-code change. Retain current and requested names and explicit language scope separately; validate supplied types and lengths without a target-reference or uniqueness query | Product-name change | |
| Description | Optional string, maximum 1000 characters; no silent truncation | ProductDesc, including translations | |
| Family code | Required native string, maximum 30 characters; check the code after established mapping, not the unresolved display name. Do not query existence | Supplied or established native ProductFamilyCode | |
| Candidate duplicates | Detect repeated product codes and conflicting names within the proposed source; identify affected rows instead of keeping the first | Multiple products | |
| Identity representation | Preserve supplied code; do not substitute a similar name or source numeric ID. Native matching occurs in Fusion | Supplied source | |
| Language shape | Separate nonempty native strings, maximum 4 characters after established name mapping. No membership, installation or eligibility query | Translation requested | |
| No fabricated fields | No Boolean or date input is established for this product definition. Do not add Y/N choices, effective dates, source-system IDs or SCM attributes | Every request | |
| Presence states | Preserve original/requested/current states separately. An explicit description-clear request is valid business intent; apply Description Presence Policy in ora_defaulting_rules.md to distinguish preserve, clear and ambiguous input before preparing its candidate | Update or explicit clearing | |
| Native package shape | Require the exact two declared header-bearing native members and ASM_SETUP_CSV_METADATA.xml when preparing the complete task package. Validate by actual CSV order, not metadata attribute order; keep metadata and task ownership intact | FSM source preparation | |

## Native CSV Contract

The acquired task-bound template contains header-only members; it establishes
schema, not a successful import or current business data. All nine columns below
have string type. Preserve these exact native headers and field counts.

| Member | Exact Header Order | Columns |
|---|---|---|
| PJT_PROJECT_PRODUCT.csv | ProductName,ProductCode,ProductDesc,ProductFamilyCode | 4 |
| PJT_PROJECT_PRODUCT_TRANSLATION.csv | PJT_PROJECT_PRODUCT.ProductName,Language,ProductDesc,ProductName,SourceLang | 5 |

The main metadata attribute list starts with ProductCode, but the actual CSV
starts with ProductName. Match types by attribute name and keep native CSV order.
The translation parent reference is ProductName although code is the lower-level
migration matching identity. Do not replace that reference prefix with a code
column or confuse it with the translated ProductName.

## Native Semantic Contract

| Scope | Known Fields | Handling |
|---|---|---|
| Product definition | ProductCode, ProductDesc, ProductName, ProductFamilyCode | These source-supported portable attributes are distinct from target-generated identities |
| Translation content | PJT_PROJECT_PRODUCT.ProductName parent reference; Language, ProductDesc, ProductName, SourceLang | Keep parent identity and translated content distinct |
| Import identity | ProductCode | Fusion owns matching; initial shape checks do not establish create-only or no-op |
| Family identity | ProductFamilyCode | Required native representation; Fusion validates target reference. Numeric source IDs are not portable |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Name-only reference | Pending representation | Apply Native Representation Boundary; do not guess code or report invalid reference | |
| Supplied native reference | Input shape only | Preserve after required/type/length checks; reference validity remains deferred_to_native_business_layer | |
| Preservation context unavailable | Pending preservation | Keep unknown comparisons Not assessed; no initial existence or uniqueness query | |
| Name-change representation unavailable | Pending native binding | Apply Product Name Change Policy; hold the affected rename carrier without guessing its parent-reference values | |
| Native source selected | Verify | Bind the exact task, native headers and unchanged metadata before immutable artifact review | |
| Static malformed value proven | Invalid | Report row, field, actual rule and correction independently of lookup coverage | |
