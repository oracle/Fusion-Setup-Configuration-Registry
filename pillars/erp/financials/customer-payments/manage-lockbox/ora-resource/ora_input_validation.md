# Manage Lockbox — Input validation

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_LOCKBOX::ContactName, AR_LOCKBOX::Telephone -->

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Lockbox identity | BankOriginationNumber, LockboxNumber, SetCode | Ask for all missing key parts together | Treat numbers as text. Keep case and leading zeros. The same lockbox number can identify different banks or sets. | Record-level verification |  |
| Export evidence | Template and current data ZIP, target environment and release | Obtain the exact-task packages through the routed export workflow | Check completed AR_MANAGE_LOCKBOX metadata, compatible target identity and original CSV header order. | Package review |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Task boundary | Route transmission format setup and Process Receipts Through Lockbox requests to their own workflows. | Every request |  |
| Bank origination key | Preserve BankOriginationNumber as text, including leading zeros. Reject a value exceeding the 25-character EO validator limit before matching. Never truncate it to fit the column. | Every supplied identity |  |
| Export schema | Require AR_LOCKBOX.csv and ASM_SETUP_CSV_METADATA.xml, the single /LockboxVO/LockboxVORow node and 74 expected columns. Report schema drift with the mismatching field or member. | Package review |  |
| Business values | Keep the requested literal values. Ask for the missing set or bank scope for each unresolved row. Reject user assignments to CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate and LastUpdateLogin. | Every design |  |
| Contact fields | Validate ContactName as text up to 30 characters and Telephone as text up to 20. Preserve leading zeros, plus signs, spacing and extensions within the limit. Reject excess length without truncation. | Contact updates |  |
| Update identity and intent | Require exactly one current match and at least one requested change. Reject any attempted key reassignment. Detect no-op and duplicate or conflicting updates before generating a package. | Single or bulk updates |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LB.INPUT | decision | 10 | validate_input | pass->LB.LOOKUP;needs_input->LB.CLARIFY;unsafe->LB.HOLD | none | stop | Every request |
