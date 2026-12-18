# Assignment defaulting

For `update`, select [Data Loader profile edits](../references/data-loader-edit.md); for `cancel`, select [Data Loader profile cancellation](../references/data-loader-cancel.md). Both use the task-local `profile_edit_loader.evaluate` branch before the creation checks below. It evaluates current operation-specific lifecycle rules and exact Core-captured rows without calling or waiving the sibling create-only scope guard. Explicitly requested direct REST lifecycle operations retain their separate declared route and approval. Creation and other selected legacy operations retain their existing rules.

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| excludeEnrollmentFromHistory | N | Cancellation only, when omitted; disclose source-defined transcript handling | No |  |
| Create configuration | Explicit user value, then applicable selected-learning, tenant/business-rule, delivered default | Resolve after selecting Learning and Assignment Type. Use ../../scripts/profile_preparation.py review_with_item_defaults under ../../references/profile-item-defaults.md for item validity/renewals; retain origins and original user inputs. Tenant/business-rule observations require their own declared reader. No field-by-field confirmation for effective defaults | No | resolve_assignment_learning_defaults |
| processingFrequency | Validated source-backed Default on omission after normal user/resolved/tenant precedence | Continuous only; current Profiles Describe, writable Core field and fresh frequency LOV must accept ORA_WLF_ASSGN_PRO_FREQ_DEFAULT. Use ../../scripts/profile_processing.py and ../../references/profile-processing-frequency.md; retain origin. Missing/invalid evidence blocks; do not assume a numeric cadence behind Default | No | resolve_assignment_configuration_choices |
| runAsPersonId (Evaluate As) | Verified logged-in person when omitted, after secured Choose Run As eligibility validation | Continuous only; follow ../../references/profile-evaluate-as.md and resolve_assignment_evaluate_as before obtaining audience evidence in the effective evaluator context. Explicit references require the same eligibility validation; retain origin and fresh observation. Once/Events have no control; preserve incompatible explicit input for correction | No | resolve_assignment_evaluate_as |
| Start Date | Current date in the user product date context, unless explicitly supplied or configured | Keep date-only semantics; show the date in the proposal | No |  |
| Business identity and audience | No default | Require user Assignment Name, resolved Learning and eligible audience. Never generate a name, choose a person/group or invent an annual calendar anchor | No |  |

Present applicable defaulted business values together for each named profile's
acceptance. Explicit confirmation of the values and named profiles is required
before sharing them across profiles, even when independently observed defaults
are identical. Preserve default source origins and per-profile overrides under
[the intake contract](../../references/friendly-intake.md#per-profile-answers-and-explicitly-shared-values).
This input confirmation does not replace or duplicate Core's execution approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LAP.APPLY_DEFAULTS | decision | 4 | apply_default | passed->LAP.ENFORCE_DESIGN;blocked->LAP.RETURN_ISSUES | LAP.RESOLVE_REFERENCES | stop | Selected task request; apply only the documented operation and conditional rules |
