# Manage Accounting Automation Input Validation

Runbook inputs may come from a prompt, a table, CSV or workbook. Validate the
same contract for every row. This resource owns shape and required-value checks;
lookup mechanics, defaults and business design have their own resource files.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAA.VALIDATE_INPUT | step | 10 | validate_input | valid->MAA.RESOLVE_REFERENCES;issues->MAA.REPORT_ISSUES | none | stop | Every requested addition batch, with current task export supplied by the runbook |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | Add notification, add journal-source exclusion, or add ledger/ledger-set exclusion; one or more rows | Ask what setup rows to add | Runbook supplies operation and row identifiers; do not infer a deletion or global preference change | Always | |
| Environment and baseline | Active project environment, exact task code, current completed data-export reference and parsed five-file package | Stop before package preparation | Runbook acquires one populated task export through the manifest route; the same package supplies current data and template | Always | |
| Notification classification | User intent plus either Usernames list or RoleNameMeaning; NotificationMode may explicitly state User or Role | Ask for recipient mode or recipients if neither identifies it | Derive requested mode from unambiguous supplied recipient kind, then require it to agree with the exported global mode under design enforcement | Add notification | |
| Category and source | ErrorCategoryName or category code; UserJeSourceName or explicitly requested All | Ask for the missing category/source | Obtain business choices from user; actual identity resolution belongs to the named lookup node | Add notification | |
| User scope and recipients | LedgerName or explicitly requested Any or No Ledger; one or more nonblank Username strings | Ask for ledger scope and usernames | CSV recipient input is an account username, not a person display name or WHO value | User notification | |
| Role recipient | One nonblank RoleNameMeaning per notification row | Ask for role display name | Multiple requested roles become separate notification parents; no user children | Role notification | |
| Source exclusion | Nonblank UserJeSourceName | Ask for journal source | Supply a real source display name | Add source exclusion | |
| Ledger exclusion | Nonblank LedgerName | Ask for ledger or ledger-set name | Supply the exact display name | Add ledger exclusion | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Required input absent or conflicting recipient kinds in one row | MISSING | Ask only for missing or conflicting business values before reference resolution | |
| Lookup evidence is missing, denied or ambiguous | MISSING | Stop dependent rows and use the owning resolver's failure rule; do not call an alternate endpoint | |
| All applicable input-shape checks pass | Valid | Continue to the reference node; input validity alone does not prove lookup or import readiness | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Row identity and types | Retain stable input row numbers. Business identifiers are nonempty strings; Usernames is a list of distinct strings. Reject opaque IDs in CSV business-name columns | Every input batch | |
| Recipient shape | User notification has Usernames and no RoleNameMeaning. Role notification has RoleNameMeaning and no Usernames. Reject contradictory explicit NotificationMode | Add notification | |
| Parent reference shape | User-child rows contain exactly the three qualified parent references plus Username and original ancillary headers; no numeric AutorunNotifyId and no added RoleNameMeaning reference column | Authored notification users | |
| CSV filenames and columns | Require all five files in the Exact CSV Contract below, exact ordered headers matching both the current export and Export Header Sequences below, plus matching metadata. Counts are 30, 27, 32, 30 and 30, totaling 149; a changed contract requires review, not silent truncation | Baseline and proposed package | |
| Unknown input fields | Reject fields outside the documented business choices; user-supplied audit values, internal IDs or enabled/schedule flags are not additions inputs. Nonblank new-row DFF values require a separate supported extension | User supplies extra fields | |
| Bulk validity | Validate all rows before preview. Report row-specific problems together; do not silently discard invalid rows or deduplicate conflicting intentions | Multiple input rows | |
| CSV syntax | Use a CSV parser/writer, preserve header order and Unicode, quote commas/quotes/newlines, and preserve date/time text in the retained global row. Each CSV must meet the shared FSM size limit of 10 MB | Prepared package | |

## Exact CSV Contract

The runbook uses the freshly exported headers as the template; this table is
the tested schema guard. Attribute column spelling and ordering differ by file.

| CSV File | Columns | Business or Parent Fields | Ancillary Fields |
|---|---|---|---|
| ORA_GL_AUTOMATE_ACCOUNTING_SETUP.csv | 30 | DefaultNotifyUserName; DefaultRoleToNotify; SubmissionTime; NotificationPreference | 21 Attribute fields and 5 WHO fields; retain every original cell |
| ORA_GL_AUTOMATE_ACCOUNTING_EXCLUSIONS.csv | 27 | UserJeSourceName | 21 Attribute fields, including AttributeNum1 through AttributeNum5, and 5 WHO fields |
| ORA_ACCOUNTING_AUTOMATION_LEDGER_EXCLUSION.csv | 32 | LedgerName | 26 Attribute fields, including Attribute1 through Attribute15, and 5 WHO fields |
| ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.csv | 30 | LedgerName; ErrorCategoryName; UserJeSourceName; RoleNameMeaning | 21 Attribute fields and 5 WHO fields |
| ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATION_USERS.csv | 30 | ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.LedgerName; ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.ErrorCategoryName; ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.UserJeSourceName; Username | 21 Attribute fields and 5 WHO fields |


## Export Header Sequences

| CSV File | Exact Ordered Headers |
|---|---|
| ORA_GL_AUTOMATE_ACCOUNTING_SETUP.csv | DefaultNotifyUserName, DefaultRoleToNotify, AttributeCategory, AttributeChar1, AttributeChar10, AttributeChar2, AttributeChar3, AttributeChar4, AttributeChar5, AttributeChar6, AttributeChar7, AttributeChar8, AttributeChar9, AttributeDate1, AttributeDate2, AttributeDate3, AttributeDate4, AttributeDate5, AttributeNumber1, AttributeNumber2, AttributeNumber3, AttributeNumber4, AttributeNumber5, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy, SubmissionTime, NotificationPreference |
| ORA_GL_AUTOMATE_ACCOUNTING_EXCLUSIONS.csv | UserJeSourceName, AttributeCategory, AttributeChar1, AttributeChar10, AttributeChar2, AttributeChar3, AttributeChar4, AttributeChar5, AttributeChar6, AttributeChar7, AttributeChar8, AttributeChar9, AttributeDate1, AttributeDate2, AttributeDate3, AttributeDate4, AttributeDate5, AttributeNum1, AttributeNum2, AttributeNum3, AttributeNum4, AttributeNum5, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_ACCOUNTING_AUTOMATION_LEDGER_EXCLUSION.csv | LedgerName, Attribute1, Attribute10, Attribute11, Attribute12, Attribute13, Attribute14, Attribute15, Attribute2, Attribute3, Attribute4, Attribute5, Attribute6, Attribute7, Attribute8, Attribute9, AttributeCategory, AttributeDate1, AttributeDate2, AttributeDate3, AttributeDate4, AttributeDate5, AttributeNumber1, AttributeNumber2, AttributeNumber3, AttributeNumber4, AttributeNumber5, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.csv | LedgerName, ErrorCategoryName, UserJeSourceName, RoleNameMeaning, AttributeCategory, AttributeChar1, AttributeChar10, AttributeChar2, AttributeChar3, AttributeChar4, AttributeChar5, AttributeChar6, AttributeChar7, AttributeChar8, AttributeChar9, AttributeDate1, AttributeDate2, AttributeDate3, AttributeDate4, AttributeDate5, AttributeNumber1, AttributeNumber2, AttributeNumber3, AttributeNumber4, AttributeNumber5, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATION_USERS.csv | ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.LedgerName, ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.ErrorCategoryName, ORA_GL_AUTOMATE_ACCOUNTING_NOTIFICATIONS.UserJeSourceName, Username, AttributeCategory, AttributeChar1, AttributeChar10, AttributeChar2, AttributeChar3, AttributeChar4, AttributeChar5, AttributeChar6, AttributeChar7, AttributeChar8, AttributeChar9, AttributeDate1, AttributeDate2, AttributeDate3, AttributeDate4, AttributeDate5, AttributeNumber1, AttributeNumber2, AttributeNumber3, AttributeNumber4, AttributeNumber5, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
