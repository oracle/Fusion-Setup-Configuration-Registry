# Administrator catalog assignment creation

For audience verification, apply [released creation and requirements compliance](released-create-compatibility.md).
Ordinary single or mixed manager-hierarchy creates retain Fusion expansion and complete
post-load reconciliation; advance eligible counts are unverified and requirements audience
compliance is partial. Strict or explicitly requested pre-submit verification
still requires its qualified reader. All other checks and target holds remain.

Collect missing choices through [guided assignment intake](friendly-intake.md):
present current readable lookup meanings, preserve supplied answers and ask only
applicable follow-ups. That bounded discovery phase does not replace the matrix,
current checks or Core capture and approval below.

## Supported matrix

Administrator-created profiles (`ORA_EVT_SUBT_ADMIN`, specialist security context)
support required (`ORA_REQUIRE_ASSIGNMENT`) and voluntary (`ORA_JOIN_ASSIGNMENT`)
assignments, processed Once (`ORA_WLF_ASSGN_PRULE_ONE_TIME`) or continuously
(`ORA_WLF_ASSGN_PRULE_AUTOMATIC`). Catalog families are courses, learning paths
(specializations) and self-paced learning. Events additionally support Required/Voluntary
with Once processing only under the [Event contract](event-create-contract.md);
Required Events need a specific due date. The full cross-product below applies
to the other three families. The released audience shapes are one or more
Person, person-file, Direct reports (`ORA_DEST_DIRECT`) or full
organization hierarchy (`ORA_DEST_ORG`) or existing User Group (`ORA_LEARNING_ORGANIZATION`) criteria, including combinations in one
profile under the [mixed-audience contract](mixed-audience-contract.md). Empty/root-only ordinary profiles are blocked. Every cross-product of those assignment types, processing
rules and catalog families uses the same normal Core validation and preview
approval flow. A scope waiver is not required.

Manager-created assignments and self-enrollment remain outside execution scope.
Existing Worker assignment filtered lists use [their connected contract](worker-filtered-list-contract.md). Existing analysis reports use [their connected contract](analysis-report-qualification.md). Existing Learning filtered lists use [their connected contract](learning-filtered-list-contract.md). Inline lists,
external/noncatalog learning and lifecycle mutations retain their own blockers.
No request may silently change actor, audience, item family or processing rule.
Existing groups use the [user-group contract](user-group-contract.md) for exact
name/number resolution, count display, nonempty checks and retained group criteria.
Missing groups route to their owner; this workflow never creates them.
Continuous audience reevaluation is distinct from renewal/reassignment rules;
this change does not qualify a new renewal policy, processing action or ESS job.

## Exact catalog identity before capture

After the local scope check, use the declared `resolve_assignment_learning_item`
resolver through Core REST. Select the catalog family explicitly; clarify only
ambiguous descriptions. Reuse the catalog owner's **read-only identity** contract:

- Courses: [Course reference reads](../../learning-catalog/manage-courses/ora-resource/ora_reference_lookups.md).
- Learning paths: [resolve_learning_path_identity](../../learning-catalog/manage-learning-paths/ora-resource/ora_reference_lookups.md).
- Self-paced learning: [resolve_self_paced_identity](../../learning-catalog/manage-self-paced-learning/ora-resource/ora_reference_lookups.md).
- Events: [resolve_event_identity](../../learning-catalog/manage-events/ora-resource/ora_reference_lookups.md), with the [Event-specific restrictions](event-create-contract.md). For a title-only request, first use the assignment-owned [Event title lookup](event-title-lookup.md); its fresh exact finder/item reread supplies the owner identity.

Resolve one literal number/ID match, follow its same-origin item link, and check
current publication, effective dates, availability and specialist access. A title
or search-index hit is discovery evidence only. Do not create/publish an item,
change catalog access, or substitute a course when an item is ineligible. Keep
current item and learner identities in memory, bound to target/principal.

Run `assignment_policy.validate_catalog_item(profile, resolved_item, family=...)`
on the independent owner-resource result. Preserve ID and number. The assignment
model recognizes `ORA_COURSE`, `ORA_SPECIALIZATION` and `ORA_ELEARNING` for these
families. Public self-paced parent types are format-specific (for example
`ORA_ONLINE_COURSE`, `ORA_DOCUMENT`, `ORA_PRESENTATION`, `ORA_ARTICLE`, `ORA_SS_VIDEO`); they are not profile-type
aliases. `ORA_SELF_PACED` is an index discriminator. Never copy an index or content
type into a profile. Prefer `learningItemId`/`learningItemNumber` and omit
`learningItemType` when current metadata makes it read-only or derives it. Only
send a profile family code when current loader/Describe permits it and its exact
mapping is confirmed; do not turn metadata disagreement into an override. Verify
the current category-filtered ORA_WLF_ELEARNING_TYPE lookup through the SPL owner
for the selected public parent format; its local choices snapshot is supporting
evidence only. A self-paced Learning Event format is not a scheduled event owner
resource or ORA_EVENT category.

## Dates, withdrawal and processing

Capture effective Assign As and start date with their user/default origins; preserve an optional end date and
verify target date ranges. Required profiles need an initial due-date rule:
`ORA_SPECIFIC_DATE` plus `assignmentDueDate`, or `ORA_RELATIVE_DATE` plus a positive
integer `assignmentDueIn` and current advertised `assignmentDueInUnits`. Do not
mix the groups or infer a due date. For required Continuous creation also capture
the subsequent-run rule (`ongoingDueDateType` and either
`ongoingAssignmentDueDate` or `ongoingDueIn`/`ongoingDueInUnits`). Voluntary due
rules are inapplicable. Reconcile explicit incompatible input; remove stale inherited due values before capture. Verify current
advertised date-mode/unit LOVs and enabled/effective values; old design samples
contain superseded names and are not payload templates. Native HDL historical
date rules do not apply to profile creation.

Continuous creation requires effective `withdrawOnProcessing=Y` or `N`; an authorized current default is sufficient and must be disclosed with its origin.
Explain that Y requests withdrawal for people who cease matching the audience;
N preserves their assignments. For Continuous use [frequency preparation](profile-processing-frequency.md)
with fresh current choices, explicit input or validated delivered Default, exact
Core capture and saved-frequency readback. Evaluate As follows its [secured selection, capture and readback](profile-evaluate-as.md) contract.
Review end-date behavior if supplied or required by target metadata. Use verified current effective defaults for omitted choices; do not fabricate
these choices, translate external processing codes to Y/N, or launch a scheduler.
The current `processingRuleVA` advertised lookup is shared by both assignment
types; require complete unique external Once/Continuous codes through the
existing Describe validator. A future-dated profile can remain pending before
its first processing; accepted creation does not prove generated assignments.

## Capture, approval and observed outcome

Run `validate_execution_scope`, `validate_profile`, catalog identity validation
and each audience rule on Core-captured fields, then `validate_load_readiness`
on the actual ready plan and ordered unwaived rule results. A clean local check
neither attests capture/privileges nor authorizes a load. Preserve Core's immutable
preview and its single contextual approval. Reuse native hierarchy parent keys
and omit generated criterion IDs; keep the person-file attachment linkage intact.

For mixed profiles, use `CapturedMixedAudience` for composition, exact full Core
capture and combined native-union readback as specified in the mixed-audience
contract. Do not reuse a single-criterion reconciler or add overlapping counts.

For single-hierarchy readback, pass the explicitly selected `criteria_type` and catalog
`item_family` to `direct_reports.reconcile`. Check all supplied profile fields,
the independent item ID/number/type, exact root criterion, complete server count
and unique generated learner records of the **requested assignment type**.
Required Active/Created records must expose valid calculated due dates; a supplied
specific initial due date must match. Relative due calculation and eligibility
remain current server-rule checks, not guessed calendar arithmetic. Report every
pending/error/duplicate/invalid outcome; partial success remains nonzero.

For a captured person-file, retain the initial expected learner set and use its
existing type-parameterized reconciliation. Check required calculated due dates
in the complete readback as above. For an individual, use the same independent
item identity, requested type, due rules and exact person criterion checks.

Continuous readback verifies only the observed initial processing snapshot.
Retain `future_processing_verified=false`; it does not prove subsequent audience
joins/leaves, future withdrawal, scheduling, job success, ingestion or search.
Do not compare a later evolving hierarchy to an invented fixed roster or replay
a create to repair pending records. The existing receipt/job/batch correlation,
monitoring, approval and timeout rules remain authoritative.

## Evidence level

This broader matrix is supported by current Oracle documentation, source review
and synthetic cross-product regressions. Prior live acceptance covers voluntary
course scenarios (individual/Continuous, file/Once, Direct reports/Once and
Org/Once). It does not constitute live acceptance of every new matrix cell.
Fresh target metadata, access, policy, capture, approval and complete business
readback are required on each use. See [source provenance](sources.md).
