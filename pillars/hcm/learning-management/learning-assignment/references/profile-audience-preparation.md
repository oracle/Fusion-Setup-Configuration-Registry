# Audience and connected business preparation

For LAP-04/07/08, use [profile_audience.py](../scripts/profile_audience.py) after
selecting the exact create scope and its declared reference owners. This local
module adds no transport, discovery, privilege or execution approval route.

## Multiple Person rows

Resolve every Person through the existing Learning Audience owner, preserving
exact number/ID/work email and explicit selection for name ambiguity. Revalidate
the identity in the same scope. `build_individual_population` constructs one root
and all unique Person criteria, verifies current parent import-key metadata and
allowed fields, and omits generated criterion IDs. Core still captures and approves
the source. Do not split the requested profile or turn it into a file implicitly.

After a successful load, use `reconcile_individuals` on the retained initial people,
independent catalog identity, saved parent and fully paged criteria/record reads.
It verifies all supplied profile fields, exact Person criteria/parent links and
per-learner outcomes. Missing/unexpected/duplicate or pending records are not
complete success; partial errors remain nonzero. This verifies a snapshot, not
future Continuous processing, ESS success, ingestion or search. Never replay a
load to repair missing learners.

## Mixed definitions and secured population evidence

`definition` preserves each selected method and exact stable identity. FILE binds
the reviewed content digest and private expected Person IDs; analysis binds an
exact saved path. Never flatten a dynamic source into Person or FILE criteria.
Identical criteria return Recipient already added. Overlap is counted without
claiming duplicate learner assignments; conflict rules can exempt eligible people.

`evaluate` accepts only callbacks selected by an existing authorized owner preview
workflow, bound to environment, caller, selected learning ID and effective Evaluate
As. Owners must independently establish eligibility, permissions, complete
pagination and observation time. The helper compares their envelopes and aggregates
unique members; it cannot authenticate supplied flags or certify a callback.
Source availability is not an execution route. Missing selected providers return
AUDIENCE_PREVIEW_PROVIDER_REQUIRED. BI and dynamic population gaps remain blocked;
do not introduce exploratory calls or broaden person privileges.

For Person, use the current validated selected ID as its one-member set. FILE must
match the retained resolved roster. Strict requirements dynamic sources require secured pre-submit
evaluation; post-load server counts do not satisfy that requirement. The
[released native-hierarchy route](released-create-compatibility.md) instead keeps
Fusion expansion and mandatory complete readback with partial requirements disclosure.
Its helper prepares a fresh manager reference, never an evaluated population.
Other selected sources must be verified, and known zero eligible members blocks creation. Retain an empty prospective
cohort as draft only. Display count and evaluation time without persisting rosters.

Use `validate_evaluation` before proposal/capture with current context and the
active workflow's freshness bound. Reevaluate dynamic sources immediately before
execution. `compare_evaluations` requires revision for changed context, definition
or membership. Digests detect edits and do not authorize writes. For combinations
of Person/FILE/Directs/Org/User Groups, use the [mixed-audience adapter](mixed-audience-contract.md)
and retain all criteria in one profile. Ordinary hierarchy mixes use fresh scoped
source observations and partial requirements disclosure; strict mode retains secured
pre-submit evaluation. Existing groups use the [group contract](user-group-contract.md)
for exact name/number discovery, title/number/count display, complete current
processed membership and private-manager rights. Even a single group uses the
retained mixed context; it remains a native group criterion for Continuous.
Empty groups contribute no members; an empty overall audience blocks creation.
Missing groups route to Learning Audience / Manage User Groups without creation.
Existing Worker filtered lists use [their identity/access and native-expansion contract](worker-filtered-list-contract.md), including the retained mixed context for a single list. Existing analysis reports use [their catalog-selection, native-expansion and definition-check contract](analysis-report-qualification.md), including a retained mixed context for one report. Existing Learning filtered lists use [their distinct identity/access and native-expansion contract](learning-filtered-list-contract.md), also with a retained mixed context for one list.
Multiple Person criteria use their concrete native builder.

## Connected business review

Before reference preparation, retain the user's complete editable audience in
`assignment_intake.AudienceDraft` under the [guided intake contract](friendly-intake.md#retain-and-check-the-complete-audience).
Pass the completed, resolved draft as `audience_draft` to the review below. This
also applies to complete supplied source tables, whose rows must all remain
represented. Missing completion cannot become a Valid proposal. Keep the same
live object in `select_for_core(audience_drafts={profile_reference: draft}, current_context=...)`
with independently current target context so an audience edit or target change
cannot use an older review. Retain each original `resolution_request` with its
owner result; an edited reference cannot be rebound to an earlier request. A completion snapshot is private
business evidence, never load approval or durable project state.

[profile_preparation.py](../scripts/profile_preparation.py) `review_for_proposal`
combines default origins, scalar/date/applicability validation, selected scope,
independent catalog identity, current root schema and population evidence. Supply
only actual current observations from the routed workflow after identity/access
checks. Native criteria and evaluation definitions must agree. Unknown fields and
unmapped requests remain visible. The result is a private row for the versioned
proposal helper; unresolved values produce Needs input or Blocked.

For renewal/validity/prior-completion groups, supply current `configuration_choices`,
`profile_describe` and `validation_time_zone` with the structured models. The
[configuration adapter](profile-renewal-business-rules.md) prepares supported
settings, binds the source root and compares actual Core capture; without the
required evidence these mappings remain blocked. Exact scheduling,
prerequisite/initial status overrides and optional DFF children remain
explicit blockers when their owner adapters are missing. A Valid
business row may enter an exact independent subset for Core capture. Core still
performs current native/task validation and its single immutable approval. Neither
a digest nor a prior project artifact reconstructs that approval.


For a proposal containing several profiles, apply
[recipient-context batch planning](profile-batch-contract.md) before Core capture.
The same person on different profiles remains requested on every profile; the
server request-scoped duplicate set requires those repeated criterion keys in
separate loads. Keep every profile in the proposal and compare each exact Core
captured group. No recipient deduplication or audience-method conversion is selected.

Continuous Evaluate As selection now follows [its secured contract](profile-evaluate-as.md). Resolve before audience preparation; context strings alone do not attest selection eligibility.
