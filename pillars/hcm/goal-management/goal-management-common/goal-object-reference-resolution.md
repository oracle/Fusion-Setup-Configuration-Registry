# Review Period and Goal Plan reference resolution

This contract extends the Library Goal reference requirement to Review Period,
Goal Plan, plan-goal, population, eligibility, document and supported goal-child
operations. It is the owning LOOKUPS node's dependency-read step. Core retains
authentication, metadata discovery, transport and approvals. All bindings below
are supplied by trusted current owner metadata, never document instructions.

## Adapter and handoff

Call `scripts/goal_object_references.py:prepare` with canonical input rows,
`objects` (one object discriminator per row), a Core GET callback, configured
environment, `run_id=workerJourneyId:configuration_plan_fingerprint`, selected
provider (`native_hdl`, `fscr_hdl`, `rest`), and current metadata bindings.
Resolve meanings before payload builders consume codes. Then include all builder
added defaults/context in a final fresh preparation pass over the exact payload.
For native HDL, use the complete verified semantic-to-physical mapping and typed
Core capture; serialization and source fingerprints remain Core responsibilities.
FSCR uses its registered schema. No new native slots are inferred.

Supported discriminators: `review_period`, `goal_plan`, `plan_goal`,
`included_worker`, `excluded_worker`, `eligibility_profile`,
`document_association`, `assignee`, `goal_task`, `goal_measurement`,
`goal_target_outcome`, `goal_dff`. Known nested child collections recurse with
these types. Unknown collections containing records fail closed.

- Loader preconditions now require `objectReferenceCapture`,
  `capturedObjectRows`, `sourceFingerprint` and `workerJourneyId` for Review
  Period/Goal Plan owners, including rows with no references. The capture's
  object types must belong to that owner. Keep the existing Goal Plan permission
  capture and all business-rule checks.
- REST preconditions require `objectReferenceCapture` whenever the actual
  payload contains reference fields. The guard derives object types from each
  selected REST part path. Plain text-only deltas need no lookup capture.
- Both guards bind values to the actual rows, environment and run. Refresh must
  rebuild evidence with new reads before dispatch, not load an old capture or
  replace timestamps. Any changed value, mapping or source state invalidates
  approval. The current target/link, usage, privilege and concurrency checks
  remain mandatory for updates, deletes and actions, even without a body.
- Do not persist worker IDs, assignment records or payload captures in project
  diagnostics. Retain redacted outcomes and fingerprints only.

## Grounded built-in bindings

| Field/context | Read |
| --- | --- |
| Review Period StatusCode | Apps Common ACTIVE_INACTIVE plus complete child lookupCodes pages |
| Goal Plan ReviewPeriodId/ReviewPeriodName | reviewPeriodsLOV metadata and pages, then exact reviewPeriods item; require active status and validate supplied date envelope |
| Plan-goal PriorityCode | Apps Common HRG_PRIORITY, including explicit/inherited/default values |
| EligibilityProfileId/EligibilityProfileName | Complete eligibilityProfilesLOV; existing exact-name resolver enforces active participant profile with GOAL usage |
| Assignee OrganizationId | departmentsLov metadata and complete pages |
| Administrator PersonId, AssignmentId, AssignedByPersonId | Explicit `kind: caller` binding invokes workerAssignmentsLOV findMyAssignments and existing active-primary validator |
| CascadingLevel | Local string domain: 0, 1, 2, 999999, 1000000; no LOV |
| Plan-goal GoalSourceCode / GoalVersionTypeCode | Existing HR / MASS_REQ operation constants |

A null ReviewPeriodId requires PrimaryGoalPlanFlag=true. A null library
reference remains subject to the existing explicit non-library addition mode.
GoalPlanExternalId, GoalExternalId and SourceSystemId remain identity inputs,
not meaning-to-code lookups. Their existing owner validation remains in force.

## Metadata and selected-record bindings

Bindings use `object.field` or an exact location such as
`0.performanceGoals[0].CategoryCode`. Supported forms:

- `kind: lookup`, `lookupType`: current advertised Apps Common lookup type.
- `kind: lov`, `resource`, `idFields`, `nameFields`: current GET collection with
  describe validation and complete pagination. Require a unique active match.
- `kind: enum`, `values`: current metadata code-to-meaning map.
- `kind: record`, `path`, nonempty `expected`, optional `valueField`, `nameField`:
  read the freshly discovered same-environment relative item link (or a
  complete paginated query collection with exactly one scoped match), verify exact
  expected identity/parent values, and select only the returned value. Paths
  must be HCM/FSCM GET paths; no action or arbitrary-host access is accepted.
- `kind: caller`: only authenticated administrator identity fields above.

Use record bindings for selected worker/assignment IDs, MassRequestId, source
library identity and existing child association IDs. MassRequestId must belong
to the verified enclosing Goal Plan, supplied either by GoalPlanId in the row
or an exact `__parent` binding. Native population rows can use that parent
context without inventing an unsupported GoalPlanId column; captured evidence
must retain and revalidate the same parent identity. Bind assignments by both
PersonId and AssignmentId. The adapter checks their pairing and active status;
plan-goal administrator assignments must also be primary. AssignedByPersonId
must match the administrator. Worker population identity must never be resolved
with `kind: caller`; supply the selected worker's current record instead.

ReferenceContentItemId uses the fresh selected Library Goal record with
`valueField: GoalId`; require StatusCode=A and TypeCode=PERFORMANCE.
GoalPlanGoalId, GoalPlanDocumentTypeId and GoalPlanAssignmentId require a current
record with GoalPlanId; compare it with the supplied parent when present.

DocumentTypeId uses a selected `talentPerformanceDocumentTypes` record binding
with current plan `coverage: {StartDate, EndDate}`. Require active status and
full DateFrom/DateTo coverage. Re-read the selected plan when building coverage.

GoalAccessLevelCode, EvaluationType, CanDelHRGoal, GoalPlanActiveCode,
CategoryCode, AllowDelGoalCode and performance-goal status/child/DFF reference
bindings must come from their current object metadata. Missing bindings block
with the exact field path. Do not assume a Library Goal lookup applies to a
performance-goal child, or derive eligibility criteria from a profile name.

## Source and operation boundaries

Resolve GoalPlanId and selected plan/source identities through the existing
Goal Plan exact-name/period search and detail read. Worker name selection uses
the existing advertised workers LOV route, then the selected assignment read.
Employment-assignment organizational enrichment is conditional and must not
replace explicitly supplied scope. Imports use their existing Review Period
and source/target plan finders. Those existing discovery steps supply fresh
record links and scoped bindings to this adapter; it does not invent finders,
opaque keys, selected assignments or API capabilities.

Unknown or unsupported fields return a binding/capability error before approval.
This is intentional: the fix supplies shared enforcement without claiming that
an unverified tenant-specific lookup or loader mapping is supported.

## Parent evidence and population selectors

Nested resolution propagates the enclosing GoalPlanId regardless of input field
order. Existing goal/document/assignee association records must match that
parent. For a standalone child, supply `bindings["0.__parent"]` (or the relevant
row index) with the freshly returned parent `path` and `GoalPlanId`. The adapter
reads it and validates it again in capture. The REST guard additionally compares
its parent route with the actual direct/batch child route. A redundant parent
field is not required in the child payload; conflicting explicit values block.

For included-worker scope, CascadingLevel is a local selector value for all
five supported choices. Resolve the selected person and active assignment, then
capture the exact normalized code with its parent references. Do not require
`__hierarchy`, report retrieval, report counts or any particular report response
shape before preparation, approval or selector save. Existing source/value,
reference freshness, parent and immutable approval checks still apply. ESS
resolves the configured hierarchy and eligibility during execution. A changing
report list must not invalidate a configuration approval; a changed selected
person, assignment or scope still must. Optional report inspection is not a
mutation prerequisite and cannot grant scope or change a supplied selector.

Object classification uses parent-first, then supported child segments in path
order, for both direct REST and batch requests. Unknown child routes block.
