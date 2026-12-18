# Learning import through the live Data Loader session

For a Learning import or upload, use the existing `core.data-loader` live
session. The Learning launcher at `scripts/learning_import.py` selects a
Learning task and replaces itself with Common's `learning_data_loader.py` adapter,
which composes the unchanged Core session in the same process through its
existing callback interfaces. The adapter classifies a closed connection as an
uncertain outcome; it neither retries nor replaces Core functions or changes
Core approval. The launcher does not make a
Fusion write. The Core session validates the source against current Data
Loader metadata, creates the ZIP in memory, uploads it, and initiates
`IMPORT_AND_LOAD` after its live preview receives the required approval. Do not
send a direct REST POST to a Learning resource, UCM, or the import action.

For a Manage Learning Paths creation workbook, the adapter reads `Path`,
`Sections` and `Activities` with Core's parser and prepares canonical rows in
memory before Core's business-object sheet-name check. It computes the task rules
in the same session; Core retains preview, approval and serialization. See
[Learning Path workbook submission](../../learning-catalog/manage-learning-paths/references/creation-validation.md).

## Core reuse and Learning compatibility

`learning_import.py` validates its normal arguments and invokes the existing
Learning Data Loader entry point in the same Python process. This preserves
stdin/stdout, exit status and live approval authority on Windows paths containing
spaces; do not create a per-run session wrapper or restore approval from disk.
Supplier creation uses the packaged
[coordinator](../../learning-resources/references/supplier-creation.md).
Learning callbacks apply the reviewed internal-domain routing policy per
authorized destination. External destinations keep normal proxy routing;
Core authentication/transport source and orchestrator delegation stay unchanged.

Keep installed Core source unchanged. Reuse available Core behavior and supply
only missing behavior inside Learning; do not patch a shared Core module function.

- Core owns source and companion capture, schema/mapping and payload handling,
  Task Hook checks, the live protocol, approval state, ZIP/multipart encoding,
  upload and initiation. Learning's session assembly calls these existing APIs;
  it does not create another set of parsing rules, loader or approval store.
- Core's `run_session` accepts a factory, and `prepare_loads`/`LoadSession`
  accept transport callbacks. The installed CLI factory does not expose those
  callbacks. Common supplies the small assembly needed to select them.
- Common callbacks call Core's `get_json`, `get_bytes`, `post_once` and
  `upload_once`. They add only a sanitized, stage-preserving `ConnectionError`
  diagnostic. A closed connection never triggers another request. Core's
  existing typed errors pass through unchanged.
  Preserve Core's no-replay rule for the FSCR metadata-regeneration finder:
  although transported as GET, this action-like request must not refresh and
  repeat after an authentication error. Ordinary read refresh remains in Core.
- Resource workflows select their existing per-request direct-routing callbacks.
  Core's metadata client does not expose an opener/timeout callback, so that
  bounded request shim remains in Learning. It uses Core authorization and
  redirect guards, framework constants and the public Core session upload.
  The Learning metadata facade supplies routing at the public request boundary;
  multipart encoding stays inside Core. Learning decodes responses with the
  standard JSON library and keeps malformed response bodies out of errors.
  This retains response-body suppression and write-once behavior. See
  [Resource routing](../../learning-resources/references/internal-environment-routing.md).
- The Learning CLI retains fresh-session, task binding and mapping validation
  before calling Core's protocol. An explicitly selected Core orchestrator
  manifest delegates to Core's unchanged entry point; this does not introduce
  an orchestrator operation into a Learning task contract.

These compatibility additions do not release an incomplete task or authorize a
different execution route. If a later installed Core version exposes the missing
hooks, replace the corresponding Learning addition with that supported API.

## Learning parser transport

For every Learning skill using Core XLSX, CSV or ZIP parsing, use
`learning_core.session_module()`, `loader_module()` or `workbook_module()` in
process, or `learning_import.py` / `learning_data_loader.py` for an existing
interactive Data Loader route. Catalog's existing `shared` / `module` selectors,
Resource sessions and the Learning workbook facade select these providers.
Direct skill invocation has the same requirement. This selects a local adapter;
it does not enable a new task operation or convert a REST workflow to Data Loader.

Learning loads the unchanged Core session, loader and workbook source in private
import namespaces. Their local imports select `learning_processing.py`. Public
Core modules, functions and processing-limit contexts remain unchanged. The
adapter starts `learning_parser_worker.py` with explicit private stdin/stdout
pipes. The worker receives captured input bytes (or a selected read-only media
file reference), a source label, numeric limits and parser options, and reuses Core's ZIP scanning, CSV decoding and XLSX
event parser. It receives no credentials, target configuration or approval.

On Windows, a pending read on inherited approval stdin can block interpreter
startup. The independent parser request pipe removes that dependency. Core's
approval reader continues running before validation, retaining cancellation and
EOF behavior. Parser events stream through bounded frames and queues; the
configured processing timeout terminates and reaps a stuck worker. Closing a
parser also closes its pipes and releases its I/O threads. Archive commands
retain Core's rule that time spent waiting on metadata or approval is not parser
execution time. No input, converted DAT, ZIP or approval is spilled to disk by
the parser adapter.

Core continues source capture, metadata/schema checks, column mapping, date and
action semantics, Task Hook evaluation, preview/approval and post-approval
serialization/submission. Learning's business-intake readers remain distinct
from execution validation. Keep captured rows and business intent matched in
the owning skill; never substitute an intake result for Core session validation.

The review covers all 25 Learning skill manifests:

| Skills / area | Applicable integration |
| --- | --- |
| Courses, SPL, Events | Interactive runners select the Learning session; workbook/preflight readers use the private workbook provider. Audience and Evaluation sessions use the same route. |
| Learning Paths | Workbook preparation, bulk creation, resume and audience sessions use the Learning providers. |
| CAP, Official Communities, Topics, Categories | Existing Catalog import and provider selectors use the adapter, including native CSV/ZIP parsing. Retired saved-envelope entry points remain retired. |
| Classrooms, Instructors, Training Suppliers | Resource sessions, private workbook readers and Classroom helpers select the adapter. |
| Learning Audience | Group workbook intake uses the Learning workbook facade; declared REST operations retain their existing execution route. |
| Assignment Profiles | The existing private Core session provider selects the adapter for staged execution workbooks. |
| Learning Records | Staged HDL input uses the selected Learning import/session route; export, reconciliation and table preparation keep their declared contracts. |
| Recommendation Profiles | Its independent business-intake reader has no Core worker launch; any Core-backed workbook/load operation selects the shared adapter. |
| Learning Configurations, Defaults, Background Processing, External Providers | REST setup operations have no Core parser launch. Apply the adapter if a declared workflow uses Core workbook parsing or Data Loader. |
| Learning Management and the Common, Catalog, Resources, Assignment and Recommendations parent skills | Route applicable child work through these providers; retain child capability/readiness checks. |

Offline regression coverage includes real ten-row Courses and SPL XLSX parsing
with a pending approval pipe, preview generation, validation-time cancellation
and EOF, CSV/ZIP limits and archive reads, process-timeout cleanup and unchanged
public Core identities. Run the pending-pipe tests on Windows Python 3.12 for
platform acceptance; a passing macOS/Linux run does not establish Windows
verification.

### Learning-only input safeguards

Learning keeps the following checks at its entry points while installed Core
source and public Core modules remain unchanged:

- Raw OAuth property reads reject authored keys beginning with `_`. Core may
  still derive its service metadata in memory after that read. The private
  metadata provider checks the lazy OAuth session before token acquisition;
  the Learning release lookup supplies the same guarded reader to Environment
  Information. These checks do not change Core authentication outside Learning.
- Source capture and both Learning Data Loader upload callbacks reject quotes,
  backslashes and control characters in upload filenames before encoding or
  dispatch. Existing task-specific source/path rules still apply.
- Each Learning archive client admits its captured bytes independently through
  the worker. It does not consult Core's private validation cache or inherit
  Core's private archive-client state. Core still owns scan and decompression
  rules. Repeated archive opens may perform additional validation.
- Identity discovery and signing-key reads use a Learning redirect-denial
  callback through the public urllib interface, with Core's enrolled-origin
  authorization retained. No private Core redirect handler is imported.
- SET control cells reject embedded record breaks during workbook capture.
  Learning's DAT line writer also rejects record breaks before serialization.
  Tasks that forbid all SET commands continue to do so.
- Resources bulk workbook intake requests literal-cell checking inside the
  bounded XLSX worker, using the same captured bytes as parsing. No preliminary
  unbounded ZIP/XML scan or source-path reread precedes admission.
- SPL compatibility DAT/ZIP checks stream through the bounded worker, with
  entry, expanded-byte, record and field-count admission. Native Base64 fields
  use the trusted configured file ceiling; they do not raise the host process's
  global CSV limit from attacker-supplied sizes. Content and text validators
  retain their single-member/matching-row and immutable-hash checks.
- SPL SCORM, CMI5 and AICC inspection runs under the worker deadline. Manifest
  reads use Core's actual-byte decompressor, configured XML-part and aggregate
  XML/ZIP budgets, and directory-entry admission before member-list allocation.
  XML rejects entities/DTDs and excessive structure before tree construction.
  A cached manifest is reused for format checks. Large opaque media remains on
  disk; hashing is streamed and file identity is checked across inspection.
- The Resources HTML editor replaces original template slots once, preserving
  supplied marker strings as data and retaining script-terminator escaping.

Run from the repository root with the selected project's current task context
and target configuration:

```text
python3 -B pillars/hcm/learning-management/learning-management-common/scripts/learning_import.py \
  --source <learning-source.xlsx-or-dat-or-zip> \
  --task-context <project-task-context.json> \
  --task-name '<exact Run Book task name>' --sequence <sequence> \
  --properties <target-fusion-properties> --run-config <target-run-config>
```

Repeat `--source` only for members of one load. Supply `--business-object` for
one CSV/XLSX or eligible ZIP when the current Data Loader registration needs an
explicit discriminator. The
launcher accepts `--mapping-edit`, `--accept-mapping-review`, `--token-cache`
and `--no-open-browser` and forwards them to core. It does not accept a saved
preflight, ZIP approval, or a second submission command. Keep the process and
its stdin/stdout connected across the preview and approval; lost sessions need
a fresh validation and approval. The selected task must be routed by the Run
Book to a skill inside Learning Management.

The older Learning handoff scripts that call `persist_preflight_envelope`,
`load_preflight_envelope`, `build_data_load_preview`,
`approve_data_load_preview`, or `task_artifact_facts.py` are not import or
submission entry points against the current core loader. They may still
prepare local business input, but do not use their retired preflight, preview,
or submit stages. Evaluate applicable Learning business rules against the live
session's captured `records` and `nativeSources`; do not reopen source files
after the session starts.

## Explicit task-rule waiver

The core task registry can be incomplete even when a Learning business case
and a Data Loader source are known. An explicit user waiver of task-rule
readiness permits `--waive-task-readiness` on this launcher. This forwards
core's `--allow-readiness-override`; it does not skip Data Loader source,
schema, mapping, target, Run Book binding, or operation checks. It does not
approve the upload.

At the `awaiting_task_rules` event, retain the original registry findings. For
an explicitly waived incomplete task, pass an in-memory JSON object containing
only that event's `state` and `taskValidation` fields to
`scripts/learning_readiness_waiver.py --reason '<user waiver reason>'`. The
helper emits one `rules` command, ordered by the live plan, with each resource
marked `overridden` and the original readiness findings in its first issue.
Send that command to the **same** live loader process. Do not use it for a task
whose readiness was not overridden. If the user has not waived a validation,
evaluate the returned rule resources normally and send the actual results.
Never label unevaluated rules as passed.

Then send `preview`, show the core preview exactly as required by
`core.data-loader`, and wait for its separate load approval. Send `approve`
with the current preview ID on the same connection. A task-rule waiver never
authorizes this approval. Follow the Learning post-import status and readback
contract after core reports accepted initiation; do not retry an uncertain
upload or initiation automatically.

## User Group reconciliation choice

For Manage User Groups, the Learning host must include the
[conditional reconciliation proposal](../../learning-audience/references/user-group-decisions-and-processing.md#approval-preview-before-setup)
in the final combined load approval; default to load and reconcile, while honoring load-only or cancel. Do not add a separate choice prompt. Include this context for manager-only groups and readiness-waived tasks.
The launcher and core process do not display this task-specific choice; the
Learning host owns it. Keep the core validation Markdown unchanged, retain
processing consent separately in memory, and make the final approval's scope
clear. Only a verified successful save with the approved associated criteria
can trigger the one-time ESS request already covered by that combined approval. Apply the same [policy](ess-follow-up-approval.md) to all Learning tasks with declared follow-ups.

## User Group additions and removals: required continuation

For existing-group criteria additions, updates and removals, include the conditional
reconciliation proposal in the same final load review as for creation. Follow
[User Group post-save execution](../../learning-audience/references/user-group-decisions-and-processing.md#post-save-execution)
after accepted initiation: automatic load monitoring, complete criteria readback,
then the already-approved ESS handoff and bounded tracking. Do not end the task
at Core's initiation report or a successful load count. Respect submit-only,
processing opt-out and stop instructions; omitted ESS consent requires the exact
remaining-job approval, never silent submission.
