# Assignment input validation

## Required Groups

| Group | Required When | Accepted Inputs | If Missing |
|---|---|---|---|
| Assignment identity | Every normalized assignment | Exact Business Unit name, supported explicit or qualified native family, and effective start date | Collect all unresolved supported mappings together; do not default an unidentified family. |
| Existing rule | Create or retained Edit context | Exact RuleName for the selected family and Business Unit | Ask which existing rule is intended, explaining the affected assignment and rule group. |
| Operation | Every input record or explicit current-request batch | Create or Edit; Edit supports only an explicit end-date change | Ask whether to create or edit, explaining that this determines record matching. |

## Field Validation

| Field | Validation | Applies When | Resolver |
|---|---|---|---|
| RuleSetType | AUDIT_RULE, AUDIT_LIST, EXPENSE_TYPE or RECEIPT. Each uses its own owning-task package; the receipt package accepts only RECEIPT. Create and end-date Edit acceptance is qualified only for releases listed in references/live-qualification.json. | Normalized assignment | |
| BuName | Nonblank exact Business Unit name. No blank-name All Business Units default is supported. | Normalized assignment | |
| RuleName | Nonblank reference to the existing parent rule; not an entity alternate-key component. Reassignment remains unqualified. | Normalized service row | |
| EffectiveStartDate | Required date. Canonical intake uses YYYY-MM-DD; native exports use YYYY/MM/DD, checked against the selected family's native contract. For Edit this identifies the saved assignment and cannot change. | Normalized assignment | |
| EffectiveEndDate | Optional date; must be on or after the effective start date. Blank Edit input preserves the retained value; clearing is unqualified. | Normalized service row | |
| Other source columns | Retain source-only information in evidence. Do not prompt for fields unsupported by the import or serialize arbitrary input fields. | CSV or spreadsheet intake | |

The normalized guards in ../scripts/assignment_semantics.py perform no source
mapping, reference lookup or package serialization. Source identifiers and
authority limits are in ../references/source-boundaries.md and the four
owning-task contracts in ../references/assignment-family-contracts.json.
Sources include ASSIGN-RECEIPT-VO, ASSIGN-RECEIPT-AM and ASSIGN-EO. These
offline contracts do not qualify the unresolved composite live provider.

The offline ../scripts/assignment_intake.py maps native headers and reviewed
seed labels. Other source headers require an explicit current-request mapping
to a supported field. It rejects conflicting aliases, parent rule references,
operations and invalid date/datatype values. Original cells and extra columns
remain source evidence. It does not resolve EBS identifiers to Fusion names.
../scripts/assignment_spreadsheet.py reads selected XLSX tables without evaluating
formulas. Generated customer sheets use explicit Business Unit and family
context through ../scripts/assignment_workbook.py. Source-only fields remain
evidence, not extra customer questions. Sources: native owning-task templates,
family contracts and ASSIGN-RECEIPT-CHILD-BO.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASSIGN_INPUT | step | 1 | validate_input | success->ASSIGN_REFERENCES;failure->ASSIGN_ERRORS | none | stop | Every assignment request |
