# Fixed SPL execution manifests

Use this workflow when the user requests a finite grouped test run with explicit
authorization for each exact preview and relevant execution dependencies held stable. It does
not create standing authorization or a detached background service.

This is the optional grouped acceptance wrapper. Ordinary execution, approval,
recovery and retention are governed by [current-execution.md](current-execution.md).
Historical test receipts keep their original versioned policies. Business eligibility and the seven verification dimensions
are authoritative in [state and verification](state-and-verification.md).

## Current Core compatibility gate

Core Data Loader now validates, previews and consumes approval in one live
interactive session. Saved preflight envelopes, approval files and archived
preview handoffs are retired. The historical `self_paced_write_handoff.prepare`
and `preview` entrypoints therefore stop before writing files, with
`SPL-RETIRED-HANDOFF` (`catalog_mismatch`, owner SPL).

`scripts/self_paced_load_session.py`, relative to Learning Catalog, validates
Core's captured `records` and `nativeSources` directly against exact SPL intent
and fresh owner evidence. Native captures use the existing Core metadata parser
and SPL row checker. It never rereads source paths, serializes new DAT, obtains
approval, uploads, or initiates. Passing this check means inputs validated,
not write eligible. Actual Core tuple events and their JSON representation are
covered by synthetic, transport-mocked integration tests.

Use Catalog's `self_paced_workbook.prepare(schema, values, output)` for new SPL
workbooks. It reuses Core's attribute normalizer and SourceRef predicate, retains
registered sheet order/hierarchy and supported header-only unused sheets, and
never creates placeholder records. Explicitly supplied helper values are errors,
including blank values. Existing files cannot be overwritten by this helper.
`obsPersonDetails` retains its registered content parent. When the template's
dynamic `learningItemDFF` lacks a loader component, require current public
Describe to identify it as the WLF parent DFF; fingerprint that metadata and
allow its headers only. Missing qualification blocks preparation, and populated
DFF rows remain unsupported. Do not invent a component or its write keys.
The registered root/content keys and required business values still pass the
ordinary operation-specific readiness checks.
The nine required sections remain qualified. A current template may additionally
publish `relatedMaterialsBinaries` beneath `relatedMaterials`; retain it empty
only after its unique loader attributes, component/actions and matching child
Describe validate. Include it in full registration inventory and qualification.
Do not drop the section, populate attachment rows or accept arbitrary new sections.
Legacy nine-section templates remain supported with their original evidence.
The qualified keys remain parent learningItemNumber ORA_SURROGATE_KEY/LOCAL,
content.contentId ORA_SURROGATE_KEY/LOCAL, and content.learningItemNumber
ORA_PARENT_SURROGATE_KEY/PARENT. Newly published SelfPacedImportKey or
SelfPacedContentImportKey requires qualification before affected preparation.

Preparation retains versioned registration contracts: v2 covers all sections,
v3 adds published-import-key owner qualification. Historical v4 omitted the
content parent number; v5 requires the same explicit number on parent and content
while retaining the shared import key. Version 7 omits both numbers and uses the
shared key, with fresh v5 source qualification and guarded discovery. Registration v5 with source qualification v3
remains valid only for explicit-number creates. Follow
[generated numbering](generated-numbering.md) for generated-number gates. Follow [intake-and-registration.md](intake-and-registration.md)
for initialization and the operation-specific checks. In every version, all template sections,
attribute details, actions and hierarchy are fingerprinted, including empty tabs.
Captured-input checks validate **every section/header** before comparing populated
rows to intent. Unknown/duplicate headers, SourceRef helpers, duplicate sections
and unqualified hierarchy block both workbook and native DAT captures. Native
metadata uses Core's parser; no empty METADATA section escapes validation. Recheck
the full published contract before approval. Historical receipts keep their
original contract; old preparation cannot authorize a new session without refresh.

For new submissions, `LiveSession` implements validation contract 4 using these
public events and the retained Core process handle. It validates captured values
against exact intent and all fresh preflight requirements except the retired
archive-file gate. Core owns and checks subsequent serialization integrity. This
is the session equivalent of SPL's final-artifact check; it does not waive field,
registration, content, impact, identity or Task Hook validation. SPL resource
references to final DAT/ZIP checking apply to historical contracts 1–3; current
Task Hook evaluations use this exact captured-row check instead. No generated
archive exists before Core's approval under the current owner contract.

After evaluated Task Hook rules are accepted, retain the current preview only
in memory and present its exact Markdown. Consume approval once. Only the same
process's successful initiation report can supply the one accepted content ID,
request ID and data-set name. Save those identifiers, validation/acceptance times,
business-request binding, original independent baseline/facts fingerprint and
registration fingerprint. Independently match all three identifiers through
Core's full status reader. Missing, duplicate or interrupted acceptance is
unresolved, never a retry. Historical contracts keep their original archive
checks. Never fabricate a hash or access private Core session state.

`self_paced_session_runner.py --help` documents the attached public-protocol
host. It requires the fixed manifest, source freeze, results, reconciled complete
project receipt inventory, request, independent evidence, source workbook and
active task context. Retain its process handle with stdin open; do not detach or
redirect its input/output to a file. Evaluate its captured event through the
declared resources, send the standard `rules` and `preview` commands, then send
`{"command":"approve","user_authorized":true}` only when the user has explicitly
authorized that exact manifest entry. The runner checks source/intent/dependencies
and same-item settlement again, writes an uncertain-attempt checkpoint before
approval, and writes the accepted receipt afterward. It neither reads saved
approval tokens nor treats manifest READY as authorization. A surviving uncertain
checkpoint prevents replay. Process loss needs reconciliation and fresh consent.

The runner disables terminal echo and canonical input buffering while attached,
then restores terminal settings. This prevents long JSON rule commands from being
truncated by a PTY. Supply all six resources in the returned order. Every result
has `source`, `status`, `issues` and `changes`; issues are objects with `severity`
and `message`, and changes are objects with `path`, `before`, `after`, `reason`.
Use an empty `changes` array when no data change is proposed; never put explanatory
strings there. A finding cannot modify captured values. Display the accepted
Core initiation report emitted with the retained receipt before monitoring.

SPL identity collection uses enrolled Core OAuth endpoints and Core's managed
external cache. Explicit repository-cache overrides remain rejected. Trust,
Keychain setup and interactive login belong to Core authentication; no secrets
or trust overrides belong in the manifest or project.

## Preparation and freeze

Reconcile all retained requests before preparing new requests. Separate item
and content persistence, loader result, ESS settlement, catalog processing and
search visibility. Historical failures remain failures after successful fixes.

Resolve exact target, principal, Run Book, task, identity, reference values and
coupled settings. Group compatible scalar fields on one item per load; preserve
every omitted field and child. Activation remains a separate status-only load.
Keep missing fixtures at field-level scope. A rejected or blocked requested
field cannot disappear silently from a grouped request.

`scripts/self_paced_execution_manifest.py` checks a finite versioned request
list. Each entry records its ID, exact request, case IDs, prerequisites, expected
effects, preserved state, readiness/blockers and maximum one attempt. READY
entries have complete requests; BLOCKED entries name their missing qualification.
All entries use one target/Run Book/principal and the SPL task. New version-2
manifests require constraints.excluded_case_ids and constraints.prohibited_field_values
(a field-to-values mapping). The current Run Book excludes G14 and the values
ORA_FORM/ORA_FORM_QUESTIONNAIRE for learningItemLearnerDataCollectionTypeESS.
Historical version-1 manifests retain their original g14_retry=false exclusion.
Policy changes require a new reviewed manifest; they cannot qualify an operation.
`after` controls order only; `depends_on` requires PASS and VERIFIED.
Pending prerequisites wait; settled unrelated failures do not become success
dependencies. A future item ID may come only from `identity_from` naming its
verified exact-number create. Resolve it again before preparing the update.
Normalize generic description to long description before checking captured rows;
derived-description remapping requires explicit agreement recorded with intent.

Before seeking authorization, complete allowed repairs and tests, then record
versions and `source_snapshot(..., relevant_only=True)`. Include any project runtime scripts in
`project_scripts`. The snapshot covers the SPL runtime and declared Core dependencies,
including local configuration fingerprints without disclosing their contents. Unrelated
repository edits and tests do not invalidate this execution scope. Preserve
pre-existing local changes. Disable source edits, formatting and Git mutations
during execution. `require_frozen` checks before each write and at handoff;
fingerprints detect changes and are not an OS filesystem permission boundary.

## Authorization and execution

Present the exact completed business-request manifest for user authorization.
The user authorizes each exact Core preview once. An explicitly requested finite
automatic acceptance run may use Core's own same-request authorization contract;
ordinary creation never requires the words `auto-approve`. The
manifest is not a saved Core approval. Each actual preview and approval belongs
to its own retained live Core process. Preserve Core's prescribed preview
output; do not add a second approval gate for the same action.

Immediately before each attempt, check the unchanged manifest/source, fresh
owner findings and the complete current project receipt inventory. Refreshing
read evidence does not authorize changed values. Use `next_row` only to select
work; its output never grants write access. Failed prerequisites block their
dependents. Honor the declared failure policy: stop_on_uncertainty pauses on
uncertain submissions; continue_independent permits unrelated items, including
Fusion-generated-number creates. Accepted loads awaiting verification do not
block independent items. Unsettled same-item writes always wait. No extra requests, automatic
splitting, substitutions, replay, ESS submission/cancellation or REST fallback.

A recorded BLOCKED or NOT RUN entry may be reconsidered only with submitted=false,
integer submission_attempts=0, no receipt/submission/checkpoint, and no uncertain
attempt. The runner also checks that its attempt checkpoint does not exist and
reconciles the project-wide inventory. Missing proof remains blocked. Reevaluate
dependencies, settlement, policy, source/manifest bindings and fresh readiness;
selection itself never grants authorization. Retain prior blocker history in
the selection result and eventual attempt. Explicit manifest exclusions stay
excluded; attempted, failed or uncertain submissions are never reselected.

For the monitor API, `before_submission` requires
`project_rows`: all current attempted rows across project batches, each with
environment, host, object_key, status and monitor. Reconcile this inventory
against the project's complete accepted-receipt list and pending attempts;
do not supply an empty list merely to bypass an unresolved execution. Unknown,
paused or retrying executions block another write to that item. Independent
items can continue under the user's selected failure policy. Unknown identity
remains a project-level reconciliation blocker.

## Monitor and report

Retain loader observations and ESS execution evidence separately.
`self_paced_run_state.record(..., ess=...)` takes a complete, fresh Core hierarchy
bound to the exact request: binding, provider `core.fusion-api.ess-job-submitter`,
request_id, observed_at, complete and requests. Each request row supplies
request_id, raw state and explicit child_request_ids. Follow only returned,
qualified child relationships with Core's declared read-only reader. Missing
child enumeration, disconnected nodes, cycles or disappearing known requests
cannot establish completion; never invent a complete hierarchy from a parent
status. Do not use Core's broad terminal/success heuristic for `ERROR_AUTO_RETRY`.

Monitor contract 4 additionally accepts kind=operator_inventory_v1 for failure
settlement. It binds the exact receipt, request_id and request binding to an
attestation and separate individual Core observations. The attestation has
source=operator, source_reference, exact statement, declared_at, complete=true,
root_request_id and request_ids including the root and all descendants. Preserve
its original provenance and time; no parent/child edges are invented.

Use collect_operator_execution with the existing Core reader. Each observation
retains provider=core.fusion-api.ess-job-submitter, request binding, exact request_id,
raw state and observed_at. Validate the Core response's read-only flag, request
identity and target. Reads must follow the latest loader observation and the
attestation, be within the existing 15-minute evidence window and not future-dated.
Every known request must remain present. Missing/duplicate/misattributed IDs or
observations reject qualification; running, paused, retrying and unknown states
remain pending. Terminal errors/cancellations can settle failure, never establish
load success or authorize replay. Error text is diagnostic, not a settlement
prerequisite. Never manually set an execution_settled flag to bypass validation.

A successful current-session data set for the one-parent route may establish
execution settlement without a universal full worker-tree prerequisite: require exactly matched request,
content and data-set identifiers, complete diagnostics, successful transfer/import/
load/post-processing phases, one total/loaded object, zero failed objects, exactly
two loaded lines for Web URL create, three for uploaded-file create, or one for parent PATCH, and zero
unprocessed/held/skipped/error rows. `self_paced_load_result.observe/completed`
validates this evidence. Integral numeric/string counts remain equivalent.
Missing diagnostics or phases keep the result unverified. Known pending, retrying
or cancelled workers override an apparently successful data set; do not forget
known children when a later read omits them. Failed/uncertain executions require
additional attributable settlement evidence and remain resumable and a same-item
write barrier. Successful parents never override cancelled workers or failed
counts. Catalog processing remains a separate seven-dimension finding.

For a binary uploaded-file row with a terminal Data Loader `Warning`, use the
[file-content attachment reconciliation](file-content-dataloader-procedure.md#terminal-warning-and-attachment-reconciliation).
Record the raw load as `Warning`; a matching server attachment can establish
that row's upload success for separately approved post-processing, but cannot
turn the loader data set into a successful one-parent settlement.

For the one-parent route, only qualified execution settlement and all seven
independent readback dimensions may complete a row. `resume` can reopen
legacy data-set-only terminal checkpoints to read outstanding execution state;
it cannot resubmit or reopen an already settled execution as a new load.

Dispatch due Core status reads every 30 seconds before other work, for at most
30 minutes. Store actual dispatch/observation times. Stop/resume affects local
monitoring only; a timeout retains the receipt and outstanding item barrier.
Lost Core session handles require fresh validation and authorization, never
approval replay. If interactive authentication is needed, stop affected work.

Use the attached read-only `self_paced_monitor.py --project ... --request ...
--checkpoint ... --evidence <original-preapproval-evidence>` process immediately after acceptance. It persists dispatch
before each read and schedules the next read from that dispatch, with no overlapping
polls or reporting work between due polls. Slow reads do not create overlapping
requests or bursts of catch-up calls. No new poll starts after the 30-minute
deadline; an in-flight Core read retains Core's transport timeout. Interrupting
the process retains the receipt and same-item barrier; `--resume` opens only a
new observation window for that same unsettled receipt. A not-yet-visible data
set has unknown counts. Failed data sets with unavailable worker enumeration
remain unsettled. This monitor cannot submit, replay or cancel Fusion jobs.

For a retained operator inventory, add --operator-inventory <project-file> to
the attached monitor. It verifies the current principal and reads only those
explicit existing ESS IDs through Core. --check-once performs one reconciliation
without reopening a polling window; --resume continues bounded monitoring of
the same receipt. Neither option permits submission. Read-only authentication
failure stops affected work. The known ORA_IN_PROGRESS code is displayed as
In Progress with its raw value retained; unknown codes remain Unknown.

## Compact independent evidence

Use self_paced_evidence.EvidenceStore(project).save(path, evidence) for new SPL
readiness observations and .load(path) before all validators. The attached runner
hydrates its --evidence input automatically. The helper's CLI supports --project,
--input and --output for already-sanitized independent project evidence.

Format spl.evidence.v1 retains content_sha256 and payload; only large Describe,
attribute and registration metadata is replaced by digest-checked project-local
references. Identical blocks share one immutable file in the Catalog evidence-store.
Hydration reconstructs the exact original values and facts/baseline fingerprints.
Bindings, observation times and expiries remain per observation; deduplication
never renews evidence, reuses another target's findings or suppresses required reads.
Missing/corrupt/out-of-project references stop validation. Existing observations
cannot be overwritten with different content. Historical full files remain readable
without migration. Never persist Core captured events, previews, approvals or secrets.

Keep one full source-freeze snapshot per phase. The runner writes only its digest
comparison and changed-file names to each row's source-check.json. Preserve one
per-load checkpoint with polling history and one current coverage/report set;
append outcome history instead of copying entire prior-current directories.
Reference existing source witnesses and receipts rather than copying them. Reuse
the attached runner; do not generate a script per field group. This release does
not delete, relocate or compress any historical project evidence.

At every stop, report PASS/FAIL/BLOCKED/NOT RUN with live/offline/rejection mode,
all receipts and unresolved outcomes, field/state coverage, SPL-AT mapping,
record inventory, named owners/actions, current validation results, source-freeze
comparison and project token accounting. Unknown processing remains
AWAITING_PROCESSING_VERIFICATION. Finishing attempts with blockers does not
complete the Run Book. Preserve original baselines for later read-only checks.

### Optional loader post-processing stage

`self_paced_monitor.py --evidence <original-preapproval-evidence>` hydrates the
unchanged evidence and supplies its loader registration to the status reader.
The retained submission fingerprints that exact registration. Only an explicitly
returned null `PostProcessStatus` can be qualified when this original, fresh-at-
validation, request-bound `learningSelfPacedItems` registration explicitly contains
`PostProcessEnabled` disabled and `PostProcessEnabledMeaning: No`. Preserve the
raw null and its receipt-bound basis. A missing status, enabled/unknown/wrong-target
registration, running/error stage or mismatched fingerprint remains unresolved.
All other stages, counts and diagnostics still need clean complete success.
Historical submissions without this registration binding retain strict status
verification. Do not refresh evidence later to manufacture the original binding.

This qualifies Data Loader settlement only. Publication, content identity and
item-specific processing retain independent readback. The existing 30-second,
30-minute bounded monitor and same-item replay protection remain in effect;
independent items may proceed without waiting for an earlier item's verification.
