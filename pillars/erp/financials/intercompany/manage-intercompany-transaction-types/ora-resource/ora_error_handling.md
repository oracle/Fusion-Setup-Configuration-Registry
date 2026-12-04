# Intercompany Transaction Type Error Handling and Handoff

These nodes validate and hand off to core.data-loader. They do not submit a
Fusion write and never certify completed setup.

Internal placeholders, resolver names and raw registry diagnostics belong in
developer evidence. End-user messages name the affected business validation and
next owner, preserve the actual blocked state and never ask the user to invent
an endpoint or supply a system-generated transaction-type ID.

## Validation Pending Data Loader/Fusion

Following the developer-requested Organizations parity model, task preflight
and native operation eligibility are reported separately. For explicit updates,
require the selected same-task import contract to enforce the applicable
restriction; no transaction-status lookup endpoint is invented. A missing
enforcement contract or known ineligible change is a blocker, not a warning.

For each applicable pending check below, add an issue to this resource's ordered
ruleResults item with code=validation_deferred_to_import, severity=warning and
message equal to the business notice. Use status=passed only for completed
preflight/disclosure responsibilities. A retained failed check remains blocked.
This does not require a registry-readiness override or a second approval.

| Pending Check | Applies When | Business Notice |
|---|---|---|
| Existing-record usage eligibility | A nonidentical update, enable or disable is proposed and applicable native enforcement is established | Existing-transaction usage restrictions remain pending Data Loader/Fusion validation. FSCR has not independently verified that all affected transactions are New or Complete; Fusion may reject the requested change. |
| Target native application validation | A create or nonidentical update is prepared | FSCR preflight checks have completed for the prepared transaction types. Final application validation remains pending Data Loader/Fusion import; passing preflight does not mean the setup has been applied. |

Display applicable notices once in the task response, naming Manage Intercompany
Transaction Types when other tasks are included, before the unchanged Core
approval preview. Send the same warning issues through Task Hook. Core's Passed
status covers completed preflight responsibilities; it does not assert native
eligibility or completion. Do not append notices to, wrap, rewrite or replace
the Core-generated preview. If source, target, operation or applicable notices
change, revalidate, redisclose and obtain the normal fresh preview/approval.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/mismatched package, unsupported field, route or operation | Stop before preview; report exact missing evidence or unsupported case |
| Failed lookup or incomplete pagination | Do not infer absence; preserve safe failure details in memory |
| resolve_intercompany_conversion_type has no match, ambiguous/conflicting input or an excluded value | Block the affected row before preview; identify the unresolved input and request correction or a precise existing code. Do not select the first result, substitute a default or create a missing rate type |
| Conversion-type lookup has missing identity fields, conflicting repeated identifiers or malformed/nonprogressing pages | Treat the lookup as failed or incomplete, not a successful empty result; stop under the selected core client's error policy |
| Authentication failure | Stop through core auth; no silent Basic/OAuth switch |
| Core upload/initiation fails or outcome is uncertain | Report confirmed uploads/accepted requests; no automatic retry, compensation or alternate endpoint |
| Status requested later | Use core.data-loader get_data_load_info.py with request/content ID; retrieve supported errors and FSM ProcessLog; preserve partial successes |
| Source/target/choice changes after preview | Invalidate approval; prepare a new artifact and repeat Core preflight and Task Hook validation |
| Create collides with an existing differing definition | Show business-field differences and obtain explicit update or new-code intent; a create request does not authorize an update |
| Complete requested definition is already present | Report a verified identical-object skip and submit nothing; do not report a new creation or claim equivalence from partial LOV fields |
| Update target is missing, changed or incompletely exported | Stop affected updates, refresh declared read-only target evidence and reconcile differences before a new preview |
| Supplied DFF, translation or advanced flag lacks metadata | Identify affected fields and ask the setup owner for authoritative metadata; omission of unrelated optional fields is valid. Do not invent encodings, languages or an adapter |
| Native update usage restriction rejects the load | Preserve actual process status, affected record/business object, safe business error and partial successes; explain the transaction-status restriction and require normal correction/preview/approval before retry |
| Shared XLSX generation fails while replacing an open archive | Stop before import and report sanitized artifact-persistence failure; no workbook was produced. The shared generator requires a Core fix; do not copy, patch or monkey-patch it in this task |
| Internal readiness reason contains an unresolved technical marker | Keep the exact diagnostic internal; explain which business validation cannot run and that the FSCR setup owner must complete its contract. Do not disguise the blocker as missing customer input or readiness success |
| Import transport succeeds but process/business status fails | Treat the operation as failed or partial according to actual results; a successful HTTP response is not a successful FSM import |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Invalid CSV/XML, identity, flag or missing business choice | Correct source and revalidate |
| Catalog mismatch | Wrong task, source contract or unsupported operation | Resolve exact task/source contract |
| Auth/authz | Identity or privilege failure | Use core auth; follow its bounded recovery policy |
| Transport/environment | Host, release applicability or connection failure | Verify selected target; never guess a replacement route |
| Fusion API | Rejected upload/initiation | Report safe service error; do not retry writes |
| Process timeout | Explicitly requested status polling exceeds its bound | Report last status and safe next-check path |
| Process failed | Import completes with errors | Retrieve supported logs only through the core status route |
| Artifact persistence | Authorized durable output cannot be written | Resolve safe destination before continuing |
| Approval blocker | Preview/Task Hook approval or Run Book binding missing | Follow the core session gate |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation blocker | Actionable missing evidence; no approval question while blocked |
| Conversion-type readiness | Report resolved reference evidence or the applicable blocker. Omission requires no lookup. A verified LOV reference does not establish import success or authorize rate-type maintenance |
| Approval handoff | The core workflow's exact Business Object Validation Markdown and final approval question; keep full frozen plan internal |
| Accepted initiation | Core accepted-initiation report immediately; distinguish acceptance from completed setup; do not poll automatically |
| Durable reporting | Follow Core project evidence policy: retain its actual preflight, preview and verified approval envelope unchanged in prescribed project paths. Never persist credentials, tokens or sensitive payload snapshots in diagnostics |
| Read-only result or identical-object skip | Observed scope, comparison coverage and any unverified fields; no native-validation-pending warning for a skipped mutation and no import approval question |
| Failed or partial native result | Actual request/process status, safe affected-row references, available ProcessLog/business errors and confirmed partial successes; separate accepted submission from completion |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing source or supported workflow | No direct REST write, browser, SOAP, SQL or alternate-loader shortcut |
| Import rejects a guessed value | No trial imports to discover defaults |
| Sensitive evidence | No credentials, tokens, secret-bearing URLs or customer rows in tracked resources/diagnostics |
| Unrelated setup in exported package | Do not import the whole baseline when only specific new definitions were requested |
| Unverified advanced behavior | Do not claim native update eligibility, undeclared reference validation, unsupported clearing, delete/key rename, conversion-rate maintenance or unobserved flag encodings were verified |
| Organization-only guidance | Do not import organization IDs, short-code limits, BU/LE/BSV relationships, organization message codes or organization source validators into transaction-type rules |

## Recovery and Resume

| Stage | Safe Next Action |
|---|---|
| Before approval | Correct only supported input/evidence, rebuild the candidate through Core and rerun affected checks; no live operation has occurred |
| Upload/import initiation uncertain | Stop. Retain safe external identifiers in the owning Core workflow/authorized diagnostics and use the declared status route on an explicit status request; never replay a possible write automatically |
| Import failed or partially succeeded | Retrieve supported status and ProcessLog, identify confirmed successes and failed rows, reconcile current target state and prepare only authorized remaining corrections for a fresh Core preview |
| Timeout | Report environment, operation, task, request/process ID, last status, elapsed wait and next supported status check; timeout is not failure proof or retry permission |
| Stale source, target or session | Refresh authorized evidence and start a fresh Core preflight and Task Hook validation; previous lookup/preview/approval is not reusable for changed values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICT_HANDOFF | decision | 60 | execution_gate | import_ready->ICT_READY;identical->ICT_UNCHANGED;read_complete->ICT_READ;failure->ICT_ISSUES | ICT_DESIGN | stop | Classify validated operation: import requires supported source, active Run Book, applicable pending-check warning issues and task-owned disclosure before unchanged Core preview; identical/read branches submit nothing |
| ICT_READY | terminal | 70 | terminal | none | ICT_HANDOFF | stop | Return completed preflight/disclosure and pending native checks; import still requires normal Core approval and no Fusion write has occurred |
| ICT_UNCHANGED | terminal | 71 | terminal | none | ICT_HANDOFF | stop | Return verified identical-object skip with comparison coverage; no import or change was submitted |
| ICT_READ | terminal | 72 | terminal | none | ICT_HANDOFF | stop | Return declared read-only observations and limits; no import or change was submitted |
| ICT_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking business issues and one supported next action; keep internal technical diagnostics out of end-user messages |

## Source Mapping

| Source | Supports |
|---|---|
| core/data-loader/SKILL.md and core/data-loader/task-hook/SKILL.md | Immutable preflight artifact, ordered rule results, Task Hook preview/approval/archive verification, unchanged persisted envelope, one-shot approved submission and later status request |
| Effective task catalog and generated pillar metadata | Exact task identity, CSV support and FSM import mode |
| Manage Intercompany Organizations conversion-type contract copied into ora_reference_lookups.md | Read-only conversion-type reference validation and failure boundaries; no live lookup was performed during authoring |
| Manage Intercompany Organizations ora_error_handling.md | Developer-selected task-owned disclosure, warning-issue transport, unchanged Core preview, shared-generator boundary and partial-result recovery pattern |
| Oracle 26D FSM and Financials references in sibling resources | Package preservation, processing intent and update restrictions |
