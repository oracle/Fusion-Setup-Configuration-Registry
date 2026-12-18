# Official Community parent workflow — steps 1–3

Implemented locally on 2026-10-05. The task-local CLI provides intake/preview,
read-only target resolution, parent POST/PATCH artifact preparation, and separate
parent/manager readback. It delegates serialization, exact approval, submission
and monitoring to existing owners. There is no new mutation or login command.

The [operation inventory](operation-contracts.json) distinguishes source support,
implemented adapters and target verification. No operation is target-certified
by local tests alone. Use the operation inventory to identify supported adapters
and unresolved service contracts.

## Inputs and commands

Run from the repository root. The CLI is
`scripts/official_community_workflow.py` relative to this skill. Use `--help` for
arguments. `plan` uses no external calls. All other commands require the active
project/Run Book and declared community read/preparation workflow. Retain runtime
inputs, outputs and owner evidence under that selected project. Output paths must
be new; `prepare --output` is a new directory, other outputs are JSON files.

Guided create input:

```json
{
  "operation": "create",
  "inputs": {
    "title": "Engineering Community",
    "summary": "A community for shared engineering learning.",
    "member_contributions": true,
    "featured_start": "2026-10-05",
    "featured_end": "2026-11-05"
  }
}
```

Multi-row input uses `{"rows": [...]}`. Every parent has a stable `row_id` and
`operation`; optional `inputs`, `selector` and `children` retain business intent.
Use `selector` with exactly one string `id`, `number` or exact `title` for an
existing parent. A read without a selector lists accessible Official Communities
with bounded complete pagination. An update requires a selector and at least one
business field. Explicit null is retained as clear intent but blocked until the
loader's null serialization is confirmed; it is never turned into an omitted field.

Each child has `row_id`, `operation`, optional `inputs`, boolean `required`, and
`disposition` of `include` (default), `defer` or `exclude`. Steps 1–3 do not execute
children. Included children block the full parent handoff. Optional children may
be explicitly deferred/excluded in a revised preview; required children still
block. The preview retains their inputs and disposition. Separate updates to the
same resolved parent must be consolidated before approval.

```text
python <skill>/scripts/official_community_workflow.py plan --input <request.json> --output <new-plan.json>
python <skill>/scripts/official_community_workflow.py resolve --input <request.json> --project-root <project> --output <new-resolution.json>
python <skill>/scripts/official_community_workflow.py prepare --input <resolution.json> --row-id <row> --project-root <project> --context <task-context.json> --output <new-preparation-directory>
python <skill>/scripts/official_community_workflow.py verify --input <resolution.json> --row-id <row> --parent-id <returned-id> --parent-number <returned-number> --project-root <project> --output <new-readback.json>
```

`<skill>` is
`pillars/hcm/learning-management/learning-catalog/manage-official-communities`.
These are templates, not instructions to run an unbound live operation. The
workflow writes no approval and performs no upload or initiation.

## Resolution and readiness

- Create reuses the existing community resolver; updates validate only requested
  scalar changes against current Describe and loader registration. Current
  featured dates participate in date ordering checks. Unrequested fields are
  retained, and matching values yield a no-op with no load artifact.
- Summary maps to `learningItemDescription`. REST requiredness follows current
  metadata; requested Redwood parity requires separate owner evidence. Missing
  generated text is not fabricated. If permitted UI generation is used, retain
  its reviewed text as summary and keep the UI-parity evidence separate.
- Omitted create contributions remain disabled (`N`), as the current defaulting
  rule and resolver implement. Explicit true maps to `Y`, false to `N`. Updates
  preserve the existing setting when omitted. The earlier phrase “Y is the enabled
  value” is not an unconditional default or permission to enable contributions.
- Exact reads use a subtype-filtered query, check the returned identities and
  follow same-origin item/manager links. Shared pagination failures remain
  incomplete reads. Title ambiguity never chooses an arbitrary item.
- Functional, object, loader, DFF and applicable UI readiness remain separate.
  Readable metadata and manager rows alone do not supply operation permissions.
  Creator identity is derived from the verified principal's exact account/worker
  correlation, not from a user-provided person ID.
- Update uses the returned learningItemNumber in the loader row and requires
  exactly one template column each for `RestAction`, `learningItemNumber` and
  `effectiveOf`, plus exactly one registered `learningItemNumber`. Public
  attributes may omit the loader-internal `effectiveOf`; duplicate mappings block.
  `effectiveOf=RangeMode=UPDATE` is loader transport data, not a REST body field.
  Use the update transport assessment below: live template support and the
  maintained batch contract permit assessed preparation. Supplied owner evidence
  remains strictly validated; do not report inferred deployment verification.

`--owner-evidence` accepts a project-local JSON map of independently obtained
provider evidence, never user-authored approval/verified flags. Keys are
`<row_id>:read`, `<row_id>:create`, `<row_id>:update` for the existing foundation
collector's exact request-bound envelopes. A create-specific optional summary
assessment for the reused resolver uses `<row_id>:create_resolution` and that
resolver's original owner-evidence format. The CLI keeps invalid or stale evidence
blocking; it does not renew a supplied report after a successful unrelated read.

For update, `date_effective` in the foundation envelope is a loader-owner record
with the same binding/timestamps, provider `core.data-loader`, a nonempty source,
current registration/template `metadata_fingerprint`, mode `RangeMode=UPDATE`,
`date_type: EFFECTIVE_DATED`, and `payload_excluded: true`. The source must document
the inspected mapping. This is a task-local evidence contract, not a new Fusion
field or a caller assertion that bypasses the shared schema/operation checks.

## Preparation and handoff

Preparation selects exactly one eligible row from the retained multi-row
proposal, verifies its hash, ten-minute freshness and source fingerprint, then
repeats resolution. Parent/manager state, selected fields, metadata, principal,
creator and target must match. Missing evidence blocks before submission.

The task uses the existing core CSV-to-DAT serializer, shared preflight,
immutable archive and Task Hook preview. It compares exact archive bytes,
rechecks bound readiness without renewing its evidence, and adds a task-owned
final-artifact observation. It records `finalReadiness.execution_approval_ready`
only after those checks. That flag is an assessment, not approval; the result
always keeps `approval: null` and `write_eligible: false`.

Pass `official-community-preview.json`, the immutable archive and shared
preflight envelope to the existing `core.data-loader` workflow. That owner obtains
its single exact-artifact approval and submits once. Do not turn the local CLI
into a second executor or add a second parent approval. If core cannot consume
the resulting artifact, retain that provider blocker rather than switching routes.

After accepted submission, follow the existing Learning monitoring policy:
30-second checks, up to 30 minutes unless a shorter limit applies, interruptible
by the user. No background poller is introduced here. Use the executor's exact
row results to obtain parent ID and number for verification; do not identify a
newly created parent by title or by the latest load.

## Readback and results

Verification checks the same target/Run Book, exact parent ID/number, Active
Official subtype and every intended field. It separately reads active manager
roles. Create additionally requires the resolved creator's manager role; update
requires an active manager without inventing a new role.

`business_state_verified` means those reads match. It must be combined with the
executor's exact row/load outcome before reporting operation completion; the
verification helper deliberately reports `loader_outcome: not_assessed_here`.
Parent success with a missing/unreadable creator-manager result is `partial`.
A field mismatch is `failed_verification`. No create replay or manager repair is
performed automatically. Retain failed preparation directories for diagnostics;
use a new artifact directory after resolving the blocker.

Fingerprints detect observed changes during preparation but do not establish
atomic post-approval concurrency. Full OCM-AT-08 remains unverified. Featured-date
clear/null serialization and newer Official Redwood Summary behavior also remain
explicit target/owner gaps. Full OCM-AT-02 requires the later child delivery.

## Executor identity adapter

Use [the exact executor-result route](executor-results.md) and
`scripts/official_community_executor_results.py` with the retained receipt and
prepared preview before parent readback. A successful load with a missing key
is a backend capability blocker; never replay create to repair that result.

## Independent current-state inspection

`verify-current-state` uses the retained resolved proposal's exact requested title,
with the Official Community subtype filter, through the existing authorized read
adapter. Zero or multiple matches stop without selecting a candidate. One match
is read through its returned item link; compare intended fields and independently
check active manager access, including the expected creator person when retained.
No executor identity is inferred. Output explicitly carries
`load_correlation: unverified` and, if checks pass, `current_state_verified`.
This is not the `verify` executor-correlated workflow and never certifies which
load created the record. It performs no mutations or automatic corrections.

Use the same `--input`, `--row-id`, `--project-root` and new `--output` arguments
as `verify`, omitting `--parent-id` and `--parent-number`.

## effectiveOf transport validation evidence

ADE source reviewed 2026-10-06, under
`dataLoader/model/src/oracle/apps/hcm/common/dataLoader/`:
- `metaDataManager/common/MdmVo.java:14436–14441` creates an internal
  `effectiveOf` mapping with `includeInPayload(false)` for effective-dated REST
  resources. A public business-attribute row is not required.
- `MdmVo.java:14478–14505,14691–14711` derives the date type from mapped
  EffectiveStartDate/EffectiveEndDate or an `EffectiveDated` metadata override.
- `core/model/applicationModule/DataLoaderAMImpl.java:10961–10967` places the
  value at batch-part level, outside `payload`; lines 11032–11044 require the
  runtime business object's `EFFECTIVE_DATED` classification.

This source establishes transport semantics, not deployment identity or a
current registration's runtime date type. Historical registration-test public metadata currently
returns root `DateEffectivity=null` and omits effective-date public attributes;
the template contains EffectiveStartDate, EffectiveEndDate and effectiveOf.
Do not fabricate a core-owner evidence envelope from those column names alone.
This historical owner-only gate is superseded by the assessed preparation policy
below. Null public DateEffectivity remains unknown, never a verified runtime type.

## Automatic manager scope for Official Community updates

The task-local collector correlates the current verified OAuth subject through
exact SCIM user and worker lookups, then compares that person with the complete
active manager rows read from the exact parent. It emits a request-bound,
short-lived `learning-catalog.community-manager` observation, not a fabricated
HCM security audit. Existing object-access evidence is never replaced.

The catalog assessor consumes this observation only for Official Community
`update` with `ORA_WLF_MANAGE_CATALOG_LEARNING_COMMUNITY`. Active membership in
`ORA_CMNTY_MANAGER` is a conservative subset of the backend's non-withdrawn,
non-inactive manager rule. Explicit denials retain precedence. All-items scope
remains independent of manager membership. Child operations, topics and
categories do not inherit this new branch. CAP is not required by this branch.

ADE source reviewed 2026-10-06 under hcmLearn:
- `common/model/src/oracle/apps/hcm/learn/common/model/items/communities/view/LearnLearningCommunitiesVORowImpl.java:236` invokes enforceManageCommunity for PATCH validation.
- `items/communities/util/CommunitiesSecurityUtil.java`, canManageCommunity:
  MANAGE_ALL, or MANAGE plus current HcmSessionUtil user person manager match.
- `events/assignments/view/UserAccessVO.xml:256` maps ORA_MGR_ASSIGNMENT to ORA_CMNTY_MANAGER.
- `src/META-INF/jazn-data.xml:15214–15221` links the scoped manage permission set
  to ManageCatalogLearningCommunityByCommunityMgr invoke.

Functional access, date-effective mapping evidence, exact target/Run Book,
manager safety, immutable preview and approval remain separate required gates.
Browser edit availability never replaces current OAuth identity evidence.


## Update transport assessment

Official Community PATCH preparation follows the existing Learning template-first
Data Loader pattern. Use the current exact registration, generated template,
public key mapping, writable REST fields and PATCH capability through existing
shared readers. Require one learningItemNumber, RestAction and effectiveOf
column, one public learningItemNumber, and no duplicate public effectiveOf.
Omitted/null public DateEffectivity does not establish a negative capability;
a nonempty value other than EFFECTIVE_DATED remains a contract blocker.

The [maintained source contract](../../references/date-effective-loader-boundary.md)
establishes the intended batch-part semantics. The task records a request-bound
update_transport_assessment with status assessed, current metadata fingerprint,
and runtime_mapping_verified=false. It does not manufacture a core.data-loader
certificate, date_type or payload_excluded claim. Preview must disclose that
runtime mapping remains unverified until the approved load and exact readback.
The UI HAR supports REST update semantics only; it does not certify Data Loader.

Independently supplied date_effective owner evidence is optional. When supplied,
all existing provider, binding, freshness, fingerprint, UPDATE mode, date type
and payload-exclusion checks remain mandatory; invalid evidence cannot fall back
to assessed preparation. Identity, privileges, active managers, DFF, unchanged
state, immutable archive, exact approval and monitoring checks are unchanged.
Use sparse MERGE/PATCH with the resolved immutable number, changed business
fields and effectiveOf=RangeMode=UPDATE. Never replay the UI POST/upsert route.
