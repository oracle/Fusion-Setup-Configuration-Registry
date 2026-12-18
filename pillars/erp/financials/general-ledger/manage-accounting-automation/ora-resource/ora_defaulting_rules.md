# Manage Accounting Automation Defaulting

The runbook authors the import artifact. These rules define what it may fill,
derive or preserve; they do not perform a Fusion write.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAA.APPLY_DEFAULTS | step | 40 | apply_default | applied->MAA.ENFORCE_DESIGN;issues->MAA.REPORT_ISSUES | MAA.CHECK_DEPENDENCIES | stop | Dependencies satisfied for every requested new row |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_GL_AUTOMATE_ACCOUNTING_SETUP.csv: all 30 cells of its single row | Preserve the exact exported row, including usernames, role meaning, SubmissionTime, NotificationPreference, WHO and DFF text | Every additions package | No; reject requested global edits in this flow | resolve_exported_setup_context |
| Notifications.ErrorCategoryName | Canonical resolved seed Meaning | New notification category is not explicit All | Map a known supplied category code to meaning; never invent a default | resolve_error_category_seed |
| Notifications.ErrorCategoryName for explicit All | Canonical All literal | User explicitly requested all categories | No automatic broadening | resolve_notification_literal |
| Notifications.UserJeSourceName | Canonical source name or explicitly requested notification All | Every new notification | Only canonical resolution of the supplied choice | |
| Notifications.LedgerName | Canonical ledger/set name or explicitly requested Any or No Ledger in User mode; empty CSV cell in Role mode | New notification | No; conflicting Role ledger input blocks rather than being discarded | |
| Notifications.RoleNameMeaning | Canonical eligible role display name in Role mode; empty cell in User mode | New notification | No; contradictory recipient input blocks | |
| Notification Users.Username | Each canonical recipient Username, one child per distinct user | New User-mode parent | No default to operator; no person display name | |
| Three qualified Notification Users parent-reference fields | Copy LedgerName, ErrorCategoryName and UserJeSourceName exactly from the authored parent | Every user child | No independent child override; no numeric parent identifier | |
| Source Exclusions.UserJeSourceName | Canonical real journal source | New source exclusion | No All default | |
| Ledger Exclusions.LedgerName | Canonical eligible ledger/set name | New ledger exclusion | No broad literal default | |
| New detail CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy | Empty CSV cells; Fusion populates these WHO fields | All four detail CSVs | No; these are not recipient inputs | |
| New detail AttributeCategory and every exported Attribute* column | Empty CSV cells; preserve each exact original header | All four detail CSVs | No nonblank DFF extension in this baseline contract | |
| Unused detail CSVs | Original header only, zero data rows | No requested additions for that detail type | No deletion semantics | |
| Metadata and CSV file set | Preserve original ASM_SETUP_CSV_METADATA.xml bytes and every required file | Every package | No renaming, metadata editing, added columns or omitted CSV files | |

All 149 columns are covered: 14 business/parent-reference columns, 110 DFF
columns and 25 WHO columns. Preserving the singleton covers its 30 columns;
new detail business fields are resolved/derived above and all their DFF/WHO
cells are blank. Do not copy unrelated baseline detail rows into the import.
