# Native Service Types FSM contract

This is the task-owned original-input workflow for `PJF_MANAGE_SERVICE_TYPES`.
It selects `shared.setup-export.task-level-export` for source discovery and
independent saved-state exports and `core.data-loader` for import. It never
submits with an ad hoc API or uses the browser to repair skill-created data.
Apps Common remains available for read-only review; REST mutations and the
task-local submission path are retired. Select the route before external work.

## Authority and supported representation

The original template and populated export from CPTCXCSQY on 2026-11-06 identify
native release `11.13.27.01.0`, task `PJF_MANAGE_SERVICE_TYPES`, parent business
object `FND_APP_STANDARD_LOOKUP` and child `ORA_FND_APP_STANDARD_LOOKUP_CODE`.
The template, not a reconstructed sample, is authoritative for metadata bytes,
member order and schema. If a newly acquired template differs, stop with a
catalog/schema mismatch; do not strip unfamiliar columns to fit this version.

Exactly these ordered archive members are accepted:

1. `FND_APP_STANDARD_LOOKUP.csv`
2. `ORA_FND_APP_STANDARD_LOOKUP_CODE.csv`
3. `ASM_SETUP_CSV_METADATA.xml`

The parent columns are `LookupType,Meaning,Description,CreatedBy,CreationDate,
LastUpdatedBy,LastUpdateDate,LastUpdateLogin,ModuleId,CustomizationLevel,
RestAccessSecured,BossAppPackageName,BossAppPackageVersion,BossModuleName,
BossIdentifier` (without line breaks).
The child columns are `FND_APP_STANDARD_LOOKUP.LookupType,LookupCode,Meaning,
Description,EnabledFlag,StartDateActive,EndDateActive,DisplaySequence,CreatedBy,
CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin,Tag`.

Only the existing `PJF_SERVICE_TYPE` parent is allowed. Preserve its complete
current row; never invent or change parent business fields. New child audit
cells are empty and Fusion-managed. Existing child updates preserve every
unspecified cell. The native metadata uses LookupWS, fixed lookupType scope and
edit mode; preserve the original metadata bytes. Metadata ProcessId `-999` is
an export sentinel, not the outer API ProcessId or underlying ESSRequestId.
Record these identifiers separately.

## Business inputs and transformation

Accept one operation, `create`, `update` or `review`, with a nonempty records
list. Each record identifies its exact code. Create requires a meaning. Map
consultant-supplied business values into `LookupCode`, `Meaning`, `Description`,
`EnabledFlag`, `StartDateActive`, `EndDateActive`, `DisplaySequence` and `Tag`.
Do not ask customers to supply parent joins, audit fields, XML values or IDs.
The skill derives the fixed join from task scope and independently acquires
its own current export; manual UI exports are comparison evidence only.

Preserve supplied text, including explicit empty optional text. Reject null
and unknown fields, control/formula-like input and overlength required text;
do not trim, uppercase, clip or silently omit a supplied field. Code is 1–30,
meaning 1–80, description at most 240 and Tag at most 150 characters. Display sequence must be
an actual integer within the native signed-long representation, not a boolean,
fraction or numeric string. Do not invent positive-only restrictions. Dates
are valid business ISO calendar dates converted explicitly to native
`YYYY/MM/DD`. End date may equal but cannot precede start date.

Only omitted-create Enabled defaults to `Y`. Omitted optionals produce native
empty cells on new rows; this is a representation decision, not evidence that
empty and `N` are equivalent. Updates never apply create defaults. Explicit
empty-cell update intent must appear in the preview, and its clearing behavior
must be verified independently; no invented null marker is permitted.

An existing create whose supplied/defaulted values match is a no-op. Any
conflict holds the entire package; it never implicitly becomes an update.
An update requires an existing exact code and nonempty expected-current guards
derived independently from this skill's fresh export. Display requested
before/after business values. Missing/changed guards block preparation.
Review produces no ZIP or import. Duplicate request identities are rejected.
Meaning uniqueness is checked against the complete resulting baseline and
the requested batch; matching the same record is permitted, colliding with
another code is blocked. Unchanged updates are no-ops and produce no ZIP.
Tag is represented only by the native route; DFF, translations, deletion,
parent mutations and consumer configuration remain unsupported.

## Original export and input lifecycle

1. Require the selected project's active, exact task Run Book and designated
   target. Acquire a fresh original template, then a complete original data
   export through the shared task exporter. Save both under this project's
   `exports/`, with their completed logs. Require terminal successful status,
   zero failures/warnings and consistent environment, task, release and ESS
   identity. A completion flag or successful download alone is insufficient.
2. Use `scripts/prepare_original_input.py` export-capture mode to bind the
   original archives/logs and their actual process IDs to project, run identity
   and start time. This records workflow provenance; it is not a cryptographic
   attestation by Fusion. Never re-label old exports as fresh. Preparation must
   reject changed hashes, wrong project/target/run and expired evidence.
3. Use its prepare mode with the exact business request, validated original
   template and its own baseline receipts. Produce the original task input ZIP
   and sanitized business-to-native mapping receipt at new paths under the
   selected project's task artifacts. Output only changed selected children,
   the unchanged parent and byte-identical template metadata. No-op rows are
   reported separately. No business record may disappear silently.
4. Freeze exact inputs, default/date provenance, planned changes, originals and
   preservation baseline before execution. Recheck target/current state before
   submission; drift invalidates the prepared artifact and preview. Do not
   automatically retry a write or resubmit an uncertain result.

The producer CLI is `capture-export --archive ... --log ... --process-id ...
--kind template|baseline --environment ... --project ... --run ...
--run-started-at ... --receipt ...`, then `prepare --template ... --baseline ...
--template-log ... --baseline-log ... --template-receipt ... --baseline-receipt ...
--request ... --environment ... --project ... --run ... --run-started-at ...
--output ... --receipt ...`. Source exports must be within the run and at most
24 hours old; this maximum age does not replace a fresh pre-submit drift check.
Receipt times are explicit UTC; the current native XML timestamps are interpreted
as UTC consistently with the observed export workflow. No-op/review writes a
receipt only, never an import ZIP.
Original ZIPs and logs must be in this project's `exports/`; business requests,
receipts and original prepared outputs must be in its `artifacts/` or `exports/`.
The CLI rejects `_template`, traversal, existing output files and symlink path
components. These are preflight path checks, not a race-free filesystem sandbox.
The preparation receipt records supplied/defaulted/omitted/preserved provenance,
business/native values and prior update values; it is not a Loader session plan.

The producer creates an **original workflow input artifact before Data Loader**.
Retain this original ZIP and its task-owned provenance/mapping evidence under
the project. Data Loader owns the integrity and persistence rules for its own
validation, previews, approvals and submission artifacts; follow its installed
documented workflow without duplicating or reconstructing those internals.

## Data Loader handoff and verification

Run the ready native task-rule plan, then hand the unchanged original ZIP,
exact task/project/environment context, business request, genuine template,
fresh complete baseline, mapping, domain findings and preservation expectations
to `core.data-loader`'s documented workflow. Data Loader owns technical execution,
artifact integrity, validation, preview, approval, submission and status handling.
This task supplies its domain checks and evidence; it does not define a Loader
command, event protocol, captured-source format or approval-storage mechanism.

Evaluate all applicable task nodes against the exact selected original package,
verified business mapping and fresh independent reference/current-state evidence.
An original-input receipt or structural diagnostic alone cannot satisfy these
checks or approve execution. `scripts/evaluate_native_rules.py` is a legacy
local diagnostic that always returns blocked; it is not an installed-provider
adapter or a required execution step. Never feed it to Data Loader as a passing
plan or fabricate blanket empty-issues Pass results. Use `native_fsm.inspect`
for local native-member/schema checks and preserve the producer's original
metadata-byte/hash guarantees independently of decoded text comparisons.

Data Loader controls its immutable preview and normal contextual authorization.
A changed source, target, request or baseline invalidates the candidate/approval;
revalidate through the owning workflow. Keep original artifact references and
sanitized findings. No task-owned approval file, old REST approval record or
alternate importer may bypass that workflow. Submit the approved artifact once;
reconcile an uncertain outcome before any new action.

Initiation is not success. Use the documented status/readback workflow for the
actual process, retain terminal results and underlying FSM/ESS identifiers,
and stop on failure, timeout or uncertain status. Independently export the
same task after completion, inspect selected saved rows field by field and
verify preservation of all unrelated baseline records and parent fields.
Reopen every skill-created/updated configuration through Fusion UI and compare
list, edit controls and export values separately. Cancel inspection dialogs
without saving. Any mismatch stays Fail or Blocked; never compensate silently.

## Documentation and evidence limits

Oracle's public [26D template API](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-setup-task-csv-template-exports.html)
and [26D setup migration guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html)
are the latest accessible public references verified for this implementation.
The actual pod advertises 27.01 metadata, so the native originals establish its
specific schema. Public CSV migration guidance excludes lookup translations;
this contract does not invent their representation. Template inspection,
synthetic tests and preparation establish local correctness only; report actual
live import/export/UI coverage and unverified clearing/default semantics separately.

## Verified scope on 2026-11-06

The selected non-production27.01 environment completed native bulk create,
boundary create and guarded update with independent FSM exports and UI reopen.
The verified scope includes omitted-create EnabledY, explicitN, Tag150,
Description240, integer0, equal effective dates, Description updates and literal
empty-cell Description/Tag clears. Parent and unrelated child data were preserved.
These are environment-bound acceptance results, not promises that a changed
template or another import route has the same semantics; continue independent
readback on every execution.

The UI saved an entered fractional sequence1.5 as1; the skill deliberately
rejects fractions because this native field is `long` and the input policy is
integer-only. Do not silently round to reproduce that UI behavior. Report the
input-policy difference separately from native mapping correctness. No-op and
read-only review produce no ZIP. Detailed originals, source hashes, failures,
retakes and saved-state comparisons remain in the private acceptance project.

## SME clarification: non-overlapping whole numbers (2026-11-06)

Version0.2.1 retains integer-only native data but changes the business response
to a fractional request. Resolve a complete fresh native baseline through the
existing Run Book/export/receipt workflow. Run the original-input CLI's
`suggest-sequences` subcommand with the same verified template/baseline/log/
receipt/request/project/run arguments as `prepare`, and `--receipt` for a new
proposal artifact; it has no `--output` ZIP argument. It returns
`needs_confirmation`, the unchanged original number and two nearby unused
whole-number alternatives per affected code. Every existing nonempty sequence,
disabled row, explicit whole-number batch value and other proposed alternative
is reserved. Blank is not zero. Malformed or incomplete current state blocks
suggestions. Ordinary explicitly supplied integer behavior is unchanged.

This is an original business clarification artifact, not a Data Loader preview,
approval object or prepared payload. No native ZIP is generated. The structural
Task Hook graph applies only after confirmed business inputs produce a load
source; do not send an unresolved fraction to a Loader session.

Show original value → alternatives and obtain the user's explicit choice for
each code. Never treat a generic affirmative or auto-approval of execution as a
selection between alternatives. If the user proposes another whole number,
check that it is unused as well. Only after actual confirmation, call the pure
`native_fsm.apply_sequence_choices(current_baseline, original_request, choices)`
with the exact code-to-integer choices. It rejects missing, boolean, fractional,
duplicate or newly occupied choices and returns a separate revised business
request without mutating the original or producing a ZIP. This function checks
data; invoking it is not proof of human consent. The assisted host must retain
the real confirmation reference before invoking it.

If occupancy changes, show new alternatives and obtain a new explicit choice;
do not automatically substitute one. Then use normal `prepare` with the revised
integer request, revalidate all fields/guards/current state, and complete the
owning Data Loader preview/approval/import/readback flow. Prior source0.2.0
fractional rejection evidence remains historical; local checks alone do not
establish fresh live acceptance of this clarification workflow.
