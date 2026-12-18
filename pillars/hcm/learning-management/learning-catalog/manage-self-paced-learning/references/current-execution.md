# Current SPL execution contract

This is the current entry point for ordinary creation, update, activation or
[immediate deactivation](deactivation.md).
For multiple requested creates, use [batch creation](batch-creation.md): one source,
one retained Core session, one approval and one submission for all ready items.
For homogeneous existing-item updates, use [metadata and CAP updates](existing-item-updates.md)
and batch contract v2. [Business workbook intake](business-workbooks.md) preserves
sheet/row/cell provenance, per-row CAP choices and Course relationship intent.
The grouped acceptance harness in `fixed-execution.md` is optional test orchestration.
Immediate deactivation discovers the current timezone automatically through the
existing Profile Options REST skill. Its effective-session-first/exact-user
fallback and pre-approval refresh are owned by `self_paced_deactivation_intake`;
Regional Preferences UI navigation is not part of new preparation.
Historical accepted archive receipts keep their validation contracts 1–3. New
loads use Core's retained session and validation contract 4. Never manufacture an
archive hash or use a historical approval to start a new load.

After load acceptance, use [durable completion](durable-completion.md).
Batch monitoring continues into the task-owned evidence collector, approved
media/index dispatch and exact specialist-search verification. Resume a terminal
receipt with `--complete`, never a new creation session. The shipped owner
collects its processing evidence automatically for supported creates and
bounded sparse metadata updates;
do not add a customer-authored processing-review gate or stop at a handoff.

## Customer interaction and accepted proposal

For ambiguous links and file/folder repository sources, first apply
[repository content preparation](repository-content.md). It declares the
source-read step, existing-connection prerequisites and reviewed all/selected
file scope. Each selected file becomes one ordinary File row; source versions
and exact staged bytes are bound before existing execution. No new Source kind,
loader field, login or bypass of the current gates is introduced. A learner URL
does not enter that retrieval step.

Use [friendly intake](friendly-intake.md) to discover current format and content-language
choices before completing the proposal. Show readable names, review evidence-backed
suggestions, and collect the remaining questions together. Enabled content languages
remain available regardless of installed Fusion interface languages.

Show supplied title, source, format and target together with the defaults:
Fusion-generated number, Open, system-default CAP, Active (published) and unspecified
optional values omitted. Preserve supplied choices. Ask only for unresolved
business choices, together. Continuing accepts those choices for preparation;
it does not authorize creation. No repeat question is needed for a choice the
user has already made.

Use `self_paced_intake.normalize` for every declared reader, including workbook
and conversation. `confirm_creation_options` records accepted options.
`to_request(proposal, row_ref, context=...)` is the sole proposal-to-request
conversion. Resolve CAP and format through their current owners, then initialize
the durable import key before collecting request-bound evidence.
`validate_request(proposal, request)` must pass before preparation and again at
approval. Revision, fingerprint and accepted values must match. A correction
creates a new proposal revision and fresh preparation; it never reuses approval.
The execution row ID includes the revision, so correction can initialize a new
attempt without overwriting the original import key. The intake row stays stable.
The request may acquire resolved codes and technical linkage, but cannot acquire
unrequested optional business values.

## One capability table

`self_paced_workflow.CAPABILITIES` owns capability labels and checks; intake,
binary preparation, captured-input validation and processing planning consume it.

| Source/operation | Capability | Consequence |
| --- | --- | --- |
| Open or Private AICC URL creation | Supported, subject to current readiness | Preserve explicit AICC URL intent; resolve the enabled HACP type and launch externally. |
| Open or Private Web URL creation | Supported, subject to current readiness | Validate HTTP(S) syntax locally. |
| Open or Private PDF, MP4, PPTX/PPSX, SCORM 1.2/2004, cmi5 or AICC/HACP ZIP file creation | Subject to current target checks | Validate deployed registration/linkage, processing and final status. For cmi5, use [the package and Data Loader contract](cmi5-content.md). |
| Private User Group/Person audience selections | Dependent standalone Core Data Loader load, subject to readiness | Use [catalog visibility and audiences](catalog-visibility-and-audience.md); verify references before parent creation, then approve the audience-only Core load and independently verify every association. |
| Existing Assessment questionnaire on a new SPL | Subject to current target checks | Use [Assessment questionnaires](assessment-questionnaires.md): exact active subscriber/name/code/version, parent + content in one Core upload, independent association readback. |
| New Self-Paced Learning with Evaluation (any supported content format) | Subject to current target checks | Use [Evaluation questionnaires](evaluation-questionnaires.md): separate active WFL selection, qualified learnerFeedback row in the same load, exact capture and feedback readback. |
| Questionnaire authoring, existing content replacement/deletion | Unsupported by the Assessment create adapter | Preserve the request and identify the required operation contract. |
| Existing Open/Private item update / separate activation | Existing qualified adapters | Keep sparse intent, current identity/state, field checks and separate exact approval. |
| Immediate deactivation of one Active Open/Private item, including existing usage/dependencies | Data Loader PATCH, subject to current target checks | Use [deactivation](deactivation.md); preserve content, require enabled reason and discovered administrator timezone. Future dates, provider items, reactivation and deletion stay blocked. |

New file creates use explicit `learningItemStatus=ORA_ACTIVE`. Web/AICC URL
creation also uses explicit Active by default, current target readiness and the
normal Core preview/approval under [publication and recovery](url-publication-lifecycle.md).
Historical success proofs and other users' project artifacts are optional diagnostics,
never creation prerequisites. Disclose publication risk in the business preview.
Staged Draft/content/activation is optional, preserves final Active intent and
requires a separate activation preview; do not choose it automatically.
`creation_options` and the request bind `publication_intent=publish`; the final
load preview includes Active/published intent. Completion requires parent
`ORA_ACTIVE`, `learningItemDraftExists=N`, `learningItemPublishedExists=Y`,
exact content identity, usable content, and the normal processing/search checks.
Import and processing are separate stages; pending content or a Draft parent
cannot count as published. Do not send a second create or invoke collection
`publish` to repair an unexpected lifecycle result. Report the mismatch and use
the existing-item activation workflow only for a verified Draft starting state.
Pending Processing with Active URL content needs its separate qualified recovery.

An explicit Draft choice uses `confirm_creation_options(..., initial_status='Draft')`
and binds `publication_intent=draft`. Verify Draft/Y/N and report any unexpected
processing transition rather than silently changing the user's choice. Retained
proposals and accepted submissions without publication intent keep their original
contract on resume; changing them requires revised preparation and approval.
Legacy `final_status_intent` constraints retain their reviewed-evidence checks.

For file intake, `resolve_file` binds the accepted file reference to the private
staged path and content format, computing byte count and SHA-256. It does not
fetch files. For a repository source, use its declared preparation adapter
before this resolver. `validate_request` rechecks that association and bytes. Resolve the
content language names during file intake if none were supplied, using reviewed
reader evidence or the grouped language question. A
`foundations.file_lifecycle` owner finding is required only for an explicit final
status constraint, not for ordinary file uploads.

For new PDF creation, use `self_paced_pdf_choices.accept` and `stage` under
[PDF opening choices](friendly-intake.md#pdf-setup-and-opening-choices). The
version-2 `fusion_default` resolution binds the accepted proposal and current
target/principal/Run Book observation to the file association. Its
`content_options` contains only `displayMode` and `autoLaunchOnPageOpen`;
omit storage and delivery provider numbers entirely. Do not append options
directly to request inputs. Current loader and REST metadata must permit the
omission; mandatory or unknown provider metadata blocks, without an exception.

Opening choices expire after at most 15 minutes for new preparation; refreshing
them preserves accepted preferences. `resolve_file` retains source bytes' digest
and the policy for request replay. Old accepted explicit-provider receipts retain
their original interpretation. Unsubmitted legacy setup selections need a new
proposal revision and preparation, never a rewritten approval.

Fusion owns default-provider selection; preparation does not claim to have
inspected or proved unique provider configuration. Readback records both assigned
provider numbers and requires agreement between the content collection and its
independent item read, alongside attachment metadata and normal completion checks.
Show readable opening choices; keep provider details in diagnostics.

## Numbering and reusable capability

[Generated numbering](generated-numbering.md) owns the current v7 contract.
Omission means Fusion generation; an explicit customer number remains supported.
v7's qualified server-generation exception applies to ORA_Y/REST mandatory flags;
other required fields and explicit-number rules still apply. Hidden title-field
queries are permitted only through the qualified guarded-discovery implementation,
with current query checks, two positive controls, a negative control, complete pages,
an immediate empty baseline and independent number/ID verification. Never use the
hidden field as a general catalog search fallback.

Ordinary creates use `self_paced_registration_audit.observe_deployed` to bind
current deployed registration and Describe. Omit the number without requiring
source-code review, deployment-label matching or prior successful uploads. Keep
import-key validation, query controls, exact preview approval and post-load identity
verification. Historical acceptance evidence may help diagnosis but is not a gate.

New preparations never scan other project folders for capability acceptance or
replace failed target metadata reads with developer-machine evidence. A fresh
ZIP installation and a different user follow this same path. If the target has
fewer than two suitable existing items for guarded automatic-number recovery,
retain all choices and ask for an exact business number using
`SPL-NUMBERING-CHOICE`. Convert an explicitly supplied number through the same
proposal revision workflow and use the existing explicit-number path. Keeping
automatic numbering pauses this request; never create control items or silently
change numbering. Current identity/read failures remain separate blockers.

Explicit-number creates and PATCH use `observe_ordinary`, which computes
operation/key/attribute findings from the complete current deployed metadata.
For PATCH, first collect the [typed date-transport evidence](existing-item-updates.md)
for the current REST resource and VO mapping. Require the REST override, reviewed
persisted `EFFECTIVE_DATED` mapping, and uniquely staged, body-excluded date controls
to agree. Public `DateEffectivity` is a display value and may be null; comparing it
to an internal code does not qualify the mapping. Unknown or expired mapping
evidence remains blocked. Runtime mapper execution is not claimed by this observation.

## Preparation, capture and one approval

1. For files, select the transfer route automatically from raw size before
   DAT preparation: at most 20,000,000 bytes uses inline Base64; larger files
   use [Learning Common chunked REST upload](deferred-upload.md) and a completed receipt,
   then metadata-only DAT. Obtain the exact separate transfer approval before
   its writes. For SPL attachment plans select `--completion-policy server_acknowledgement`
   under [Redwood completion](redwood-chunked-upload.md); full-file tracker
   download/hash verification is not a pre-create prerequisite. No inline
   fallback is permitted above the threshold. Prepare
   the qualified DAT/XLSX through existing Core-backed helpers. Core capture,
   immutable private source checks and live validation remain required.
   `preflight_source` measures serialized source before opening Core; capture
   is measured again before rule evaluation. Source hashes and raw lengths
   remain bound even when the DAT contains no file bytes.

2. Run `self_paced_session_runner.py` in default `--mode ordinary`, with request,
   evidence, source, task-context, sequence and checkpoint. For creates include
   `--proposal`. Store the checkpoint in
   `project/{project_id}/state/manage-self-paced-learning/attempts/`.
   No case IDs, test manifest, fixed-results file or auto-approval instruction is
   required. The host hashes relevant execution dependency files directly from
   the filesystem, so ordinary execution supports ZIP-extracted FSCR folders
   without Git or a `.git` directory. Source edits, additions and removals still
   block submission; project evidence and transient caches are excluded.
   The host passes the selected project Run Book ID to Core with a private
   temporary `--run-config`; it does not rely on a global loader Run Book setting.
   Core owns authentication, transport, serialization, validation preview and approval.
3. Consume the actual Core capture in memory. Run
   `self_paced_load_session.validate_captured`; `catalog_preflight.assess` accepts
   `spl_event` for current final validation. Compare populated fields and rows to the exact request and require
   headers to follow current template order. Do not serialize unused fields from
   populated sections: a downloaded template can advertise attributes rejected
   by the deployed import validator. The historical archive
   checker applies only to historical archive-bound requests.
4. Present the deterministic SPL business summary together with Core's unchanged
   validation Markdown: target, operation, title, format, source, resolved CAP,
   visibility, status, numbering and omissions. Both derive from the request
   already checked against Core capture. For file creates, the live adapter also displays the exact conditional media/index jobs and their global scope. Ask one final approval covering the load and those jobs; Core's validation table stays unchanged. A load-only reply passes include_followups=false to the host approval command.
   Earlier defaults acceptance and approval of a repair plan are insufficient.
5. Immediately before sending that approval, check proposal revision, current
   target/registration, source stability, evidence freshness and the empty title
   baseline. Reserve the attempt. Send once. Bind accepted receipt and validated
   capture fingerprint to the request; never persist Core preview IDs or Core load approvals. The accepted record may retain separate receipt-bound ESS consent for the jobs disclosed in that live preview. Direct `LiveSession` callers must supply the selected `project_id` for file creates; the ordinary runner supplies it automatically.
6. For a multi-item create, use the [batch monitor and batch follow-up handoff](batch-creation.md); do not create separate member loads or reapprove their follow-ups. For a single item, monitor the accepted receipt through Core status. Read back exact parent,
   generated number, content and requested lifecycle state independently. If
   processing is needed, use `self_paced_post_import.plan_submission` with the
   accepted receipt, capture fingerprint and completed load (or the declared Warning attachment reconciliation). Use `self_paced_post_import.followup_handoff` with independent task prerequisites, predecessor results and duplicate checks to consume the receipt-bound ESS consent. Validate and reserve its Core envelope, submit once and poll automatically without another approval. Legacy receipts without this consent need one approval of the remaining exact jobs; the archive-only planner is historical compatibility only.

## Recovery and batch policy

The recovery record distinguishes `reserved`, `approval_not_sent`,
`submission_uncertain` (first possible send), and `accepted` receipt. A generated
title claim also records `submission_started`. Checkpoints are atomic and claims
are locked. A failed final check before the send records zero attempts and a
classified diagnostic. `release_zero_attempt` checks that proof under lock and
records an audited release; absence of a receipt alone never proves zero attempts.
Choose a new checkpoint path when resuming a released request, preserving history.
Unknown, killed or possibly submitted sessions remain reserved for reconciliation.
Pass the original preapproval `--evidence` to the attached monitor so it can qualify a disabled optional loader stage from the exact registration bound to that submission. Do not refresh or replace that evidence for settlement.

Successful verification settles the guard; ordinary completion must also mark
its attempt checkpoint VERIFIED through the receipt-bound completion operation.
Call `self_paced_session_runner.settle_attempt` after independent verification;
it settles both the attempt and generated-title claim and retains the last load
and verification result. A separate completion summary does not close either
ledger. Preserve a reconciled loader Warning as Warning in the monitor record.

When resuming an item with an accepted receipt and unfinished checkpoint, resume
the declared read-only status/readback workflow automatically for that receipt.
Use current evidence and the original bound request/facts; never infer completion
from an earlier chat summary or manually relabel the checkpoint. Unverified
reconciliation blocks another write to that item, not independent creates. For terminal
file Warnings, follow the [attachment reconciliation and settlement
procedure](file-content-dataloader-procedure.md#terminal-warning-and-attachment-reconciliation).

Ordinary independent items, including Fusion-generated-number creates, may proceed
while earlier items are loading or awaiting verification. A multi-item request
uses one combined import with one approval and receipt; retain each member’s
verification and content association under that shared receipt. Do not
replay an attempted request or write again to the same unsettled item/title.
Dependent work still requires its prerequisite to verify. Grouped tests honor
their declared failure policy: `stop_on_uncertainty` pauses on an uncertain
submission, while `continue_independent` permits unrelated items. An accepted
load awaiting verification alone does not block independent items.

## Durable identity and diagnostics

Local project request/evidence records may retain the minimum exact environment,
host, verified principal and Run Book identity needed for request binding and
resume. Routine exports and diagnostics redact these identities. Never persist
credentials, tokens, binary bodies, sensitive learner URLs or raw remote responses
in the project. Existing EvidenceStore content protection remains required.
The final approval displays the exact target and supplied source to the user.
Safe diagnostic code, stage, failure class, cause and next action are preserved
through collection, capture, session and recovery records. Remote body text is
never copied into the public diagnostic.

## Completion validation

Verify the generated number, exact content and requested final status through
the selected workflow's readback and processing checks above. Offline developer
tests do not count as live acceptance and are not prerequisites for customer
execution. They are maintained in the development checkout and excluded from
the release distribution.

### Rejected import reconciliation

A terminal import-header failure with no load phase started is reconciled through
`self_paced_session_runner.settle_rejected_import`: retain complete Core status
and diagnostics, confirm zero objects/lines loaded, and perform a fresh qualified
empty-title check. Record `FAILED_NO_CREATION` with the original receipt. Prepare
a corrected artifact and obtain a new Core approval; never automatically retry.
A missing receipt, an empty title alone, or partial/unknown load status cannot
release the prior attempt.

### Live create readiness

For a new item, evaluate current loader registration and CAP owner observations
through `self_paced_update_readiness` as well as the qualified create snapshot.
The evaluator checks POST mappings and the selected active/default profile under
current all-items authority; it does not fabricate grants or accept caller pass
flags. Missing or mismatched observations remain blocked before Core capture.

## Asset-only requests

Cover-art/trailer additions on an existing item select
[Add Learning Item Assets](cover-art-and-trailers.md), which currently blocks until a declared asset workflow is available. Do not send these requests to the parent/content
load session or use the asset route as a Data Loader fallback.

## Add Evaluation to an existing item

Use [the standalone Evaluation Data Loader route](existing-item-evaluation.md) and
`self_paced_evaluation_session.py`. It adds one feedback child after preservation
and exact approval checks; it does not use the ordinary parent update/create runner.
