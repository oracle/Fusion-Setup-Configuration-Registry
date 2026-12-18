# CAP lifecycle execution contract

The lifecycle helper is separate from basic edits, creation and contributor
management. Its local implementation supports inspection, conditional preparation,
exact-approved shared submission and independent verification for activate,
deactivate and logical delete. No target acceptance is established by local tests.
The [contract inventory](lifecycle-contract.json) separates the source-backed
native hint reader from still-unqualified provider, usage and migration observers.
Native hint observation is not target certification. Missing facts block only
the dependent operation; never fill them from a name, empty provider label or successful GET.

## Native status-change contract (activation/deactivation)

For activate/deactivate, omit `--evidence-file` to select this contract. Redwood
source and the supplied qualification HAR show a single status-only ADF update followed
by CAP readback. The HAR records Test - 3, not CAP Smoke Test. This route requires
fresh exact identity, writable status metadata, positive native CAN_DEACTIVATE
for deactivation, and no contradictory provider information. Fusion enforces
write permission; a GET or hint is never labeled a verified grant. Fresh preflight
reduces observed drift but does not claim atomic provider-association protection.

Completion means response-confirmed status update plus independent desired-status
and preserved-settings readback. No separate asynchronous job is inferred from a
root processingStatus value, and downstream processing completion is not claimed.
Exact approval, immutable preview, project/environment binding, no replay and
uncertain-write recovery remain mandatory. Delete is unchanged. Supplying an
owner evidence file explicitly selects the older strict qualification described
below; known denials in supplied evidence are never ignored.

## Selected routes and commands

Use Python 3.11+ and `scripts/cap_lifecycle.py`. Before live work, select the
project workflow, configured target and lifecycle branch, and follow the existing
[security prerequisites](security-prerequisites.md). Preserve the project's initial
Run Book policy. Shared OAuth/HTTP behavior belongs to
core.fusion-api.rest-api-client; there is no pillar transport or browser fallback.

| Command | Required inputs and result |
|---|---|
| `inspect --request-file <private-json> --execute-read` | Exact request; shared GET root describe, complete exact-number and current canonical item; active deactivation also reads advertised exact-parent action hints and rechecks the source. Sanitized digests/state/hint outcome only. Optional `--private-output <owner-only-directory>` retains inspection privately. |
| `prepare --request-file <private-json> [--evidence-file <private-json>] --project-root <project> --private-output <owner-only-directory> --execute-read` | Fresh qualified evidence and project binding; no-op/blocked or new private payload.json/preview.json. No mutation. |
| `submit --preview <private-preview> --project-root <project> --approved-preview-sha256 <exact-digest> --approve` | Later explicit immediate approval of exact target/source/destination/effects/payload. One shared REST ADF batch update. |
| `verify` or `resume` with `--preview`, `--project-root`, `--execute-read` | Original private envelope and attempt; independent shared readback. Optional `--reports-file <private-json>` supplies already qualified owner-stage evidence. |
| `monitor` with verification arguments | Announce read-only monitoring and stop with Ctrl-C; default10 samples/30seconds, maximum20 samples/300seconds, waits at most60seconds. Reload supplied private owner reports between samples; never fetch an undeclared owner endpoint. |

Request keys are `mode=exact`, `number`, `operation=activate|deactivate|delete`,
`environment`, `host`, `confirmed_host`, optional `expected_id`, `expected_name`,
`expected_state`, and `destination_number` for delete. No raw status, user payload,
URL, custom header, child mutation or mixed basic-field update is accepted.
Use exact text numbers; large IDs are resolved losslessly, never guessed.

## Eligibility evidence

### Native action-hint observation

The owning lookup in ora_reference_lookups.md declares the only new read path.
Source LearningCatalogProfilesUserActionHintsVO joins provider accounts and uses
active status, null account_name and the system-default flag to emit action tokens.
The view link binds the CAP ID with cardinality one; the REST child is read-only.
Redwood checks CAN_DEACTIVATE and sends a status-only ADF update.

The reader validates current metadata, exact parent and child links, one complete
row, and exact tokens. Missing, malformed, duplicate, conflicting or partial rows
remain unavailable; a valid null/empty hint means deactivation is not offered.
Activation, deletion, no-op and verification retain their existing reads.
Source re-read detects ordinary baseline changes, not atomic provider races.

Preparation now requires a fresh positive native observation bound to the exact
baseline. Qualified owner evidence below applies to explicit legacy/deletion routes. Owner assertions cannot
override a native denial or conflicting nonempty providerNamesList. Blank provider
names do not prove absence: the getter can suppress lookup failures, and the hint
SQL's account-name predicate is not an independent complete association count.
Hints never supply grants, concurrency, completion or deployment qualification.
Raw rows/keys stay private; public output contains fixed reasons and digests.

### Qualified owner evidence (deletion and explicit legacy route only)

The evidence is an attributable judgment from an already selected qualified
service/administrator workflow, not a server-issued certificate. Hashes bind the
decision to observed data; they do not prove an assertion true. The caller must
actually establish each required fact. Never label synthetic fixtures, source
role names or unqualified metadata as current target evidence. Fusion enforces
the current authenticated account; this helper does not independently bind the
OAuth subject or grant roles.

Required envelope fields are `schema_version=1`, `environment={name,host}`,
`operation`, timezone-bearing `observed_at`, `source`, `baseline_sha256` and
`metadata_sha256`. These must match the current inspection. Evidence and root
observation may be at most60seconds old at preparation and cannot be future-dated.

| Evidence section | Required facts |
|---|---|
| `status_codes` | `verified=true`, `codes` containing the current and requested source-backed status codes |
| `transition` | `verified=true`, exact `from` and `to`; no restoration of Deleted |
| `privileges`, `eligibility` | Each `verified=true`, `complete=true`, `allowed=true`; GET is not operation authority |
| `provider` | `verified=true`, `complete=true`, `restricted=false`; missing usage is unknown |
| `concurrency` | `verified=true`, `mode=atomic_server_validation`, `checks` covering transition/provider/system_default; additionally usage for delete and destination for replacement |
| `completion` | `verified=true`, boolean `processing_required` and `business_effects_required`; delete also requires `delete_confirmation_supported=true`, and used deletion `migration_supported=true` |
| `hints` for deactivate | `verified=true`, `complete=true`, `can_deactivate=true`, from qualified current CAN_DEACTIVATE semantics |
| `usage` for delete | `verified=true`, `complete=true`, `scope=all_affected_associations`, `replacement_required` boolean; nonempty `groups` mapping every affected type to exact nonnegative `count` and `identity_sha256` |
| `destination` for replacement | `verified=true`, `allowed=true`, exact destination `baseline_sha256`; the current resolved destination must be active, nonself and eligible |

Current root describe must advertise PATCH and status as string/updatable with
allowChanges always. Destination writes additionally need a writable string or
integer destinationProfileId and a resolved positive ID. An unknown transition,
provider/hint restriction, unsupported observer or missing atomic server contract
blocks preparation. The client currently does not implement item ETag/precondition
transport; do not guess an If-Match on the batch root or treat short expiry as
atomic concurrency. A missing guarantee is a product/executor-owner dependency.

Already Active activation and already Inactive deactivation are verified read-only
no-ops. A positively observed Deleted nondefault produces no new delete write and
does not imply previous migration completion. The system default always refuses
delete. Default activation/deactivation receive normal eligibility assessment;
they are never selected automatically from the profile's name.

## Exact approval and attempt safety

Preparation creates only owner-only external private artifacts. Baselines, IDs,
keys, restricted evidence and payload remain outside repository/project storage.
Public responses contain state, digests and fixed messages. The project journal
contains sanitized target/operation, task identity, hashes and stage results.
Symlink, permission, oversized-file, duplicate-JSON-key and overwrite violations
stop the workflow. Failed private writes remove their own partial artifacts.

The frozen preview binds request, target, actual canonical key/effective date,
source/destination baselines, evidence, exact payload bytes, current implementation
and contract inventory, exact project path/state and a unique approval instance.
Approval expires after five minutes. A create, loader, security or basic-update
approval cannot transfer. Submission neither rebuilds the approved payload nor
performs an alternate-key write. A changed artifact, binding or expiry requires
fresh preparation and approval.

One ADF batch part uses operation update and RangeMode=UPDATE. Activation and
deactivation send status alone. Delete sends ORA_DELETED and only the qualified
resolved destinationProfileId when required. There is no physical REST DELETE,
MERGE_DELETE, independent association-migration loop or implicit role/child edit.

A process guard serializes journal changes. The exclusive approval-instance
attempt and unresolved profile lock precede transport and survive failures.
Copying a preview or generating a new nonce cannot replay an unresolved attempt.
Verification records resolution before releasing only that instance's lock.
Completed activate/deactivate/activate cycles remain supported. An authoritatively
rejected, confirmed-no-effects attempt can release the lock only when current
readback still equals its baseline; a new proposal and approval are then required.
The original approval still cannot submit twice. Native unused deletion uses the direct PATCH protocol in its section below.

No pillar mutation retry is implemented. The unchanged shared client can refresh
after a known401/403 rejection once; timeout, malformed/uncertain response or
receipt failure never triggers replay here. Outer HTTP success is insufficient:
part count, identity/path, operation, per-part status/errors and approved values
must agree. A confirmed response is submitted, not fully completed.

## Completion and recovery

Verification permits an expired approval because it cannot write. It validates
the retained envelope and original attempt, removes the old expected-state
assertion for readback, and checks source identity/status and preserved number,
name, description, visibility and system-default flag. A current state without a
confirmed submission/resolution receipt does not establish execution attribution.

Stage reports share `verified=true`, exact `preview_sha256`, `environment`,
`operation`, `source`, `observed_at` and `status=succeeded|pending|failed`. Reports
must be at most300seconds old, not future-dated and no older than this attempt.
They must come from an already declared qualified owner workflow; no hidden ESS,
reconcile, migration or browser call is selected by this helper.

| Stage report | Additional completion evidence |
|---|---|
| `submission` | Authoritative resolution of an uncertain response. Failed resolution needs `no_effects_confirmed=true` plus unchanged current baseline to permit a new proposal. |
| `deleted_state` | For a hidden source: exact `source_identity_sha256`, `positive_deleted_confirmation=true`, `preserved_settings=true`; absence alone never passes. |
| `processing` | Success/failure/pending must correlate to this preview/attempt, not an old root processing success. |
| `business_effects` | Qualified current-operation effects when the completion contract requires them. |
| `migration` | `complete=true`, all-affected scope, exact original groups/counts/identity digests, zero `source_remaining` for every type, exact `destination_identity_sha256`, `destination_active=true`, `content_preserved=true`. |

Identity digests are SHA256 over canonical sorted JSON containing
learningCatalogProfileNumber and learningCatalogProfileId, including null if the
ID was unavailable. Group identity digests must represent the qualified complete
association set, not just its count. Owner reports establish destination state
and migration independently from source-status readback.

Overall outcomes are verified, pending, partial, failed or uncertain. Required
missing stages remain unverified; old/null/unknown processing codes cannot close
them. No-op does not resolve earlier processing. Monitoring repeats only pending
declared readback, stops on missing/unsupported/failed evidence and reports bounded
timeout with the original preview/attempt, last outcome and next-check path. Late
reads are not used. Resume original evidence and job identities through their
declared owner routes; never resubmit or automatically roll back.

This contract's local tests are distinct from target acceptance. Consult the
[operation contract](lifecycle-contract.md) and actual project
receipts for remaining target-specific qualification.

## Submission revalidation and recoverable reads

Submission repeats the declared preparation reads under the profile guard before
creating an attempt or sending a write. Source, replacement, canonical key,
effective date and metadata must match the approved preview. Native hints and
owner qualification (when selected) must still pass policy, including the 60-second evidence
freshness bound. A five-minute preview is an upper bound, not an extension of
evidence lifetime. Configuration, project/source binding and approval expiry are
checked again after the reads. Failed preflight creates no attempted-write marker.
This closes ordinary preview drift; atomic server protection evidence remains required only for deletion and the explicit legacy route.

Read-only recovery retains original project-path, payload, envelope and receipt
binding, but does not require unchanged project-state or implementation hashes.
The current read graph, active runbook and exact configured environment must still
validate. This permits recovery after journal updates or a reader fix. Submission
continues to require the original project-state and implementation hashes.

A missing qualification now returns a sanitized `qualification_request` containing
exact target/operation, baseline and metadata digests, required evidence sections,
freshness bound and the missing producer status. It is a handoff request, never
executable evidence. The repository does not synthesize verified owner assertions.

## Delete HAR and live eligibility, 2026-10-06

The supplied qualification delete HAR records direct item PATCH with
`{"status":"ORA_DELETED"}`, `Effective-Of: RangeMode=UPDATE`, HTTP 204, and
advanced-search list refresh. It targets a different CAP and contains no preceding
usage metric or positive deleted-state read. It does not qualify migration.
Redwood profilesSecondaryActionChain checks whereUsedCount: positive usage opens
a replacement drawer; otherwise it sends the status-only item update. Backend
CatalogAdminProfilesHelper rejects system-default deletion and missing destination
when related eLearning exists. Metrics counts active contributor relations for
eLearning, course, class and specialization with currently effective source items.

Deletion inspection now reads CAN_DELETE from the same bounded native hint child
and refuses missing/denied hints even if supplied owner evidence allows deletion.
The qualification environment returned CAN_DELETE=false for the inactive smoke-test CAP. No reactivation
or delete was submitted. At that review, direct PATCH and usage verification were pending; the native unused-deletion section below now defines their implemented scope. Used-profile migration remains qualified separately.

## Native unused deletion

Delete with omitted evidence selects native unused deletion: fresh CAN_DELETE,
nondefault baseline, no provider contradiction and complete canonical-root metrics
whereUsedCount=0. Missing/positive usage blocks; replacement is not guessed.
Metadata and source are bound and rechecked before exact-approved submission.
The shared core CLI sends canonical item PATCH with status ORA_DELETED and
Effective-Of RangeMode=UPDATE. Only exact HTTP204 with empty body confirms this
route's response; other responses remain uncertain and cannot replay.
Independent readback requires a deleted source or a complete exact-number lookup
with no accessible match after the correlated 204. This confirms the UI-level
logical delete/removal, not physical deletion or global absence. A failed or
incomplete read cannot substitute for absence. Used CAPs retain strict migration
qualification. Source guards cover default and related-eLearning destination;
no complete atomic provider/all-content guarantee is asserted.

## Data Loader candidate validation (P1 implementation in progress)

`cap_lifecycle_loader_validation.build_candidate` is an offline, additive
validator/serializer for activate, deactivate and unused logical deletion. It
reuses native lifecycle policy and the existing registered PATCH mapping checks.
It binds the observed target, baseline and composite identity, emits only one
root MERGE/PATCH status row with registered `RangeMode=UPDATE`, and rejects
migration, unqualified mappings, missing template helpers and extra business
fields. `validate_candidate_dat` detects changed candidate bytes; it is not a
submission authorization or a substitute for Task Hook/archive validation.

Every candidate remains `write_eligible=false`. The candidate module itself does not enable a submission route. The separate disposable qualification route below is the only loader lifecycle execution exception. Frozen
approval integration and asynchronous execution protection remain prerequisites.
Existing REST preparation, submission and old-attempt recovery are unchanged.
The qualification publication/reconciliation on 12 October 2026 now exposes `effectiveOf`,
`RestAction` and the profile number in the root loader template, with a
number-only registered PatchUrl. This establishes template availability and a
consistent registered item path, but not loader PATCH acceptance, sparse omission
behavior or asynchronous lifecycle eligibility at execution time. Do not claim
live loader lifecycle acceptance from the offline tests or use the candidate as
an executable route.

## Disposable-only Data Loader qualification

Use `cap_lifecycle_session.start` and `evaluate` through the
[current session route](../../references/session-import.md), with its scoped
disposable authorization, current native eligibility, project/target binding and
profile reservation. The old file-based lifecycle prepare/submit functions are
retired. Do not infer readiness-waiver support from their historical contract;
the current launcher and adapter checks are authoritative. No general rollout,
used-CAP migration or physical DELETE is enabled. Preserve the one-row status
PATCH and effective context requirements. Exact Core session approval is separate
from authorization to use disposable QA data. Verify the accepted receipt through
`cap_lifecycle_session.verify` and independent native state readback before
releasing that attempt's reservation. Uncertain writes are never replayed.

## Execution-time protection status — 13 October 2026

No general Data Loader lifecycle gate was opened by the local P1 implementation. Retained Fusion source (`validateCatalogProfilesDelete` in `CatalogAdminProfilesHelper`) checks system-default deletion and an ELEARNING usage relation when no destination is provided. That source alone does not demonstrate all applicable usage/provider checks, locking across queue delay, or parity with the deployed target.

Service-owner acceptance must identify the execution-time enforcement for each lifecycle operation, demonstrate current deployment parity, and exercise changes to usage/provider/default conditions after enqueue and before execution. Disposable transport/state qualification remains separate. Used-CAP destination migration remains outside this implementation.
