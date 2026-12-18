# Account Hierarchy FBDI Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| CSV shape, archive safety, or delivery-route enforcement fails | Report the contract failure and stop before package generation. |
| Controlled prose is ambiguous or incomplete | Report the exact statement that cannot be normalized and request explicit root, reports-to, or label wording. |
| Markdown table is malformed | Report the missing heading, duplicate node, missing parent, or conflicting parent rows and stop before CSV preview. |
| Image or screenshot is unreadable or structurally ambiguous | Report the affected visual row and request a clearer image or a Markdown adjacency table. |
| Generated hierarchy has a cycle or exceeds 30 parent edges | Report the involved nodes and stop before CSV preview; do not infer a corrected topology. |
| Generated hierarchy review is not confirmed | Return the hierarchy tree and ordered normalized table together; do not create a CSV preview or package. |
| Standalone CSV was sent to Data Loader and no discriminator matched | Correct the input form using the native ZIP handoff in SKILL.md and start fresh validation. This does not establish missing Fusion FBDI metadata or a need for loader code changes. |
| Temporary ZIP cannot be reopened by the loader process | Stop before upload; correct the local path or permissions in the declared packaging workflow and repeat local package validation. |
| The exact value-set lookup cannot resolve the supplied Value Set Code | Stop before preview and direct the user to correct the Value Set Code. |
| Value Sets lookup returns no exact match, more than one exact match, invalid metadata, or an unavailable response | Stop before ZIP creation, upload, or FBDI submission; report the safe failure class. |
| A child Values lookup returns no exact match, more than one exact match, missing SummaryFlag or EnabledFlag, or an unavailable response | Stop before generated label suggestion, ZIP creation, upload, or FBDI submission; report the affected hierarchy Value and safe failure class. |
| Immutable preview is not explicitly approved | Return the preview only; do not upload or submit. |
| core.data-loader FBDI support reports a timeout, uncertain submission, or terminal failure | Preserve sanitized diagnostics and primary request information; do not resubmit or call a separate status client. |
| Package differs after approval | Invalidate approval, rebuild the preview, and require new approval. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | CSV width or archive safety checks fail. | Correct the package contract and validate again. |
| Input normalization | Controlled prose, Markdown table, or visual outline cannot be converted into one unambiguous hierarchy. | Correct the reported source evidence and resubmit it. |
| Hierarchy structure | A generated hierarchy has a duplicate node, missing parent, cycle, or too many parent edges. | Correct the hierarchy topology and resubmit it. |
| Dependency readiness | Prior lookup evidence or resolved-length validation is missing or invalid. | Complete the documented dependency before package preparation. |
| Approval blocker | Data Loader has produced its preview but submission is not approved. | Leave the session awaiting approval; do not upload or submit. Missing approval must not block preparation or preview. |
| Value-set lookup | The exact read-only Value Sets lookup has no match, is ambiguous, returns an invalid maximum length, or fails. | Stop before package generation or live import. |
| Hierarchy-value lookup | A read-only child Values lookup has no exact match, is ambiguous, returns incomplete status fields, or fails. | Stop before package generation or live import. |
| Artifact persistence | CSV/ZIP cannot be created, reopened, or verified. | Stop before side effects and correct the artifact failure. |
| FBDI outcome | Authorized loader returns timeout, uncertain, or terminal non-success. | Report its returned result; resume only through the authorized loader when explicitly requested. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Follow core.data-loader's prescribed preview format; keep target, scope, package contents, defaults, and execution binding captured internally in the live session. |
| Generated-source review | Hierarchy tree followed by the Source Order, Node, Parent, Visual Depth, FBDI Level, Label Short Name, and Label Source table; confirm both together before CSV preview. |
| Live approval | Data Loader's verbatim Business Object Validation table and approval question. Keep the exact preview identity and package integrity binding internal to its live session. |
| Accepted initiation | Return the helper's accepted-initiation Markdown verbatim as the complete final response, including its Data Load In Progress heading, success sentence, detail table, and any emitted Run Book progress table. Keep Content ID (Request ID) in the helper's combined row. Do not paraphrase, replace the table, add CSV links, token estimates, ratings, or an agent-authored summary. Showing the report only in commentary is insufficient. This rule applies only to accepted initiation; preserve actionable failure diagnostics for rejected or uncertain submissions. |
| Returned loader failure | Primary request ID, returned status, and sanitized loader diagnostic when available. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| FBDI loading | Do not use FSM import, direct UCM, Fusion UI, ERP Integration, or direct ESS calls. Setup exports use the separate shared export workflow. |
| Hierarchy-only package | Do not create or submit GlSegmentValuesInterface.csv. |
| Source-row preservation | Do not normalize Parent values. Preserve a supplied None root marker verbatim. |
| Generated-source label suggestion | Do not suggest a label for SummaryFlag N, and do not reject SummaryFlag Y simply because the value has no descendants. |
| Uncertain or failed submission | Do not retry automatically or use a failed import to discover defaults. |

## Task Nodes

HIER.EXECUTION_GATE is a pre-approval handoff-readiness gate. After design
checks, follow SKILL.md to create and reopen the hierarchy-only ZIP, validate
generated CSV shape, and check the exact member and source-byte equality when
handoff is requested. An unreadable ZIP, standalone CSV handoff, or missing
Run Book task binding blocks handoff. A preparation-only request returns its
reviewed local deliverables without requiring a loader session. No branch
requires preview approval here: Data Loader evaluates task rules before it
can show that preview and alone enforces approval before upload/submission.
When called during Data Loader task-rule validation, consume the current
captured package/context evidence; do not start a nested session or rebuild it.
HIER.READY_FOR_DATA_LOADER reports readiness only, never an approved or
completed import. Keep diagnostic and disclosure rules applicable at their
named failure or loader-result stage, rather than requiring a loader result
during preflight.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HIER.EXECUTION_GATE | step | 8 | execution_gate | ready->HIER.READY_FOR_DATA_LOADER;blocked->HIER.FAILED | HIER.ENFORCE_DESIGN | stop | Design checks passed; verify package and task binding when handoff is requested, without requiring approval |
| HIER.READY_FOR_DATA_LOADER | terminal | 9 | terminal | none | HIER.EXECUTION_GATE | stop | Preparation is complete or the verified package is ready for core.data-loader validation and its later approval preview |
| HIER.FAILED | terminal | 10 | terminal | none | none | stop | Any blocking validation, lookup, dependency, design, or handoff-readiness outcome |

## Local Preparation Helper Failures

The helper in `../scripts/prepare_account_hierarchy.py` returns nonzero with
sanitized JSON: `input_validation` for contract failures and
`artifact_persistence` for filesystem failures. Follow
`../references/local-preparation.md`. A missing or changed generated review
binding requires a refreshed tree/table confirmation before CSV generation;
it does not request or replace Data Loader approval. Never retry publication
over an existing target. Select a new controlled transient directory, correct
the source or permissions, and repeat local validation. Remove only packages
created by this preparation; preserve all supplied source artifacts.
