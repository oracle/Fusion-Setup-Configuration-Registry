# CAP security prerequisites before approval

This is a mandatory pillar orchestration step for create, update and contributor
management. It summarizes evidence; it adds no grant API, authentication method,
role assignment, execution route or shared approval gate. Existing operation
validators and the selected shared workflow remain authoritative.

## Sequence

1. Resolve the project environment, selected operation and declared execution
   route. Establish the acting identity through that route's supported identity
   evidence. Use a pseudonymous principal reference in durable records. An
   environment name, token-cache presence or supplied display name is not proof
   of the authenticated identity. If identity cannot be established, report it
   as unverified and follow the route's identity requirements; never invent a
   probe or bypass a missing required identity check.
2. Build the applicable check set below before collecting evidence. For multiple
   existing CAPs, assess each exact CAP scope; a passing subset is not closure.
   Select contributor checks only when that stage is requested, so optional
   contributors do not become a prerequisite for root creation.
3. Review current evidence and known denials. Use only checks selected by the
   active workflow. Bind evidence to environment, principal, exact operation,
   scope and observation time. Reassess on identity, target, operation or scope
   changes, expired evidence, or a subsequent denial. Use the selected contract's
   freshness bound; where none is specified, use one hour for this report.
4. Present the report before the exact change preview/approval, including every
   unresolved item and its next action. Apply the decision rules below. Do not
   silently omit a check because no verifier exists.
5. Carry the existing operation-specific privilege assessment and evidence into
   preparation unchanged. The report cannot manufacture `status: verified`,
   `grantsVerified: true`, readiness or approval. Complete the declared shared
   preflight before presenting its executable preview.
6. Execute only the approved operation through its declared route. Verify the
   result through the selected completion workflow. Follow
   [verified creation follow-up](verified-creation-follow-up.md) immediately in
   the next authorized verified-completion response. Reassess the contributor
   stage separately; root approval and root success do not authorize or certify it.

## Required check set

| Check | Applicability and evidence boundary |
|---|---|
| Acting identity and target | Every operation; distinguish established identity from caller attribution. |
| CAP functional permission | Requested create/update/contributor action. The source contract identifies `WLF_MANAGE_CATALOG_ADMINISTRATION_PROFILE_PRIV`; source mapping is not a current grant. Confirm applicability through the selected operation contract. |
| Existing CAP data access | Each existing CAP being managed. Assess its applicable membership/data-scope or separately authorized override, together with functional permission. For root creation show Not applicable: the CAP does not exist yet. Everyone visibility, list/read access and creator identity do not establish management rights. |
| Person selection | Direct-person contributor lookup/add stage only, using the declared person-selection route. Source checks `WLF_CHOOSE_LEARNER_PUBLIC_PERSON_DATA` on `PER_PERSONS`; lookup access does not establish contributor-save rights. Removal needs its own criterion identity and removal assessment, not a new-person search prerequisite. Other contributor methods follow their own qualified source contracts. |
| Template/metadata read | Loader routes require current shared template/metadata checks. REST updates require their own current operation metadata, not a loader template. |
| UCM upload | Loader route only; distinct from business REST permission. |
| Load initiation | Loader route only; distinct from upload and metadata access. |
| Status/readback | Status and exact object readback required by the selected route. A REST update has no loader-job status prerequisite. |

Contributor functional permissions and effective content access are separate
follow-through checks for each intended contributor, not prerequisites that force
a roster before root creation. After adding contributors, report membership
verification separately from effective management access. Use the actual persona
and [persona access assessment](security-access.md) for supported access evidence;
never relabel the implementer's identity. Membership alone, role names alone,
or successful CAP creation cannot close those checks. Do not require a new data
role universally: qualify the supported assignable role and scope for the target.

## Status and decision rules

- **Verified:** current supported evidence establishes this particular check for
  the exact identity, operation and scope. Explain what it proves. Successful
  metadata GET verifies that read only; an aggregate privilege assessment does
  not verify every operation. The report attributes evidence, not independent
  execution by the pillar.
- **Denied:** an applicable known authorization denial. Stop the affected action
  before approval/submission, preserve the denial and provide an administrator
  handoff. Approval cannot override it. A stale denial is not silently cleared:
  require supported reassessment after remediation. Transport errors, an empty
  collection or ambiguous not-found results are not authorization denials.
- **Unverified:** absent, stale, mismatched or insufficient evidence; role names,
  permission hints and inferred membership are insufficient for effective access.
  Explain the missing evidence and the supported next step. Do not call it passed.
- **Not applicable:** determined by the operation/route, with an explicit reason;
  never use this status to hide missing evidence for an applicable check.

Unverified does not introduce a universal new hard gate. Preserve each selected
contract's policy: root loader creation and supported basic updates may proceed
with their existing attributed assessment, no known denial, successful required
preflight and exact approval, retaining the unverified-grant warning. Missing
required assessment, identity, baseline or other readiness evidence still blocks.
Do not extend this assessed exception to another route or contributor operation
whose contract does not permit it. No existing refusal becomes executable here.

When blocked, identify the missing prerequisite, affected operation and scope,
sanitized evidence reference and supported next action. A security administrator
owns qualified role/scope assignment and propagation; no automatic grants or broad
administrator-role recommendation. Missing verification capability is a workflow
gap, not a reason to use direct REST, browser access or permission-probe writes.

## Report contract and presentation

Produce `security_prerequisite_report` as structured data and a short user-facing
table: prerequisite, status, evidence/limitation, next action. Show the environment,
principal alias, operation, route and CAP scope above it. Keep permission codes
in supporting evidence unless needed to explain a denial or administrator handoff.

Required report fields:

- `environment`: configured name and HTTPS origin; `principal_ref`: pseudonymous
  identity reference or null; `operation`, `route`, `scope_refs`, `assessed_at`.
- `checks`: one entry per applicable check/scope and explicit Not applicable
  entries for excluded categories. Each entry has `check_id`, `scope_ref`,
  `status` (`verified`, `denied`, `unverified`, `not_applicable`), `reason`,
  `evidence_refs`, `observed_at` (null if unavailable), and `next_action`.
- `decision`: `blocked` or `continue_under_selected_contract`; `contract_ref`;
  `unverified_checks`; `blockers`; `limitations`; `write_authorized: false`.

`continue_under_selected_contract` is not overall security verification and not
authorization to write. Where assessment is permitted, explicitly say:
“Write permissions remain unverified. The selected workflow permits an attributed
assessment; Fusion will enforce authorization during the approved operation.”
An entirely verified report still requires exact approval and all other gates.

Keep raw identity, grants, person responses and security payloads in approved
private transient storage. Persist only sanitized statuses/counts, pseudonymous
references, limitations and evidence references in the selected project artifact;
register the artifact, record the run and token usage under existing workspace
rules. Never store tokens, full rosters or raw security responses in the project.
This report is orchestration evidence, not a new shared loader input or certificate.

## Optional contributor-security assignment

The [security provisioning](security-provisioning.md) branch is separately selected.
Its contributor-account assessment does not become a prerequisite of root-only
CAP creation. Keep this report's acting-identity, person-selection and selected
loader/REST checks separate from the contributor's effective Learning duty.
The local security plan consumes attributed evidence, never changes this report's
readiness/approval policy and never automatically elevates the acting account.
