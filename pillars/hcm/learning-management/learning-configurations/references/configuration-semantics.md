# Configuration semantics and dependent values

Use these rules with the selected environment's Describe, registered loader
mapping and current values. They describe intended behavior, not proof of a
particular deployment. The field catalogs retain the supplied Describe's wire
representation; do not rewrite it from a prose design example.

## Resource, authorization and update boundary

The resource represents one global configuration with flat attribute families.
Resolve its identity and self link through the current service metadata. Never
hardcode a singleton key or construct a collection PATCH URL from an example.
GET is side-effect free and can return virtual defaults for absent stored
properties; a returned value is not evidence that a property row exists. Do not
create missing configuration records or persist every returned default.

The setup privilege is `WLF_MANAGE_LEARNING_SETUP_PRIV`. The shared workflow
checks the equivalent effective `learningConfigurations` update permission
through Learning’s current-user authorization evaluator; this verifies runtime
access without assuming a particular named role assignment. Verify its effective
availability to the signed-in principal and the intended operation through Core
REST-backed access checks; a role label or successful GET is not update authorization.
Data Loader authorization and the registered update mapping remain separate.

Only supplied changed fields belong in the update. The API design validates the
affected setup areas and commits one PATCH atomically. This does not establish
transactional rollback across loader rows or multiple submissions. A combined
defaults/processing request needs both task validations before one coordinated
sparse update; do not run competing snapshots of the shared record.

## Dependent values and readback

Evaluate only touched setting groups using baseline plus requested delta. Show
expected server-managed clearing and normalization in the load preview. Confirm
those behaviors on the selected target and verify all affected dependent values
after loading, even when the server changes a field omitted from the payload.
Do not add guessed null markers or silently modify another business choice.
If target behavior is unresolved, block that group with the concrete contract gap.

| Changed group | Effective requirements and expected server behavior |
|---|---|
| Learner or manager request activation | Auto-activation is required when that flow's initial status is ORA_ASSN_REC_REQUESTED; outside that status the server clears the dependent activation value. Keep the two flows independent. |
| Enrollment questionnaire | Enabled requires an eligible questionnaire; disabling clears its reference. Resolve by exact name/code through its owner, not by copying a sample ID. |
| Manager completion | Completion approval cannot remain enabled when manager completion is disabled. Preview the coupled choice; do not repair unrelated stored settings. |
| Learner prerequisites | Withdrawal days require prerequisite enablement and, when supplied, a whole number at least 1. Follow its current wire metadata for the enablement value. |
| Manager prerequisites | catalogManagerPrerequisiteEvaluationType is server-owned and non-updatable; reject changed values and omit it from editable templates. A supplied withdrawal interval must be a whole number at least 1. |
| VILT completion | Enabling requires a valid percentage and applicable provider readiness; decimals such as 80.4 are supported. Disabling clears the percentage. The class-override choice remains separate. |
| Learner hierarchy | Enabling requires hierarchy type and the matching department or organization tree version. Switching type clears the other reference; disabling clears both. Verify current target behavior. |
| Learner defaults | Only a confirmed learner-management save requires an effective learnerAssignAs value; an unrelated community-rule change does not. Preserve an existing valid value; resolve only if missing or changed, without adding unrelated fields to the delta. |
| Run-as configuration | Enabling requires a uniquely resolved active worker and execution privileges. Disabling clears the person reference and forces override permission to N. Disabling must not require selecting a replacement person. |
| Configure Evaluation | Excluded from templates and updates, including older workbook submissions. |

For manager and community course expiration rules, only ORA_EXEMPT_LEARNING and
ORA_RETAKE_LEARNING are supported even if the lookup contains additional codes.
Retake pairs with ORA_FORCE_RETAKE_EXP_COMPL_DD; exempt pairs with
ORA_ALLOW_LEARNER_CLAIM_COMPL. Preview expected canonicalization and verify the
result. Course-conflict display mappings and the path legacy-code distinction
are documented in [workbook intake](template-workflow.md); restrict choices to
the configuration field contract, not every member of the lookup. Path-conflict choices are
SKIP_CREATING_NEW_ASSIGNMENT and ASSIGN_NEW_AND_AUTO_COMPLETE, with live code and
field support still required.

## Conversations and server processing

Conversation flags use enabled YES_NO codes, not JSON booleans; omitted flags
remain unchanged and explicit null is rejected. A virtual default is not a reason
to add an unrequested flag. Keep before-enrollment catalog audiences separate
from offering/path enrollees and self-service community members/managers.
For an explicit request to enable community conversations with no audience
qualification, preview both members and managers as the proposed audience; this
business-intent default does not apply to a missing or blank spreadsheet field.

An effective conversation-setting change initiates reconciliation on the server;
a no-op does not. Disclose this side effect in the same Data Loader preview.
Do not submit a duplicate ESS job from the skill. Configuration readback alone
does not certify downstream reconciliation completion; use only an available
declared process-status contract, otherwise report that outcome as unverified.

## Compatibility and unresolved contracts

Apply [availability and intake](availability-and-intake.md): only Configure
Evaluation properties are excluded from updates and omitted from templates.
The server-owned manager prerequisite evaluation type is also omitted and
rejected on change. All remaining cataloged API properties are offered for editing, including compatibility,
payment/refund, VILT, artwork references, recommendation processing and index
settings. This does not add a new file-upload/library operation or claim that
all fields have dedicated Redwood controls. Preserve task ownership and live
wire types, lookups, references and dependent-value validation. Never mutate
existing learning items as a side effect of changing their defaults.

## Data handling

Runtime operation needs only the packaged rules and declared Core/provider
contracts. Do not add internal source URLs, page identifiers, issue links,
connector names, document exports or raw source/response payloads to this package.
Keep response evidence in memory for the active validation only; recollect after
restart, expiry or target change. Persist only sanitized audit outcomes and the
receipt identifiers required by the workflow, never a reusable response cache.

Learning-index concurrency (`processingLearningIndexMaximumConcurrentProcesses`)
accepts whole numbers from 1 through 20 and is serialized as a decimal string.
Do not apply that upper bound to other processing families.
