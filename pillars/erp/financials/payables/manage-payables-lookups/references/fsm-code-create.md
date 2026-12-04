# View-200 lookup-code creation through FSM

This is the required route for creating a code under an existing Payables lookup
type whose resolved ViewApplicationId is 200. It applies to seeded and customer
types, including ANON and SECURE parents. Never call a direct lookup-code POST,
use upsert, or change category/view to bypass this rule. Core Data Loader owns
the FSM import execution.

Reject lookup-code update intent with `CODE_UPDATE_UNSUPPORTED` before selecting
this route. Do not use import matching behavior to bypass the task's update ban,
or relabel a known existing-code edit as creation.

## Reuse and readiness

Use [Core Data Loader](../../../../../../core/data-loader/SKILL.md)
with task code AP_MANAGE_PAYABLES_LOOKUPS for preflight, Task Hook validation,
exact-artifact approval, upload, initiation and requested status/diagnostics.
Follow the mandatory [authenticated-account contract](../../references/authenticated-actor.md).
Invoke each selected Core preflight, validation, approved upload/initiation or
status CLI through [guarded_data_loader.py](../../scripts/guarded_data_loader.py)
in a dedicated single-threaded process. The allowlist is `upload_and_initiate`,
`validate_data_load_file` and `get_data_load_info`; retain each native command's
arguments after the guard's command name. Native Task Hook commands remain in
the Core workflow unchanged.

```bash
python3 pillars/erp/financials/payables/scripts/guarded_data_loader.py \
  --task-code AP_MANAGE_PAYABLES_LOOKUPS --project-id '<selected-project>' \
  upload_and_initiate '<exact-fsm.zip>' \
  --preflight-envelope-output '<project-artifact-directory>/native-preflight.json'
```

Supply `--expected-username` before the command name when an account has already
been selected; initial discovery may omit it. The guard binds the actor before
the native preflight envelope is retained and verifies every explicit or
refreshed token before a business request. Offline-only file validation does
not acquire a token. Approved submission retains Core's target, artifact and
Run Book checks before its first identity request. Core remains responsible
for all authentication, requests, retry rules, native reports and errors.

The guard adds only `authenticatedUsername` and `selectedTaskCode` to Core's
preflight metadata before Core creates its native fingerprint. All original
fields are preserved. Include the emitted account in the existing approval
preview. For approved initiation, the guard reads that native verified envelope,
requires its FSM/Lookups context, and derives the expected account from it.
It also checks the unchanged native Task Hook envelope's task code; Core still
owns its approval, archive integrity, target and Run Book checks. Do not invent
a TaskCode option for the native CLI or construct a replacement Task Hook record.
An older preflight without the actor binding needs preparation and the existing
approval workflow again. Do not modify a retained approved envelope.

Initiation uses the same guard command with Core's
`--approved-preflight-envelope`, `--task-validation-envelope` and approved
execution flag. This preserves the exact artifact and adds no second approval.
Status uses `get_data_load_info` with the retained request ID and selected actor;
retain the task/request association from initiation. The wrapper does not turn
an arbitrary status identifier into proof that it belongs to this task.
Tokens stay in memory; never put them in command arguments. An in-process
`run_client` call can wrap a native explicit-token session in the same gate.
All wrapped public methods are restored after success or failure.

Select the existing implementation project explicitly for every adapter call.
Native envelope/ZIP destinations and diagnostic directories must stay in that
project's artifacts or exports; traversal, symlinked components, existing final
files and conflicting temporary files stop before authentication. The guard
reserves fresh private directories and invokes Core's public writers from held
directory descriptors. Core retains envelope fingerprinting, ZIP bytes, log
formatting and partial-error reports. Existing evidence is never replaced.
Use the actual `Native preflight envelope` path returned by the adapter for
the subsequent Task Hook and approved upload; it includes a fresh run directory.
ZIP validation and status reports likewise return their actual saved paths.
The native `--project-root`, `--review-output-dir` and deprecated inline-output
overrides are not selected; use the adapter project and contained output options.
An initial supplied ZIP may be outside the project; retained approval envelopes
must be single-link regular files within it. Output containment uses the same
trusted-workspace-owner boundary as guarded exports and does not claim to pin
all later Core input reads against a hostile workspace owner. Preserve partial
outputs and report local persistence failures without retrying a remote action.

Do not directly invoke a Shared import CLI, engine or import endpoint. For
template/spec evidence, current-data baselines or post-import reconciliation,
follow the [guarded export contract](../../references/guarded-task-exports.md)
with the selected environment, `--task-code AP_MANAGE_PAYABLES_LOOKUPS` and
explicit `--project-id`; use `--data` only when current setup data is requested.

This route accepts a validated task CSV ZIP; it does not convert JSON to FSM CSV. If no suitable ZIP or current task
schema is available, request the package or arrange a separately selected
export/preparation step. Do not manufacture CSV columns from REST field names
or mark an unvalidated package import-ready.

## Target, baseline and evidence context

The invoking Core Data Loader workflow owns preflight and delegates this
task-specific review through its Task Hook. Generic ZIP inspection alone does
not perform CSV or evidence qualification.
Record the selected Fusion environment name, trusted HTTPS origin, task code,
and applicable release separately from the authentication profile used to log
in. Compare package/export metadata with that selected context. Do not infer an
environment mapping by stripping a login-profile suffix or let package metadata
choose its own trusted target. The origin contains no path, query or fragment.

Use a fresh exact-task data export from the selected target for parent rows,
retained business values and final-state review. Record its export process ID,
successful result, acquisition time and archive SHA-256. A template-only export
supplies structure, not existing business values. Confirm template-only claims
against the actual rows. Match the task, entities, paths, headers, datatypes and
relationships required by the actual export contract; generated sequence values
need only satisfy their documented constraints, not equal an unrelated export.

Compare the package, baseline and target release/environment under the selected
import compatibility contract. An intentional cross-environment or cross-release
migration requires an explicitly selected, source-supported compatibility rule;
do not reject supported migration merely because labels differ. Stop on a known
incompatibility or when compatibility cannot be established. Do not invent a
conversion or infer compatibility from a ZIP signature.

Bind preflight evidence to the independently selected context, the exact package
and baseline hashes, and the current request. Parse evidence times as
timezone-aware timestamps and compare them in UTC. Reject malformed, timezone-free
or future times. Apply the active workflow's stated freshness policy; if none
qualifies supplied captures, obtain current evidence in the selected run rather
than inventing a time-to-live. Recheck the baseline when intervening changes or
changed request/package bytes invalidate it. Authentication success and an
archive hash alone do not prove environment identity or freshness.

## Preflight and package review

1. Resolve the environment, exact LookupType and view using the existing
   identity workflow. Require a unique AP-owned parent and view 200. Retain its
   configuration: code creation requires User or Extensible, not System.
2. Verify the selected task's CSVExportImportSupportedFlag is Y in current
   catalog/environment evidence and the project's Run Book is active. Unknown,
   unsupported or conflicting task metadata blocks submission.
3. Inspect the ZIP safely before import: reject traversal, absolute paths,
   duplicate entries and corrupt archives. Require the same-task FSM metadata,
   CSV headers and parent/child structure from the current exported template
   and specification. Bind every new code to the selected parent/view and any
   set/language identity required by that actual CSV contract. Do not assume
   SetId=0 or infer a SetCode from REST.
   If the format requires the parent row, copy that exact row from the fresh
   target baseline. Preserve every unrequested business value and apply only
   the task contract's audit-field treatment. Do not invent a missing parent;
   a requested parent creation must use its separately supported workflow.
4. Apply the [view-200 code absence policy](../SKILL.md#view-200-code-absence-checks):
   do not run a code-absence/collision lookup or request user search evidence.
   A current export may still supply schema, set context and values needed for
   package preparation, but its missing rows must not become an absence gate.
   Reject duplicate keys inside the package and unrelated parent/code changes.
   If the request or already supplied evidence identifies an intended existing-code
   edit, reject it as unsupported; do not add a new absence-check requirement.
   Preserve only parent/translation rows required by the verified task format.
   FSM may update a matching row during an otherwise valid create request; this
   importer behavior is not a supported code-update route. Explain the effect, including nullable blanks,
   in the preview. Record absence checking as not performed, not as passed, and
   distinguish verified saved values from proof of a newly inserted record.
5. Resolve requiredness, defaults, blank-cell behavior, audit-column handling
   and parent/set binding from the current task specification and importer
   evidence. If any material mapping is unknown, stop with that specific gap.
   Neither a ZIP signature nor a successful REST preview validates CSV semantics.
   Review the proposed final state using the full baseline, all requested rows
   and only established importer effects. Include retained rows when checking
   parent/set/language binding, field domains, date intervals and duplicate
   identities. Compare keys using their declared datatype while preserving raw
   CSV text; do not conflate string keys or guess integer conversion rules.
   Compare each submitted row with its baseline row and reject unrequested
   differences, including fields owned by another setup task. Resolve competing
   full-row packages before submission. This review applies equally to a user
   upload and a prepared package; report violations without repairing the ZIP.
   It does not add a view-200 code-absence gate or prove that a matching row is
   newly inserted. Lookup-code update intent remains unsupported.
6. Complete Core Data Loader's source/API preflight and its Task Hook review for
   the exact immutable ZIP. The REST checker's `FSM_IMPORT_REQUIRED` response
   selects this route; it is not a successful CSV validation result. Supply
   evaluated task rules and retain the native preflight and Task Hook preview.
   Present the environment, TaskCode, exact code identities and values, package
   path, SHA-256 and all rows that will be submitted. Obtain approval through
   Core's exact-artifact approval workflow once; this task adds no second approval
   gate. A routing-rule request is not approval to execute an import.

## Submit once, then reconcile

After approval, use Core's native Task Hook approval/archive-verification outputs
and submit the retained immutable artifact through Core's approved-preflight
entrypoint. Verify only approval-bound artifact integrity, environment, Run Book
context and Task Hook envelope. Do not rebuild, reconvert, refresh live metadata,
repeat reference checks or rerun task rules after approval. Changed bytes or
context require fresh validation and approval before any upload.

Core owns upload, initiation, its permitted recovery behavior and the returned
content/request identifiers. Preserve its native result and report. Never repeat
an uncertain submission; reconcile the original request through Core before
proposing another approved action. Accepted initiation ends that load request.

When the user or active workflow separately selects status or verification, use
Core's status/diagnostic route for the retained Data Loader request. Bind its
returned FSM process identity before any further declared process-log helper.
Do not confuse a Data Loader request ID with an FSM process ID, or resubmit to
resume polling. On a polling timeout, retain the last status, elapsed wait,
environment, task and request/process IDs and report the owner's resume path.

Retrieve ProcessLog on success or failure, inspect row errors/warnings and
partial effects, and verify the exact new code and requested values through an
authoritative post-import source. Use an explicitly requested fresh task data
export when Generic GET visibility cannot establish the saved rows; a successful
import status or an empty REST collection alone is not saved-value verification.
Do not repeat the import just because Generic GET still shows no codes.

Evaluate the documented process status and object/row diagnostics separately
from a status-only request's HTTP success or exit code. For persistence evidence,
require the independent readback request/export to begin after the successful
import completed. Bind import completion, readback completion and acquisition
times to their process/request IDs, selected target/task and artifact hashes;
invalid chronology cannot establish persistence. Compare every requested value
with both the approved ZIP and fresh saved state, plus all unrequested business
values that the submitted full rows must preserve. Report mismatches and partial
results explicitly. A fresh authoritative GET can supply readback when it exposes
the exact rows and fields; otherwise use the fresh task export selected above.
Document which source was used and do not present a GET as an exported archive.

Persist the route, catalog/package validation, approved archive hash, sanitized
process/status identifiers, errors, verification and safe resume stage in the
project. Keep credentials, encoded archives and protected server bodies out of
durable reports. Import failure never enables direct REST code creation for 200.
