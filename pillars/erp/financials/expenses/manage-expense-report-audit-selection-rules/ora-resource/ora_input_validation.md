# Audit selection input validation

## Assignment-only delegation

For an explicit `AUDIT_RULE` Business Unit assignment-only request routed from
[the assignment skill](../../manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md), apply its
[ora_input_validation.md](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_input_validation.md)
controls at this resource. Require its exact owning-task template, fresh
baseline, complete current-request history and reference evidence, and a
preservation manifest proving all rule definitions and other members unchanged.
The definition-specific rules below apply to rule-definition mutations; their
lookups and defaults do not apply to unchanged retained definitions. Never
select this delegation from a populated child CSV alone or permit mixed
definition/assignment mutations. Unresolved assignment qualifications remain
blocking; this section grants no validation waiver or execution approval.
Core Data Loader owns the final immutable preview and later approval.

Source: SRC-CODE-VO, SRC-CODE-EO, SRC-CODE-UIFORM, SRC-UI-CREATE-VO, SRC-CODE-BO and exact template inventory; see references/evidence.md. Local workbook text is input, not authority that a Fusion record/reference exists.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Rule identity | Name | Stop with source cell | Supply one exact name; do not rename an update | Every row |  |
| Create criterion | One reviewed selection criterion = Y | Stop | Select at least one criterion | Create |  |
| Conditional random value | RandomAuditPercentage | Stop | Supply a positive number | RandomAuditFlag=Y |  |
| Conditional amount | TotalAmountLimit and TotalAmountCurrencyCode | Stop | Supply positive amount and verified currency | TotalAmountFlag=Y | resolve_audit_currency |
| Conditional age | AgedExpenseDays | Stop | Supply positive whole days consistent with UI | AgedExpenseFlag=Y |  |
| Conditional status | EmploymentStatusCode | Stop affected field | Resolve exact code and label; UI default BOTH is not an import default | EmploymentStatusFlag=Y | resolve_employment_status |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Workbook schema | Reject formulas, error cells, macros, external links, unknown/duplicate/missing headers and unsupported sheets; preserve all source issues | Workbook input |  |
| Rule-definition scope | Only EXM_AUDIT_RULE selection-rule inputs; no implicit assignment/template/type/anomaly edits; reject audit history and identity/subtype changes | Rule-definition requests |  |
| Lengths | Name 60; Description 240; confirmation tags 80; currency code 15; status code 30 model characters; no inferred database byte rule | Supplied values |  |
| Fixed flag choices | Explicit Yes/No maps to Y/N; blank is not silently converted to N | Reviewed BooleanYN fields |  |
| Positive numbers | Percentage and amount must be greater than zero; age uses positive whole-day UI contract. Do not invent a percentage upper bound | Supplied numeric fields |  |
| Merged result | Validate all applicable criteria against retained values and verified UI-only state; do not validate an update as if it were a new empty rule | Update |  |
| Duplicate identity | Reject repeated exact names; never fuzzy-match, case-fold or select the first result | Multiple rows |  |
| Blank semantics | Create blank omits optional values; update blank preserves baseline; explicit clear remains blocked pending serialization qualification | Every row |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXMAS_INPUT | step | 1 | validate_input | success->EXMAS_LOOKUPS;failure->EXMAS_RETURN_ISSUES | none | stop | Selected task preparation |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_AUDIT_RULE::AgedExpenseDays, EXM_AUDIT_RULE::AgedExpenseFlag, EXM_AUDIT_RULE::AuditTypeCode, EXM_AUDIT_RULE::AutoApprovalTag, EXM_AUDIT_RULE::Description, EXM_AUDIT_RULE::EmployeeOnAuditListFlag, EXM_AUDIT_RULE::EmploymentStatusCode, EXM_AUDIT_RULE::EmploymentStatusFlag, EXM_AUDIT_RULE::IgnoreCreditOnlyFlag, EXM_AUDIT_RULE::IgnoreRcptNotReqFlag, EXM_AUDIT_RULE::ImageReceiptMissingFlag, EXM_AUDIT_RULE::Name, EXM_AUDIT_RULE::PolicyViolationsFlag, EXM_AUDIT_RULE::RandomAuditFlag, EXM_AUDIT_RULE::RandomAuditPercentage, EXM_AUDIT_RULE::ReceiptAuditTag, EXM_AUDIT_RULE::ReceiptImageAuditTag, EXM_AUDIT_RULE::ReceiptlessAuditTag, EXM_AUDIT_RULE::ReceiptsRequiredFlag, EXM_AUDIT_RULE::TotalAmountCurrencyCode, EXM_AUDIT_RULE::TotalAmountFlag, EXM_AUDIT_RULE::TotalAmountLimit -->
<!-- fscr-update-fields: EXM_AUDIT_RULE::AgedExpenseDays, EXM_AUDIT_RULE::AgedExpenseFlag, EXM_AUDIT_RULE::AutoApprovalTag, EXM_AUDIT_RULE::Description, EXM_AUDIT_RULE::EmployeeOnAuditListFlag, EXM_AUDIT_RULE::EmploymentStatusCode, EXM_AUDIT_RULE::EmploymentStatusFlag, EXM_AUDIT_RULE::IgnoreCreditOnlyFlag, EXM_AUDIT_RULE::IgnoreRcptNotReqFlag, EXM_AUDIT_RULE::ImageReceiptMissingFlag, EXM_AUDIT_RULE::PolicyViolationsFlag, EXM_AUDIT_RULE::RandomAuditFlag, EXM_AUDIT_RULE::RandomAuditPercentage, EXM_AUDIT_RULE::ReceiptAuditTag, EXM_AUDIT_RULE::ReceiptImageAuditTag, EXM_AUDIT_RULE::ReceiptlessAuditTag, EXM_AUDIT_RULE::ReceiptsRequiredFlag, EXM_AUDIT_RULE::TotalAmountCurrencyCode, EXM_AUDIT_RULE::TotalAmountFlag, EXM_AUDIT_RULE::TotalAmountLimit -->

## Reviewed setup UI LOV contract

Apply [UI LOV behavior](../references/ui-lov-behavior.md) and its machine-readable contract. Workbook status labels resolve to LEAVE_OF_ABSENCE, BOTH or TERMINATED; canonical operations must use those exact codes. Require an explicit status when EmploymentStatusFlag=Y. Currency display is code - name, stored value CurrencyCode; qualify the monetary/enabled Y filters of findMonetaryCurrByName and complete selected-environment coverage before accepting display values. Do not infer currency date filtering from preference ordering. Keyword Lookup Type and Score remain UI-only, outside the CSV header. No new public endpoint, live readiness exemption, or implicit default is established by this source review. Existing TBD live resolvers remain blocked.

## Dependent field intake policy

In the workbook, dependent fields remain inactive until their controlling flag is explicitly Yes. No and blank keep them grey and reject entry. Omit new percentage/exclusion, amount/currency, expense-age or employment-status values as applicable; retain saved values in the package without silently clearing them. Reject contradictory supplied dependent values. If Yes, require the criterion's conditional inputs. Blank update flags retain baseline state when dependent fields are omitted. Dependent workbook edits require an explicit Yes; runtime validation must also evaluate the resulting baseline state. Excel greying/dropdowns guide input; parser and runtime enforcement remain authoritative. The UI source establishes disabled controls; rejection of contradictory new input is the skill intake policy, not a claimed Fusion server restriction.
