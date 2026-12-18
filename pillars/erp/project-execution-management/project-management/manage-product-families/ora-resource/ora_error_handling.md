# Product Families Handoff and Results

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPF.HANDOFF | step | 40 | execution_gate | prepared->MPF.PREPARED;invalid->MPF.ISSUES | MPF.DUPLICATES | stop | Requested changes have passed the two-field and duplicate checks |
| MPF.PREPARED | terminal | 50 | terminal | none | MPF.HANDOFF | stop | Return the native source for the normal core-owned validation and approval workflow |
| MPF.ALREADY_MATCHES | terminal | 60 | terminal | none | MPF.DUPLICATES | stop | All requested code/name pairs already match complete exported state |
| MPF.ISSUES | terminal | 90 | terminal | none | none | stop | Return actual missing input, malformed text, duplicates or export failure |

## Error Situations

| Situation | What Should Happen |
|---|---|
| MPF.MISSING_INPUT | Identify the absent family code or name; do not ask for a generated ID |
| MPF.TEXT_INVALID | Identify the field and native text/length rule; do not truncate or invent a letter-first rule |
| MPF.INPUT_DUPLICATE_CODE | Show the canonical code and every conflicting input row/file/prompt record |
| MPF.INPUT_DUPLICATE_NAME | Show the exact name and every conflicting input row/file/prompt record |
| MPF.EXISTING_CODE_CONFLICT | Show the proposed pair and different existing name for that code |
| MPF.EXISTING_NAME_CONFLICT | Show the proposed pair and different existing code for that name |
| Existing identical pair | Report already configured, not a failed import or a newly created record |
| Export unavailable or incomplete | Preserve the export owner's actual diagnosis; do not report a duplicate or claim an empty baseline |
| Native import/status failure | Use core.data-loader's diagnostics and actual process identity; reconcile partial/unknown results before a corrected attempt |

## Core-Owned Execution

Delegate FSM source validation, immutable artifact, Task Hook, approval, upload,
initiation and status handling to core.data-loader through its documented
workflow. Do not call internal Python functions or implement a task adapter.
The existing export and passed comparison are evidence for source preparation;
they are not an approval to import.

Preserve accepted initiation separately from completed processing and saved
business values. Later requested verification compares actual family code/name
pairs and preservation using a fresh same-task data export. Do not claim a
family was created from a receipt or an interface-load result alone.
