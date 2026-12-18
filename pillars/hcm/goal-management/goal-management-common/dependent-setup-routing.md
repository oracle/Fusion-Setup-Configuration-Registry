# Goal Management Dependent Setup Routing

## Boundary

Currency setup, Extensible Flexfield setup, and Key Flexfield setup are outside
Goal Management scope and are not Goal Management prerequisites. An explicit
request for that work must return `out_of_scope` for separate offering
classification; do not select a Goal Management task or create a setup route.

Goal Management may read a shared or cross-product dependency when the read is
required to validate a Goal Management object. Goal Management does not own a
create, update, delete, deployment, import, or setup-maintenance operation for
that dependency.

Classify every dependency request as exactly one of these operations:

| Classification | Owner and behavior |
| --- | --- |
| `dependency_read` | The Goal Management task may invoke the owning provider's read interface and use the result only for validation or identity resolution. |
| `dependency_mutation` | Create an independent child route to the owning provider. Preserve that provider's preview, approval, bulk, execution, and verification contract. |
| `goal_management_association` | The applicable Goal Management object task may associate an already resolved dependency with its own object when current metadata supports the association. |

A Goal Management task must never construct a dependency mutation payload,
register the dependency's mutation API as Goal Management-owned, reuse the
Goal Management object approval for the dependency, or replace an unavailable
provider with browser entry, direct REST, or a local loader route.

## Owning routes

| Dependency | Read route | Mutation owner |
| --- | --- | --- |
| Profile options and configured profile values | `core.fusion-api.apps-common.profile-options` | `core.fusion-api.apps-common.profile-options`; configured-value maintenance uses `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES` |
| Common, standard, generic, and set-enabled lookups | `core.fusion-api.apps-common.lookups` | `core.fusion-api.apps-common.lookups` |
| Value sets and supported child values | `core.fusion-api.apps-common.value-sets` | `core.fusion-api.apps-common.value-sets` |
| Descriptive Flexfields | `core.fusion-api.apps-common.descriptive-flexfields` | `core.fusion-api.apps-common.descriptive-flexfields` |
| Reference Data Sets | Owning Common setup read/export workflow | Owning Common task-level setup import workflow; return `PROVIDER_SKILL_UNAVAILABLE` when no executable provider exists |
| Approval Options | Exact-process read through `hcm.hcm-tool.approval-options` | `hcm.hcm-tool.approval-options` |
| Approval Rules | Owning read workflow | `hcm.hcm-tool.approval-rules` |
| Approval Task configuration | Owning task-configuration read workflow | `hcm.hcm-tool.approval-task` |
| Profile Management data migration | `hcm.hcm-tool.profile-management-data-load-migration-and-maintenance` | Same provider for a separately requested supported profile load; Goal Library and Goal Plan HDL remain with their owning tasks |
| Content Library setup | `hcm.hcm-tool.profile-management-content-library-configuration` | Same provider for content setup; existing Target Outcome reads and Goal Management associations retain their current owner |
| Alerts | `hcm.hcm-tool.alert-foundation` | Same provider after requested event/resource support is verified |
| Questionnaires | `hcm.hcm-tool.questionnaire` | Same provider for explicitly requested downstream feedback setup; do not infer a Goal Plan field or association |
| Notes and feedback visibility | `hcm.hcm-tool.person-notes-visibility` | Same provider for supported visibility setup; never infer worker access from a dependency reference |
| Offering, functional-area, and feature opt-ins | Shared FSM opt-in read | `shared.implementation-planning.fsm-set-optin` and its target-specific child skill |
| Eligibility Profiles | Complete paginated `eligibilityProfilesLOV` read and authoritative criteria verification | Canonical `BEN_MANAGE_ELIGIBILITY_PROFILES` provider |
| Business Unit scope on Performance or Development Library Goals | [Shared Library Goal scope resolution](library-goal-scope-resolution.md), using current `hcmBusinessUnitsLOV` through Core REST | Owning GHR setup skill; this exception grants no maintenance authority |
| Library Goal Department, Legal Employer, Job Family, Job, Position scopes and explicitly requested authenticated assignment context | [Shared reference reads](library-goal-reference-resolution.md), current metadata and Core GET transport | Owning GHR setup skill; read/association only |
| Other business-unit uses, legal employers, departments, jobs, and workers | Owning GHR read provider | Owning GHR setup skill |
| Performance Document Types | Owning Performance Management read provider | Owning Performance Management skill |
| Attachment entities, categories, and formats | `core.fusion-api.apps-common.attachments` | `core.fusion-api.apps-common.attachments` |
| Trees and hierarchy setup | `core.fusion-api.apps-common.trees` | The owning provider; the current advisory provider has no approved live mutation route |
| ESS scheduling | Declared Core ESS read/status provider | `core.fusion-api.ess-job-submitter` |

Approval Options and FSM feature choices are not automatic Goal Management
dependencies. Resolve them only when the source explicitly requests them or an
owning Goal Management rule declares them necessary.

All providers in this table are conditional. Read the current owner manifest
before a handoff and preserve its input, operation, approval and verification
contract. Manifest declarations identify available delegation routes, not an
unconditional setup sequence. Return verified dependency identities to the goal
task and recheck the task's local preconditions before resuming it.

Reference Data Sets currently route through the Goal Management
`manage-reference-data-sets` facade for catalog identity and provider discovery.
The facade does not supply an executable Common maintenance provider. If that
provider is unavailable, preserve `PROVIDER_SKILL_UNAVAILABLE`; never create a
replacement implementation inside Goal Management. An approved audit exemption
does not change this execution limitation.

## Association exceptions

The following are Goal Management mutations only after the referenced object
has been resolved through its owner:

- associate an existing Eligibility Profile with a Goal Plan;
- associate an existing Performance Document Type with a Goal Plan;
- associate an existing Library Goal with a Goal Plan;
- add an existing Target Outcome content item to a Library Goal;
- apply an existing Business Unit or other supported availability scope to a
  Library Goal; and
- add Goal or Goal Plan attachment business data when current Goal Management
  metadata advertises that child operation.

These operations do not authorize maintenance of the referenced dependency.

## Single and bulk maintenance

For one dependency change, use the owning provider's exact-current-state
preview, approval, one execution attempt, and fresh verification. For multiple
dependency changes, use only the owner's declared bulk or setup-import route.
Do not simulate bulk maintenance by looping over single-record mutations. If
the owner has no supported bulk route, return an unsupported or
`PROVIDER_SKILL_UNAVAILABLE` result with resume context.

## Registration ownership

Do not include dependency mutation endpoints in the Goal Management Data
Loader/APEX REST registration inventory. Only Goal Management-owned object and
association mutations belong to that inventory. Each dependency owner is
responsible for registering its own state-changing APIs.

## Approval dependency handoff

Classify approval requirements before creating dependency task rows:

- Approval enablement/bypass: `hcm.hcm-tool.approval-options` and its
  `bypass-approvals` child (`CUSTOM_BYPASS_APPROVALS`). The provider owns the
  exact `bypassApprovalsCases` registration and flag semantics.
- Conditions and approver routing: `hcm.hcm-tool.approval-rules` and its
  `configure-rules` child (`CUSTOM_CONFIGURE_RULES`). Inspect existing routing;
  request a change only when needed for the requested outcome.
- Task-level configuration: `hcm.hcm-tool.approval-task` and its
  `configure-task` child (`CUSTOM_CONFIGURE_TASK`), only when the requirement
  or the owning provider's findings require task-level configuration.

Pass the project/environment, requirement references, requested process and
behavior, permitted fallback, current evidence and resume context to each owner.
Provider identity checks remain authoritative; a prior process selection does
not override the owner's fresh ambiguity checks. Preserve each owner's declared
transport, preview, approval, verification and no-retry rules. These providers
are not substitute transports for one another. In particular, Configure task's
writeTaskConfiguration action cannot change a bypass setting on behalf of
Approval Options. Missing bypass registration remains an owner-specific finding.

Keep approval enablement, configured approver routing, task configuration and
runtime transaction verification as separate results. A request for enabled
approval with preferred line-manager routing and permitted autoapproval fallback
requires enablement plus routing assessment; disabling bypass alone does not
establish manual manager approval. Preserve that preference and fallback in the
handoff. Do not add a task-configuration mutation without a demonstrated need.
Map additional required tasks through the normal catalog and shared sequence
workflow, preserve existing approved order as provenance, and regenerate the
combined preview when scope changes. Never silently add tasks to an approved plan.
