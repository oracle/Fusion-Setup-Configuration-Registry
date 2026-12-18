# Community membership implementation readiness

For individual member/manager requests, first run the read-only discovery command
below in the selected active project. This route uses the existing Community
provider and core GET clients to inspect loader registration/template and Describe;
it does not read people or mutate memberships. Authentication remains owned by
core. It rechecks the configured environment against the project Run Book.

```sh
python3 pillars/hcm/learning-management/learning-catalog/scripts/community_membership_metadata.py \
  --project-root project/PROJECT --task manage-official-communities \
  --output project/PROJECT/decisions/membership-metadata.json
```

Select manage-topics or manage-categories for those tasks. Output distinguishes
registered components, template columns, described methods and unresolved
operation contracts. Discovery completion never means mutation readiness.
Do not promote an operation to executable based only on matching attribute names.

For CSV, existing filtered lists, analysis reports, hierarchy or direct reports,
use [native membership selection readiness](community-selection-readiness.md).
Its CSV route uses the shared membership host with `--file-membership` and Core
approval. The qualified worker/learning-assignment list routes use `--native-membership`
with independent initial-population readback. Directs and Hierarchy manager use
`--hierarchy-membership`, with native profile/result readback after processing;
the advance hierarchy population remains unverified. Analysis uses the separate
`--analysis-membership` route with exact report-name catalog resolution and
criterion/profile result readback. Its audience and report validity are not
verified before creation and must be disclosed in the preview. Local route support is separate from live acceptance.

## Combined non-file membership sources

For one existing Official Community, Topic or Category, select the shared host's
`--mixed-membership` route to prepare two to six distinct sources in one Core
Data Loader capture, preview and load. Supported sources are User Group, Worker
assignment filtered list, Learning assignment filtered list, Analysis report,
Directs and Hierarchy manager. `community_mixed_membership.py` composes the
existing source owners; it does not submit separate child loads.

Supply the host start command with `entries`, an array of the existing owners'
intents. User Group entries add `method: "User Group"` to the group intent;
other entries use the native selection intent unchanged. Use each method once,
one exact Community number, and the same Required/Voluntary role, Once/Continuous
evaluation and withdrawal setting throughout the request. Managers keep their
separate route. New-parent creation remains a separate approved operation.
For a new parent, first use the maintained
[parent identity continuation](community-parent-session.md). Its verified exact
ID/number is the next preparation's target; check that every prepared source
resolves the same ID. Never infer readiness for that handoff from source mapping
or empty-profile qualification alone. An older load without pre-create evidence
needs authoritative recovery or an explicitly selected existing Community.
Prepare sources with `community_mixed_membership.prepare`, then render the
returned private binding with `dat(binding)` for Core capture. Keep resolved
people and private bindings out of tracked repository files and public checkpoints.

The existing project, active Run Book, identity, privilege, registration and
source checks remain mandatory. Each owner must report readiness, and all source
preparations must agree on the environment, parent, Run Book and baseline. The
combined capture uses one `membershipCriteria` section; source-specific fields
absent from a row remain blank. Core validates the captured data and owns the
exact human approval. Recheck all sources and the baseline at approval; drift
requires a new preview. Required additions with existing active Voluntary roles
are rejected by this route pending separate supersession verification.

The preview discloses known unique roles and that report/hierarchy audiences
are determined during processing. Never present a known subset as the complete
combined audience. Check every saved criterion and its independently observed
memberships, preserving parent settings, existing criteria and roles. Overlapping
people count once in known roles; completion counts verified criteria. One
verified source cannot stand in for another. Only eligible pending criteria may
use the disclosed conditional Core ESS follow-up, coordinated through the shared
processing journal. Partial load/readback failures retain independent results and
require reconciliation; they never authorize automatic reload. Resume the same
accepted receipt with `--mixed-membership --resume` and its existing checkpoint.

This is locally tested route support, not evidence of combined live acceptance.
CSV remains on the separate two-stage `--file-membership` route, whose saved-file
and membership readback are required. CSV attachment verification, advance
report/hierarchy audience previews, later Continuous population changes and fresh
combined acceptance on each Community type remain separate verification work.

The historical registration payload contains membershipCriteria but no userAccess;
current target-environment discovery dated 2026-10-15 confirms the separate `userAccess`
component and its current operation mappings. Re-run discovery for the selected
environment before each preparation.
Member additions use source-confirmed membershipCriteriaTypeId and Person/type enums;
current deployed mappings and person-level completion still require verification. Pending-request approve/reject methods are
unconfirmed. Source-confirmed role semantics are in community-operation-contract.md.

After discovery, implement only reviewed operation mappings through core Data
Loader. Preserve distinct roles, use soft withdrawal, and retain at least one
active manager. A replacement must be added and verified before removal. Existing
catalog association keys and DELETE behaviour cannot substitute for membership
mappings. Existing parent, catalog and workbook routes remain independent.

Current session preparation supports individual Required/Voluntary member
addition/type change, manager addition, Required/Voluntary member removal, and
manager removal through the reviewed `userAccess` PATCH mapping. Each operation
still requires fresh target/access checks and the normal core Data Loader preview
and exact approval. No direct REST write fallback is authorized.

Existing User Group additions have a separate session adapter described in
[User Group qualification](community-workbook-sessions.md#existing-user-group-capability).
Use `--group-membership` with one exact Community and one Required/Voluntary
group intent. This route retains the group criterion rather than converting its
participants into individual input rows. Omitted Required/Voluntary evaluation now
defaults to Continuous with withdrawal Yes; explicit choices are preserved. See
[membership intake defaults](community-membership-defaults.md). The historical first Once-default trial required
the explicit qualification choice; Continuous remains blocked where processing
fields are absent from loader registration. The qualification environment Official, Topic and Category
Required/Once trials passed on 22 October 2026, including expanded-role readback
and existing role preservation. Voluntary/Once also passed across all three types
with existing Manager roles preserved. This live scope used processed one-person
groups; Continuous still requires explicit registration fields and separate acceptance.

## Offline business contract

`community_membership_contract.py` validates individual request intent and evaluates
canonical, owner-resolved role snapshots. It checks role independence, duplicate
requests, eligible member transitions, pending-request visibility and manager
preservation. Its `candidate` result is a business-state
assessment only: every result retains `mutation_ready: false`. It is not a live
provider, Data Loader serializer, preview adapter or authorization decision.
Never feed unverified user-supplied state into execution as though it were readback.

## Inputs and assessment boundary

User requests contain `task`, one `parent` selector (`id`, `number` or exact `title`)
and 1–100 `rows`. Each row has a unique `row_id`, a supported `operation`, and
`person: {kind, value}`. Exact person kinds follow the Learning Audience owner;
partial-name search is not an executable selection. Add member and change member
type require `member_type: required|voluntary`. Existing changes require
`role_key`; add operations must omit it. Unrelated fields and control characters
are rejected. Inputs are not silently coerced from floats or booleans.

The offline resolver uses canonical rows containing `parent_id`
and `person_id` as positive ID strings, replacing the person selector. Canonical
roles carry `parent_id`, `person_id`, `key`, `role`, `status`, and `source`.
`assess_batch` requires the selected `parent_id`, complete pagination, canonical
visibility and independently validates those inputs. Roles from another parent
are rejected. Valid canonical roles are manager/required/voluntary; statuses are
active/pending/withdrawn/rejected; source is individual/externally_managed/unknown.
These business values are not Fusion payload enums.

`no_op` means no requested business-state change. `candidate` means business
checks passed but mapping, permission, preview, approval and execution are still
unavailable. Both retain `mutation_ready: false`. Contract errors use
`input_validation`; invalid registration uses `catalog mismatch`; live transport
and authentication failures retain their core failure class. There is no offline
flag that grants execution authority. The live session route permits one manager
removal at a time, requires another active manager, and relies on Fusion's
last-manager guard.

Review the [registration checklist](community-membership-registration-checklist.md)
and [acceptance scenarios](community-membership-acceptance.md) before implementing
any mutation adapter. All three tasks share these boundaries. Keep actual people
and environment captures in private owner-managed storage. The v3 workbook adds a Members sheet for individual Required, Voluntary and
Manager additions. Follow [workbook sessions](community-workbook-sessions.md);
v1/v2 workbooks retain their original behavior.

## UI-observed member and manager removal

The supplied `CommunityMemberRemoval.har` captures the UI withdrawing a
`userAccess` child with an item `PATCH` and HTTP 204. Its body is:

```json
{"userAccessStatus":"ORA_ASSN_REC_WITHDRAWN","userAccessStatusChangeType":"ORA_WITHDRAW_SPEC"}
```

Current target-environment registration snapshots for Official, Topic and Category contain
the `userAccess` child, parent key `learningItemNumber`, local key
`userAccessNumber`, and writable `userAccessStatus` and
`userAccessStatusChangeType`. The removal DAT now follows that observed transition
for Required/Voluntary members and Managers. It does not patch
`membershipCriteriaStatus`; member groups and criteria do not block preparation.

Preparation still resolves the exact person, active `userAccess` row and
community, verifies the signed-in operator is an active community manager, and
passes Core/Fusion privilege checks. Manager removal additionally requires
another active manager to remain. Core Data Loader owns source comparison, task
rules, preview and approval. These checks prevent a wrong-person or wrong-role
change; they do not require group membership to be absent.

After a load, independently read back the selected `userAccessNumber` and confirm
it is withdrawn, no active role of the same member type remains for that person,
and all unselected roles are unchanged. This readback is also how we detect a
role that remains or is recreated through a group or processing rule. The HAR's
HTTP 204 confirms that the UI request was accepted; it is not live Data Loader
acceptance or post-load verification. Required/Voluntary and Manager withdrawals were live verified in the qualification environment for all three types on 15 October 2026; see community-membership-acceptance.md for the bounded evidence.

## Manager removal

Manager removal targets the exact active `userAccess` assignment, keyed by
`learningItemNumber` and `userAccessNumber`, with `RestAction=PATCH` and
`userAccessStatus=ORA_ASSN_REC_WITHDRAWN`. The qualification environment metadata snapshots for
Official, Topic and Category confirm the direct child, `PATCH`, and writable
status field. The source UI follows the same soft-withdrawal contract.

The live session accepts one exact manager name per operation. It requires one
active manager assignment for that person and at least one other active manager.
It emits `userAccessStatus=ORA_ASSN_REC_WITHDRAWN` and
`userAccessStatusChangeType=ORA_WITHDRAW_SPEC`, matching the supplied UI HAR. It
never removes the final active manager; add and verify a replacement first. The
core Data Loader session owns preflight, preview and approval. Live manager
withdrawal and retained-manager readback passed for all three types on 15 October 2026.

## Offline resolver and readback foundation

`community_membership_resolver.resolve(request, provider)` accepts an internal
owner-supplied provider with parents(selector, subtype), people(selector),
roles(parent_id, cursor) and criteria(parent_id, cursor). Parent/person results
must be complete exact candidate lists from authorized owner lookups. People
contain canonical id and explicit eligible=true. Non-ID selectors must be
matched exactly by the owner; this module does not implement people searching.

Role pages have exactly items and next; next=null means complete. Criterion
pages are read only when the operation needs them. Repeated cursors, duplicate
keys, empty continuing pages, excessive page counts, wrong-parent records and
unmapped states fail. UI-style removal selects the exact active userAccess role
and does not depend on criterion or member-group state. The module returns an
in-memory baseline and business assessment, with mutation_ready=false.

`community_membership_readback.verify` independently fetches roles and reads
criteria only when the operation needs them. It checks expected effects and
preservation of baseline roles outside the requested changes, and reports
observed, pending or preservation_conflict. Removal requires the selected
userAccess row to remain readable as withdrawn; missing records are not assumed
successful. Pending-request actions remain blocked. Observed effects never
certify load attribution.

`monitor` performs at most 20 observations and returns a timeout/resume instruction;
it has no submission, automatic write retry or persistence capability. The future
workflow owns scheduling, elapsed-time diagnostics, receipts and private storage.
Transport/authentication exceptions propagate to that owner for classification.

No live provider, REST routes or user-facing execution command is added. Deployed
field translation, privileges, processing receipts, storage and Data Loader
handoff remain gated on current target-environment evidence. Existing Community workflows
do not import these modules. Synthetic fixtures verify these offline boundaries.

## Offline Data Loader preparation

community_membership_preparation.prepare_offline consumes synthetic normalized
resolution and reviewed mapping fixtures. It reassesses business state, renders
child-only DAT through core _csv_to_dat and packages each row through core
prepare_archive. Returned artifacts stay in memory; temporary files are removed.
Use synthetic people only until private storage integration is reviewed.

Mappings explicitly identify component, method, direct parent, semantic columns,
registered_fields, required_fields, lengths and optional effectiveOf constants.
Source-confirmed field names cannot be overridden. Parent/local DAT columns remain
metadata-dependent; this offline adapter does not certify their deployed mapping.
No-op and unmapped rows emit no archive. Manager removal requires another active
manager to remain; use the fresh live session route for its single-row preflight.
Closed-request
actions remain outside this preparation contract. Output fingerprints and archive digests
bind the offline preview, but do not constitute core approval artifacts.

The adapter has no upload entry point. It returns approval_ready=false and
write_eligible=false with explicit pending gates. Actual core preflight, Run Book
binding, permission checks, freshness checks and membership Task Hook rule evaluation
must be implemented after deployed evidence is available. Existing association
rule results cannot be reused as membership validation claims. No direct REST
write or approval shortcut is introduced.

## Read-only selection route

After discovery, community_membership_selection.py accepts --project-root and
--input-stdin with {"names":["Exact Full Name"]}. It reuses the Community provider
for exact subtype parent selection and returned userAccess GET links, plus the
Learning Audience person_lookup owner for exact authorized worker lookup. It
chooses an Active community whose title contains Test per subtype, reports only
minimal selections and counts, and records a redacted run. Input and person
results are never saved in project files. Authentication remains core-owned.
This route performs no write-permission assessment, membership ownership inference,
preview or mutation. Ambiguous or missing names require explicit resolution.

For an explicitly requested roster-based operation, `community_membership_roster.py`
requires `targets` and an explicit `preserve_name` in its stdin input; no person
is hardcoded. It
reads one exact active community per subtype, follows its returned `userAccess`
link, and resolves active role identities
through the Learning Audience person lookup. Its output is read-only and remains
in memory/stdout; the durable run record is redacted. Unknown active role types,
unresolved identities, or incomplete state block the affected removal preview;
member-group presence does not. The roster is discovery evidence only: each named person
must still pass the current operation-specific membership inspection, permission,
metadata, Task Hook, and Data Loader preview checks.

community_membership_mapping.derive converts captured discovery into candidate
operation mappings with exact ancestry/key checks, method/field writability,
create-only ORA_W requirements and explicit length limits. Following core
validation, ORA_Y is not applied as a blanket mandatory-column rule to every DAT
operation. Candidate mapping does not establish freshness, access or approval.

## Governed membership session preparation

The supported session evaluator is `community_relationship_session.membership`,
which calls `community_membership_live.inspect` and maps the selected operation
through the current Data Loader metadata. Core's interactive catalog import owns
source comparison, task rules, preview and exact-artifact approval. The legacy
file-based `community_membership_live.py --output` handoff is retired and rejects
execution; there is no direct REST write or standalone upload path.

Missing/ambiguous people, pending assignments, unknown access, no active operator
manager, stale mappings or source changes stop preparation. Person-bearing source
files and previews remain private, and project audit records do not contain names.

## Supported individual membership preparation

The live session accepts Required/Voluntary member addition, member-type change,
manager addition, Required/Voluntary member removal and manager removal. Manager is a distinct
role, not a member type. Pending-request approval/rejection remains unsupported.

Example stdin for an existing voluntary member:
`{"names":["Exact Full Name"],"member_type":"required","operation":"change_member_type"}`.

A same-type active membership is a no-op. An add request for a different existing
type blocks and requires explicit change intent. Type change selects the exact
active userAccessNumber and uses the current reviewed userAccess PATCH mapping;
it never creates another membership criterion or modifies the manager role.
Unknown, pending, ambiguous and missing member roles fail closed. Required
membership can create required-learning obligations; the immutable preview carries
that impact for exact-artifact approval. Changing back to voluntary can alter
those obligations and is also disclosed.

Individual additions and member-type changes use current verified OAuth identity,
complete active Learning Specialist role evidence and an independently resolved
active operator-manager role on the selected community. A separate access-audit
artifact is not mandatory. Supplied audits must match the exact type-change
operation and community and must pass assessment; known denials still block.
This is an assessed preparation policy, not proof of Fusion write authorization.
Fusion enforces the approved write. Topic type changes passed live in both directions
on 15 October 2026; Official and Category use the shared implementation but remain
not independently live verified for type changes.
Type changes include registered `effectiveOf=RangeMode=UPDATE` on userAccess PATCH.

Member removal input is `{"names":["Exact Full Name"],"operation":"remove_member"}`; manager removal uses `"operation":"remove_manager"`. Each request targets one exact active `userAccessNumber` with `RestAction=PATCH`, `userAccessStatus=ORA_ASSN_REC_WITHDRAWN`, and `userAccessStatusChangeType=ORA_WITHDRAW_SPEC`. Member-group and criterion rows are not prerequisites. Manager removal requires at least two active managers before the request; the server-side guard remains authoritative. Approved live withdrawal and retained-manager readback passed across all three types on 15 October 2026.

### Mixed-type additions in one file

Use `{"members":[{"name":"Exact Person One","member_type":"required"},
{"name":"Exact Person Two","member_type":"voluntary"}]}` to prepare one
community DAT/ZIP with one shared METADATA header and two MERGE records. Each
row retains its own type. Up to 20 compatible additions are accepted per load.
Typed `person` references support full_name, person_number, email, username and
person_id through the Learning Audience owner. The existing names/member_type input remains supported;
do not combine the two formats. One operation and one parent apply per ZIP.
Exact-person resolution, duplicate checks, preview approval and independent
post-processing role verification remain required. This input does not authorize
cross-parent batching or automatically convert existing different-type members.

## Process User Access after an individual Community access addition

Use this sequence after Required or Voluntary membership-criteria additions and
Manager role additions on Official, Topic, and Category communities. The Data
Loader write and Process User Access are separate stages. A successful
individual addition must always enter this decision flow; submit Expansion only
if the requested final `userAccess` role has not appeared and no earlier
automatic request is outstanding. A matching active role is completion evidence
and does not need another broad process run.

1. Confirm the membership/manager Data Loader request is terminal and has no
   failed rows. Read the exact community's direct `membershipCriteria` and
   `userAccess` children through the declared Community provider. Match each
   requested person to the criterion and requested role: Required or Voluntary
   for individual membership criteria, Manager (`ORA_CMNTY_MANAGER`) for a
   manager-role addition.
2. If the matching role is active, report it as complete and do not submit a
   process request. If the criterion is absent, rejected, inactive, ambiguous,
   or has a failed loader row, stop and resolve that condition first. A pending
   criterion (`ORA_ASSIGN_NEW`) or a pending manager assignment with no active
   role is a candidate condition for Process User Access; by itself it does not
   prove that no earlier process request is still running.
3. Reconcile any known automatic Process User Access submission before creating
   a new request. Track a known ESS request through the shared ESS submitter.
   If a backend-triggered request may have been sent but its receipt cannot be
   established, stop and use the manual Fusion process page or obtain an
   operator's request ID. Do not submit another request from an uncertain state.
4. Submit a new process request only when the exact target job contract is
   established: current `jobDefinitionId`, `application`, ordered typed request
   parameters (if any), selected environment, and submission privilege. Source
   these values from an approved Community process contract or current target
   evidence. For the reviewed Community implementation, the source-backed
   contract is:

   ```json
   {
     "jobDefinitionId": "JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/ProcessUserAccessJob",
     "application": "EarHcmEss",
     "product": "PER",
     "description": "Expansion execution type funnel job",
     "requestParameters": [
       {
         "name": "submit.argument3",
         "paramType": "STRING",
         "value": "ORA_WLF_ASSIGN_TYPE_EXPANSION"
       }
     ]
   }
   ```

   Community source calls the job only when `ProfileOptionUtil.isProcessUserAccessEnabled()` is true and passes `ORA_WLF_ASSIGN_TYPE_EXPANSION` as the third scheduler argument. The expansion event set includes manager as well as Required/Voluntary member assignment types. The job metadata identifies the package/name and effective application. The parameter VO's display default is `ORA_WLF_ASSIGN_TYPE_RECONCILE`; never omit `submit.argument3` or use that default for member additions. Confirm the target environment's deployed job and application before first submission. The VM bundle is source evidence, not proof that this version is deployed.

   **Scope warning:** the backend trigger passes no community or person selector
   (`jobParams[0] = null`); the Scheduler request accepts no such filter in this
   source contract. Expansion selects eligible pending event assignments across
   the learning assignment domain. Job metadata's default event-type list
   includes Required, Voluntary, manager, viewer and member event types. A manual
   submission therefore is not limited to the community/person that prompted
   it. Disclose this broader processing scope in the combined membership/load approval.

   **An optional selector is not proof of isolated processing.** Current Oracle
   [Learning background-process guidance](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html)
   describes an access-group selector. The reviewed source exposes it as
   `submit.argument4`, but `ReconcileAssignmentProfileWorker` treats its value as
   an access-group number, resolves an assignment profile, marks that assignment,
   and then submits another `ProcessUserAccessJob` with only the Expansion mode.
   That child does not receive the selector and can enter the broad batch path.
   This source behavior does not establish the isolation suggested by the public
   description. A Community number, criterion ID or assignment-profile number
   is not a qualified substitute for the access-group number. Do not add this
   parameter to claim Community-only scope or substitute internal child-worker
   parameters. Qualify the deployed job and all downstream work before adding a
   narrower contract. The existing payload and scope disclosure remain binding.
5. Include the exact ESS request, target environment, global scope, and polling
   options alongside the unchanged Core Data Loader preview under the
   [Learning approval policy](../../learning-management-common/references/ess-follow-up-approval.md).
   Ask for explicit approval of both stages together. The
   `community_membership_session_runner` retains that exact consent and continues
   automatically after verified setup and duplicate reconciliation. Ask separately
   only when consent was omitted, lost or the proposal changed; an explicit decline
   defers processing without discarding the approved load. Form the immutable
   `approved_submission` envelope required by
   `schemas/ess-delegation-contract.schema.json` and call
   `core.fusion-api.ess-job-submitter` once. The shared submitter owns ESS
   authentication, submission, polling, and status handling. Do not call the
   Scheduler endpoint directly. Load approval covers ESS only when the exact conditional job was disclosed; if omitted or changed, obtain one approval for the concrete remaining job.
6. After a terminal ESS state, independently reread `userAccess` and verify
   exactly the requested active roles and types. ESS success alone does not
   prove member access. If the API reports `SUCCEEDED` but omits the cause or
   other fields so the core success classifier returns false, do not call it a
   confirmed ESS failure: use the independent role readback to determine the
   member outcome and report the missing ESS status metadata. If the exact
   roles are active, mark the membership outcome verified with a process-status
   diagnostic. On an unsuccessful terminal state, timeout, uncertain
   submission, or missing role, retain the request ID and diagnostics and stop
   for reconciliation; never retry automatically.

### Current execution boundary

The VM source identifies the job contract and the three Community skills
delegate ESS transport to the shared submitter. Before live automation, verify
the deployed target-environment job identity/application and the operator's submit
privilege. The backend may automatically submit after commit when its profile
option is enabled; inspect recent requests and compare their submission time
with the membership load/criterion update before submitting. Track a matching
request instead of duplicating it. If the automatic trigger cannot be
reconciled, stop for manual process-page reconciliation and retain its request
ID. Because Expansion is broad, do not submit solely to target one community's
members. Membership criteria loads and independent role readback remain
separate. If ESS reports `SUCCEEDED` with omitted completion metadata, use the
verified role readback as the membership outcome and retain the ESS status gap;
do not resubmit the global job.

### Removal effective-date context

The successful CommunityMemberRemoval.har PATCH includes the HTTP header
`Effective-Of: RangeMode=UPDATE`. Member and manager removal therefore require
`effectiveOf` in both the current `userAccess` registration and its DAT template.
The removal mapping supplies `effectiveOf=RangeMode=UPDATE` as a transport
constant; it is not a JSON body property or a REST Describe attribute.
In the APEX registration, enable **User Access → Is Effective Date**, then save,
publish and reconcile before refreshing loader metadata. The existing parent
and catalog-item child use this effective-date setting. Do not add a duplicate
custom header or surrogate-key attribute. POST additions retain their current
fields. A registered header and passing local tests do not prove a successful
withdrawal: verify the approved load and exact active-role readback.

### Operator identity with an empty workers result

After validating the exact active SCIM account, resolve its person number through
`workers`. Only a complete empty result may use the existing Learning Audience
`person_lookup` owner with `kind=person_number` and that exact SCIM value. Require
one resolved identity with the same person number. Never substitute a display
name, accept a mismatched number, or fall back after failed or ambiguous reads.
This establishes identity only; current Community manager and write-access
checks still apply. The shared owner performs `workersLov` reads through core.

## Verified removal outcome and recovery boundary

On 15 October 2026, approved Data Loader withdrawals and independent complete
`userAccess` collection reads verified Required, Voluntary and Manager removal
for Official, Topic and Category. Nine requested roles were removed; the
explicitly retained manager remained active in each community. The collection
omitted removed assignments rather than returning withdrawn rows. This proves
absence from the current role collection together with successful load counts;
it does not prove historical-row status or lasting exclusion after future
group reconciliation. The offline readback helper still requires a readable
withdrawn row and must not be represented as the automated verifier of this
collection-absence evidence.

For recovery, inspect loaded and failed row counts as well as the dataset status.
If an operator reports cancellation but the dataset still says In progress,
route read-only reconciliation to `core.fusion-api.ess-job-submitter` for the
exact existing request. Confirm terminal cancellation before preparing a fresh
Core preview and obtaining its approval. Do not infer cancellation from elapsed
time. Successful retries after cancellation do not establish the cause of a
dataset-summary lock warning. Process User Access Expansion is an addition
workflow decision, not a prerequisite for these verified withdrawals.


## Automatic post-load continuation

Use `scripts/community_membership_session_runner.py` for all three Community tasks.
It owns the attached host and calls `community_membership_processing.py`; do not
recreate temporary demo hosts or stop at an instruction to run the process manually.
This adopts the Self-Paced Learning separation of load, approved ESS delegation,
and independent readback, plus Learning Audience's combined setup/follow-up
approval pattern (`user_group_followup.py`). It changes only the Learning pillar.

```text
Capture and validate membership/manager input in the Core session
  -> Show Core load preview + exact Expansion proposal and global scope
  -> Record explicit approval of the requested stages
  -> Submit approved load once; Core monitors it
  -> Read requested active roles
       All active -> Complete; no ESS needed
       Pending assignment -> Reconcile automatic/existing ESS
          Known request -> Track it, then reread roles
          No request confirmed -> Submit approved envelope once through Core
             -> Retain receipt -> Core polls -> Reread exact active roles
          Lookup failed / submission uncertain -> Retain state; reconcile
```

### Run the shared host

Start `scripts/community_membership_session_runner.py` with the same `--source`,
`--task-context`, `--task-name`, `--sequence`, `--properties` and `--run-config`
arguments as the Catalog launcher, plus:

- `--project`: the active project directory.
- `--task`: `manage-official-communities`, `manage-topics` or `manage-categories`.
- `--community-number`: the resolved community number.
- `--checkpoint`: a new JSON path under that project's
  `state/community-membership/attempts` directory.

Keep stdin/stdout attached. Supply the resolved conversational or workbook intent
in memory as the first command, for example:

```json
{"command":"start","members":[{"name":"Exact Person One","member_type":"required"},{"name":"Exact Person Two","member_type":"voluntary"}]}
```

For a manager use `{"command":"start","operation":"add_manager","names":["Exact Full Name"]}`.
Alternatively use `people` with typed kind/value selectors. The same selectors
are accepted as `members[].person` for Required/Voluntary additions. See
[workbook session examples](community-workbook-sessions.md#members-and-managers).
The host starts the public Catalog launcher, checks Core's captured `records`
and `nativeSources` against the current membership inspector, and requests Core's
preview. Display that Markdown unchanged, followed by the separate conditional
Expansion proposal, target, parameters and global scope. After explicit user
approval of the displayed stages, send:

```json
{"command":"approve","user_authorized":true,"ess_decision":"approve"}
```

`ess_decision=load_only` or `defer` approves only the displayed load and defers a
new ESS submission; `{"command":"cancel"}` cancels before submission. Never infer
ESS approval from load-only approval. Approval exists only in the attached host;
checkpoint files cannot restore it or authorize a replacement load.

### Automatic execution and recovery

1. The host retains actual captured DAT/workbook content and current metadata,
   parent/person/role, environment and Run Book bindings in memory. Revalidation
   immediately before submission detects actual changes. Native DAT content is
   included in the binding, not only the structured `records` array.
2. The accepted Core Content ID, Request ID and data-set name are retained before
   monitoring. Actual `get_data_load_info` results must match that receipt and
   expected row counts with no load errors before processing can start. A claimed
   success flag or another load's status cannot release this stage.
3. `community_membership_readback.observe` reads the exact parent and returned
   child links through the existing Community provider. It verifies exact active
   person/type roles and derives pending Required/Voluntary criteria from
   `ORA_DEST_INDIVIDUAL`, the correct `membershipType` and `ORA_ASSIGN_NEW`.
   Missing, rejected, inactive, duplicate or wrong-type criteria are reconciliation
   conditions. Active managers complete immediately. Nonactive manager statuses
   are not inferred to be pending; that deployed status contract still needs
   qualification before automated Expansion for a pending manager.
4. This post-load stage selects read-only ESS discovery through the Core
   submitter's documented importable `request_json`, `build_url` and
   `get_job_request` functions. It reads `/ess/rest/scheduler/v1/requests` using the
   existing `jobDefinitionId eq "..."` filter without the recent-time cutoff or
   field projection, follows validated returned next links or the documented
   `/requests/search/{pageIndex}` numbered path, and resolves request details.
   Numbered pages must advance and are read through an explicit empty page;
   a short nonempty page is not treated as proof of completion. Job, application, Expansion mode and terminal pagination must be
   established before reporting complete absence. A missing field, failed read,
   unsafe link or incomplete page is a specific recovery condition, never an
   empty result. Core continues to own authentication and HTTP.
5. Known matching requests are tracked instead of duplicated. The environment,
   job and mode coordinator shares an accepted request across local Community
   operations where applicable. It records dispatch intent before calling Core
   with the full validated `approved_submission` envelope and records the accepted
   request immediately. A lost response or interrupted dispatch is reconciled;
   it is never automatically replayed. Local coordination cannot establish
   server-wide exclusivity or visibility of requests hidden by permissions.
6. Process tracking and business readback are separate. A tracking exception or
   sparse ESS status still permits independent role verification. Exact active
   roles establish business completion without requiring attribution to a
   particular ESS request. ESS success with missing roles remains incomplete.
   Removal and type changes never enter this addition runner.

### Resume an interrupted accepted load

Run the same host with its existing `--checkpoint` and `--resume`; omit `--source`
and do not send a new `start` command. Retain the same project, task, community,
Run Book and environment arguments. The runner checks the accepted receipt and
current binding before reading status. It never uploads another load in resume
mode. If a known ESS request exists, tracking resumes without a new approval.
Valid retained, receipt-bound ESS consent also continues without another prompt.
Only when consent is missing and a new job is needed does the runner emit a fresh
`awaiting_processing_approval` proposal; present it and obtain the user's decision
before sending `approve_processing` or `defer_processing` with
`user_authorized=true`.

A retained load-only/defer choice remains deferred during ordinary `--resume`.
When the user subsequently requests processing, add `--review-processing` to that
same accepted-load resume. The flag only reopens the processing review; it grants
no consent and never reloads the criterion. Successful-load and exact pending-role
checks, duplicate reconciliation and the exact remaining-job preview still apply.
The host retains the resulting ESS decision in a new private manifest version and
atomically publishes its hash in the checkpoint before dispatch. A later resume
can use that unchanged consent without repeating the question. Failed persistence
blocks dispatch and leaves the previous recovery version usable.

Business consent and execution permission are separate. Record an automatic
execution-review denial as `execution_review_blocked`, not as a user refusal or
`defer_processing`. The Python runner cannot observe a rejected host tool call;
the trusted chat host must report the actual review outcome. If the user approved
the exact disclosed job but the execution control denied it, send this event at
the pending processing review (use the emitted proposal hash):

```json
{"command":"execution_review_denied","user_authorized":true,"proposal_sha256":"<exact proposal hash>","reason_code":"environment_wide_scope"}
```

Use `execution_policy` when the denial did not specifically identify global
scope. Never copy raw tool diagnostics or private data into the event. If no
runner is attached, use the same accepted checkpoint and original route arguments
with `--resume --record-execution-review-denial` and send that event on stdin.
This mode only records local recovery state; it makes no Fusion calls, cannot
submit a job and returns exit code 2 for the blocker. It rejects an existing
processing reservation/receipt, which must instead be reconciled. Do not start a
second runner while the original runner holds the session lock.

The record preserves business approval, the accepted load receipt and current
upload/readback evidence. It is bound to the exact proposal, receipt, membership
binding and Run Book in the private manifest. Ordinary `--resume` can verify the
saved file and memberships; pending members remain blocked without a new job.
Already-active members can complete through readback. Older checkpoints remain
compatible; a previous defer is not automatically reinterpreted as a denial.

Present the recorded reason and supported next steps. In the affected Codex chat,
the permissions control below the message box may offer **Ask for approval** for
human execution review. If locked or unavailable, the Codex workspace owner or
administrator can inspect the applicable policy in **Admin Console → Agent
security**. These are documented controls, not a discovered named owner or a
guaranteed per-job unlock. See [permission modes](https://learn.chatgpt.com/docs/permission-modes)
and [managed configuration](https://learn.chatgpt.com/docs/enterprise/managed-configuration).

Neither `--review-processing`, retained consent, a mode change nor a plain chat
approval clears a denial. Only after the supported execution control actually
permits the exact action may the trusted host resume with `--review-processing`
and report the permitted outcome at `awaiting_execution_review`:

```json
{"command":"approve_processing","user_authorized":true,"execution_review":{"source":"supported_execution_control","decision":"approved","proposal_sha256":"<exact proposal hash>"}}
```

This event reports a real host review outcome; it is not a policy override or an
alternative permission mechanism. The runtime must still permit the invocation.
Do not manufacture this event from user assent or a settings change, or send it
in a speculative retry. Retained unchanged business approval needs no repeat
business question. Fresh load/role checks and duplicate reconciliation still run
before dispatch. Do not change the payload, use another client or invoke child
jobs to bypass a rejected action. If execution remains denied, stop and report
the blocker with the accepted checkpoint; do not re-upload the CSV.

Recovery uses a user-owned private temporary manifest with mode 0600 containing
the expected role identities, accepted receipt/binding and separate receipt-bound
ESS authorization. It contains no captured DAT/workbook content or Core load approval. The project checkpoint records its
path and integrity digest, not the personal identifiers. If it is missing or
changed, reconcile the accepted receipt and identities; do not restart the import.

The initial explicitly approved conditional follow-up continues without another
approval prompt while its host is attached. Captured content and Core load approval remain
only in runtime memory; project records contain redacted outcomes and receipts.
The target's full ESS collection response and the integrated automatic live route
still require the qualification environment acceptance. Local tests establish adapter behavior, not
live privileges, pagination semantics or a successful automatic ESS submission.

## Membership metadata stability

Preview checks compare the selected operation's semantic registration contract:
BO identity, parent keys, child ancestry/identity, actions, key mappings, required
fields, lengths, writability and ordered DAT columns. Links, timestamps and
unordered attribute/action response order do not invalidate an unchanged mapping.
Changes to another membership component do not invalidate this operation.
Actual contract differences report field paths, without leaking metadata values,
and require a fresh preview. Role state, environment, Run Book and source-code
freshness checks remain in force. This is not an automatic submission retry.

### ESS runtime and recovery

Before starting a membership session, install `requirements.txt` into the
Python environment used by the runner. The runner checks the JSON Schema validator
and envelope schema before any load submission. Missing dependencies are local
runtime failures, not Fusion submission failures.

The private accepted-load recovery manifest retains separate ESS authorization
bound to the exact proposal, receipt, Run Book and membership binding. Core load
approval remains in memory. Recovery checks the manifest hash against the project
checkpoint; changed bindings cannot authorize processing. Older manifests without
ESS authorization require a new processing decision only if a new job is needed.

An explicit zero-count Scheduler response without contradictory paging is accepted
as empty. An empty `items` array alone still requires final-page evidence. Lookup
errors and uncertain submissions never authorize an automatic retry.

A successful membership load may return a null `PostProcessStatus`. When the
transfer/import/load statuses, exact row counts and zero-error diagnostics all
confirm success, this does not block the separate conditional Expansion job.
Explicit unsuccessful loader post-process statuses still prevent continuation.

Scheduler numbered pagination contract:
https://docs.oracle.com/en/cloud/saas/applications-common/26b/farca/api-scheduler.html
