# Existing Event updates

Current parent execution remains limited to Public, in-person Drafts. Successful
creation/activation and writable Describe fields do not qualify other states,
delivery changes or nested maintenance.

## Intake and preparation

Use `event_update_plan.prepare_request(context, reads, number, edits)` with the
active Events project context. Edits contain `field`, `action` and optional
`value`. Keep omits the field; Set requires an explicit nonblank DAT-safe string.
Clear blocks until a field's null/empty Data Loader transport is qualified.
Duplicate fields block the proposal. Preparation reads only and grants no approval.

The derived request retains the full saved baseline, fingerprint, explicit
changes and expected parent/activity readback. It preserves sidecar intents and
receipts, recomputes operation scope and removes old approval/artifact bindings.
Keep the receipt-bound creation request unchanged. Owner collection, fresh
pre-submit reads and Core captured-file validation remain mandatory.

`event_workbook.write_update_template(path)` creates the opt-in Updates/Instructions
intake scaffold with an Update Fields reference sheet for the field dropdown.
`read_update_template(path)` validates the whole workbook and
returns edits grouped by exact existing Event number. Existing creation layouts
remain unchanged. Blank cells never mean Clear; this is not a loader workbook.

For Generate, call `prepare_generation(context, reads, number, fields)`, then the
existing Fusion AI job and explicit review workflow. Pass the accepted state to
`apply_reviewed_generation(context, state, reads)`. Changed saved state, target,
principal or Run Book blocks the handoff. Reviewed text becomes explicit update
intent; it never grants approval or submits the Event.

## Additional PATCH fields

The parent adapter now validates Publisher, Instruction Language, Training
Supplier, Expected Effort in seconds, Business Driver, Learning Level and
Notification Pattern. Registration and current Describe writability are required.
References resolve through their owners; classification and notification codes
use the Describe-advertised consuming LOV plus enabled/effective owner evidence.
Expected effort requires positive whole seconds. Pre-submit refreshes these
owners. These validators are offline tested, not live certified. Their execution
also requires a trusted in-process `event_update_qualification` owner collector:
normal execution needs current acceptance/readback observations bound to current
registration, Describe, scope and saved baseline. JSON reports cannot grant this.
An acceptance run additionally needs the exact disposable fixture manifest and
Core approval. Existing qualified PATCH fields retain their independent route.

Publisher/supplier are singular, while languages accept multiple exact codes.
Omitted Publisher remains the saved code. previously observed target's edit form displayed Learning
Department while fresh REST and lookup reads returned ORA_PROVIDER / Provider.
Do not overwrite the saved code with that UI default. Fusion UI remediation is
outside this implementation. Notification Pattern selection is separate from
custom reminder timing, recipients and template administration.

## Capability matrix and remaining gates

`event_update_capabilities.matrix(schema, describe, ui_groups=...)` reports all
Describe attributes and supplied UI aliases, registration, owner, eligible state,
transport, impact and readback requirements. It distinguishes implementation
from metadata writability and per-fixture live acceptance.

Fresh previously observed target Describe advertises parent POST upsert with Upsert-Mode=true. The
UI also sends Effective-Of=RangeMode=UPDATE and nests activity changes. Current
loader metadata/template has root RestAction/effectiveOf, but no qualified
Upsert-Mode header mapping. Activities still lack their own effectiveOf. Do not
infer upsert from POST plus an existing number or child PATCH from a parent header.

Combined changes, state/delivery transitions, existing audiences, media/material
replacement/removal, nested flexfield/translation/feedback maintenance and
lifecycle/duplicate execution remain blocked on their respective owner contracts.
Retain qualified PATCH behavior. Never substitute direct Event REST writes,
change Core/configuration or patch Fusion to bypass these gates.

Before enabling a new route, prove owner-qualified Data Loader header/key
semantics and exact captured-file validation, then run separately approved
disposable-fixture loads with terminal success and full readback. Qualify
learner/provider effects and execution-time concurrency separately. Journal each
mutation phase, reconcile partial success and never replay an uncertain mutation.
Preserve Active Event OLC579085 and its pending provider reconciliation.

## Operation qualification and recovery

`event_qualification_collect.collect` refreshes exact saved parent/activity keys,
action hints and enrollment metrics using the Events reader. It verifies fresh
OAuth identity and target binding. A zero enrollment count or CAN_EDIT hint does
not qualify state eligibility, provider effects or update transport.

`event_operation_qualification` derives Unverified, Ready for acceptance,
Qualified, Requires owner change or Failed separately for each operation. Missing
columns, null registration fields and historical failures with unbound metadata
remain Unverified. Only a current owner-confirmed unsupported contract establishes
Requires owner change. Failures remain scoped to the tested contract.

Bind observations to environment, host, verified principal, Run Book, business
object, full metadata fingerprint and exact operation scope. Recollect after
metadata/baseline changes or fifteen minutes. Trusted callbacks must independently
read and validate mapping exports, Core captures and terminal acceptance receipts;
they must not wrap a persisted status flag. Opaque observations cannot be persisted.
Durable receipt files remain evidence to revalidate, never saved approval.

`event_update_handoff.packet` prepares local, nonexecutable owner packets with
candidate wire requests, missing mappings, reproduction and acceptance criteria.
Null versus empty and dependent cleanup need individual field qualification.
No packet authorizes registration, Core, configuration or Fusion source edits.

`event_update_acceptance.prepare` proposes a uniquely named disposable Public
in-person Draft with two activities and seven current-owner field choices.
Supply an exact `classroom_number` and qualify both scheduled windows through
the owner before preflight. Without it, the manifest is explicitly incomplete;
the scalar graph validator alone does not establish valid delivery. The proposal
discloses possible classroom reservations and still grants no booking authority.
Creation still needs full foundation/captured-file validation and exact approval.
After creation, collect its generated identities and fresh baseline before each
update preview. A Set equal to the baseline does not count as mutation acceptance.
Supplied-URL VILT precedes any controlled provider-account acceptance test.

`event_maintenance_journal.Journal` records ordered phases with exclusive,
append-only reservations and identity-bound receipts. Only terminal success with
zero errors plus exact independent readback verifies a phase. Matching data while
a load is processing or failed does not prove success. Reconcile completed phases;
never resubmit reserved/uncertain mutations. Journals provide no executor or approval.
