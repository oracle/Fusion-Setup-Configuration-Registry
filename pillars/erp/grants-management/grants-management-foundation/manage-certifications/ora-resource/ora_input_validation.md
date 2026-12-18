# Certification Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and task | Authoritative project_id, initialized selected project root, environment, Manage Certifications task and processing language from the invoking workflow | CRT.MISSING_CONTEXT for missing, conflicting or uninitialized binding; dependent acquisition and identity/field checks Not assessed | Implementation owner restores the selected workflow context; reuse known binding without guessing a project, creating one or requesting repeated project/operation intent | Every request, before acquisition | |
| Desired configuration | Natural language, supported document/table or spreadsheet rows containing Name and requested business values | CRT.MISSING_INPUT naming the missing business choice | Ask only for the missing business value; no operation selector is required | Configuration request | |
| Name | Nonempty string Name, mapped to CertificationName | CRT.MISSING_INPUT naming Name | Request the intended certification Name | Every requested definition | |
| New definition From Date | Explicit nonempty calendar date | CRT.MISSING_INPUT naming From Date | Request the business start date only when creation is permitted; an existing definition may retain its verified From Date. A confirmed absent Name under explicit update-only is handled by the reconciliation restriction, without requesting creation data | Confirmed absent Name when creation is permitted | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Require text of 1 to 80 characters including supplied spaces. Preserve case and characters; never truncate. Whitespace-only keys are outside the qualified native-key scope and return CRT.KEY_UNVERIFIED, not an instruction to normalize a valid padded Name. Resolve native-key uncertainty separately from input validity | Each Name | |
| Description | Optional text up to 240 characters. Preserve field presence; an explicit empty value requests clearing and is not omission | Supplied Description | |
| Character-count uncertainty | The qualified ASCII and Korean BMP boundaries count characters, not UTF-8 bytes. If another Unicode sequence requires an unverified character-count interpretation to decide acceptance, hold it with CRT.CHARACTER_UNVERIFIED; preserve the supplied text rather than truncate or normalize it | A Name or Description boundary depends on an unqualified character-count interpretation | |
| Dates | Accept an unambiguous valid calendar date; preserve a date-only value. Explicit empty From Date is invalid. To Date may be explicitly empty. Ambiguous locale text requires a business date clarification | Supplied From Date or To Date | |
| Presence | Distinguish omitted, explicit empty and explicit null. Empty/null Description or To Date is an explicit clear request only when the user's business input requests that clear. A blank in an existing file is not silently treated as an omitted change; resolve ambiguous blank intent before preparation | Each optional field | |
| Supported fields | Definition fields are Name, Description, From Date and To Date. Environment, language, explicit restrictions, field presence and an explicit business-input consolidation request are workflow context, not native CSV columns. Internal identity and audit values are observed evidence, not input or CSV columns | Each row | |
| Translation text | Allow an explicitly requested Description change on the exact saved language row via the verified native member and parent mapping. Reject translated name and source-link changes. Apply the qualified native Create strategy to new definitions | Configuration request or supplied native package | |
| Duplicate and conflicting business rows | Match requested definition/language identities under the qualified exact-key contract; do not trim or case-fold keys. Reject repeated identities by default with CRT.DUPLICATE_INPUT and hold the whole affected package. Consolidate only when the user explicitly requests consolidation for these business-input rows and all requested values, field presence, restrictions and language/source-linkage intent are identical. Retain every original row reference and disclose the many-to-one mapping. Ordinary configure/create wording, repeated rows or a generic request to proceed is not consolidation permission. If values or intent conflict, return CRT.INVALID_INPUT, identify the original rows and differing fields, and ask which business values or intent to retain; explicit consolidation does not resolve a conflict. Do not choose first/last, union differing rows, silently drop rows, or submit a passing subset | Multirow business input | |
| Native row uniqueness | Require one final parent row per exact CertificationName and one child row per exact parent reference and Language. Repeated native keys return CRT.DUPLICATE_INPUT and block the entire affected package, even when identical. Business-input consolidation permission does not authorize deduplicating or rewriting a supplied native CSV or an approved archive; correct the source through fresh validation and approval. A parent and its processing-language child are different native members and remain subject to their agreement rule | Prepared native source before preview | |
| Error aggregation | Collect independent missing/invalid fields and their original row references. A failed lookup is not invalid business input; dependent checks are Not assessed | All requests | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.INPUT | decision | 10 | validate_input | valid->CRT.BASELINE;issues->CRT.ISSUES | none | stop | Validate supplied input shape and independently check names, lengths and supplied dates. Defer absent-field requirements that depend on a successful baseline match. An inspect-only request needs its authorized read scope, not a Create/Update selector |
