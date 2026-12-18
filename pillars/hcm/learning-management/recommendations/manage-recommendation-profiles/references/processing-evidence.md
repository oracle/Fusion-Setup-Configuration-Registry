# Processing and outcome evidence

## Separate diagnostic scope

Use this assessment for explicitly requested detailed processing, exclusion or
delivery-attribution diagnostics. Routine profile creation follows the
[common execution flow](../SKILL.md#common-execution-and-completion), including
normal reconciliation waits and supported Core status/error and REST reads.
The stricter `accessCheck`, `creationTrace` and behavioral assertions below apply
to those diagnostic claims only. Missing that evidence does not by itself block
common-flow completion, and an unverified diagnostic result must not be relabeled
as verified. Actual required processing failures and REST readback gaps remain
part of the common flow.

The customer execution gate remains unchanged. This contract only evaluates
supplied evidence locally. Core owns live reads, authentication, job observation
and provenance capture under a separately selected execution route.

Run `scripts/recommendation_processing.py --input <private.json> --dry-run` to
assess the evidence. It cannot load profiles, invoke services, approve actions or
retry a job. A zero exit code means that the supplied cases satisfy this evidence
contract; it is not a customer release or end-to-end approval.

Normal verification stays on supported Core REST reads. Missing exact IDs,
unsupported outcome projections, zeros and failed jobs do not select browser or
log recovery. Preserve the observed failure/gap and mark unsupported recipient
visibility unverified. A generic request to confirm recipient visibility is not
an explicit deeper-diagnostics request. Select UI/log capture only under the
[explicit diagnostic gate](existing-job-log-capture.md#explicit-diagnostic-selection-gate).
This offline assessor never enables those routes or treats supplied logs as
permission to acquire more evidence.

## Processing input

Supply `expected.environmentHost`, `profileId`, `rootRequestId` and the explicit
`requestIds` inspected. Each `jobs` entry contains `observedAt` and the unchanged
Core ESS `result` envelope (`execution_result`, `audit_summary`, `diagnostics`).
Bind the profile to its process separately through exact readback and retained
log lineage. Listing request IDs does not establish the complete child tree.

The evaluator compares environment and request identities, raw and normalized
state/cause, completion, diagnostics and Core's summary. A failed child is retained
even when the parent succeeded. Warning, pending, timeout, missing/unknown status
and conflicting evidence remain incomplete. Partial successes and errors are
preserved. Recheck existing requests before proposing any new operation; no
automatic retry is enabled. Successful processing never proves delivery.

An explicit `SUCCEEDED` state can establish scoped process success even when
Fusion omits `cause` and `completedTime`. The assessor reconciles one known Core
false failure only: raw and summarized state/cause agree; both Core success flags
are false; both terminal flags are true; cause, completion time and process phase
are absent; there are no error/warning diagnostics in either raw or summarized
status; and Core explicitly reports no polling timeout. The original envelope
is unchanged. Each job retains `coreReportedSuccess: false`,
`summaryDisagreement: true` and `summaryDisagreementReconciled: true`.
Any other summary disagreement remains blocked. Missing raw evidence or identity
conflicts cannot use this reconciliation. Diagnostic detail present only in the
raw payload also prevents a clean pass.

This correction applies to the local Recommendations assessment only. It does
not change Core's CLI exit code, trigger a retry, verify generation or close
other workflows' shared Core defect. A corrected Core result with explicit
success is accepted without recording a disagreement.

## Exclusions

A `cases` entry with `kind: exclusion` requires:

- `trace`: exact environment/profile/root/request bindings, `sourceKind:
  ess-process-log`, private `sourceRef`, lowercase SHA-256, `observedAt`, event
  time `eventAt`, `complete: true`, and an empty `errors` array. Core or the
  declared log reader must have captured the source. The evaluator checks
  consistency; it cannot authenticate a supplied file or assertion.
- `trace.decision`: exact `personId`, `learningItemId`, `learningItemNumber`,
  `action: skipped`, and the worker's explicit reason.
- `outcome`: the existing outcome reader's expected learner/item, observation
  window and complete before/after pages. The worker event must fall within that
  window. Compare all returned rows; a changed existing row is not an unchanged
  baseline. An unchanged pre-existing active recommendation also cannot prove
  exclusion of a new recommendation; qualify a clean active baseline.
- `resourceEligible: true`, established by scoped prerequisite evidence.

For `ORA_AUTO_WITHD_NO_ACCESS`, also supply `accessCheck` with the same trace
provenance, pair and decision worker, `status: completed`, `allowed: false`, and
no checker errors. A missing ACL/search result, internal error, catalog Public
flag or empty outcome does not establish a completed negative access check.
If the declared reader cannot capture this evidence, retain the live case as
blocked; do not emulate internal access filters or change permissions.

For `ORA_AUTO_WITHD_ENGMT_EXISTS`, require a separately qualified engagement
baseline and `qualifyingEngagementVerified: true`. This proves a different
exclusion from access denial. Source declarations must retain their supporting
private references; booleans alone are not a live verification procedure.

## Automatic results

A `kind: automatic` case requires a scoped complete `trace` as above, with
`counts.recipients`, `categories`, and `aggregates` from the relevant workers.
Use counts only with their source meaning; do not substitute a parent success
flag, an incomplete result page or an input batch size for generated aggregates.
Zero recipients, zero categories and zero aggregates are distinct generation
stages. They locate where processing stopped, not the underlying cause, and
never constitute positive-delivery evidence or a save failure.

When separately measured, supply `counts.aggregationInputs` and
`counts.generatedResults`. Both are optional nonnegative integer counts from
the same scoped trace. Omission remains unknown; zero is an actual observation.
The assessor distinguishes zero aggregation inputs from zero aggregate results
and zero generated recommendations. Contradictory upstream counts or claimed
creation with an explicit zero generated count block the case. A generated
count alone still cannot establish current recipient/resource delivery.

Each supplied `outcomes` entry uses the existing outcome comparison contract.
Positive attribution additionally requires `creationTrace` with the same
provenance, exact profile/root and learner/item, event time, `action: created`,
and the exact new `recommendationId`. An existing record, unrelated profile,
ambiguous delta, partial page or out-of-window timestamp cannot pass. If the
service exposes only a date at midnight, retain that limitation and obtain
separate evidence rather than weakening the timestamp check.

For a separately qualified date-only `recommendedDate`, an outcome may supply
`recommendedDateEvidence` with `field: recommendedDate`, `precision: date`,
private `sourceRef`, lowercase SHA-256, `observedAt` and a nonempty `basis`
describing the service metadata or independently verified response semantics.
One midnight value alone is not proof of date precision. The source must be
reviewed and its provenance retained before constructing this declaration.
The raw response and the original observation window remain unchanged.

In that case only, exact creation lineage can establish timing when the REST
date falls outside the observation window: the raw date must be midnight, the
trace event must be inside the original window and on the same calendar date
in the response's explicit offset, and the exact recommendation must be the
only newly accessible active outcome for that pair. All existing profile,
root, worker, identity, completeness, status and count checks still apply.
The assessment reports `dateOnlyTraceDeliveryCount`; the independent outcome
reader continues to report its original date limitation. A real timestamp
outside the window, contradictory calendar date, missing precision evidence,
missing exact generated ID or ambiguous delta remains blocked.

Only the supplied pairs are assessed. Full audience coverage, the complete job
tree and learner UI remain separate checks. A deferred UI check stays deferred;
the helper always returns `learnerUIVerified: false` and `endToEndVerified: false`.
Persist only sanitized assessment results and source references in the project
audit. Keep people, credentials, source bodies and logs out of tracked files.

## Bounded Learning Item acquisition

`recommendation_outcome.capture` uses only a workflow-selected Core GET callback.
It acquires current Describe and then the existing recipient finder/objectNumber
query, enforcing 20 pages, 100 rows per page and a 60-second total deadline.
Complete pages, exact learner/item/category, unique IDs and current GET/finder/field
metadata are required. Denied/partial/timeout responses never establish absence.
The host supplies independently selected expected pairs and context, pins the
current authenticated principal before and after each Core call, and retains
private before/after snapshots. `verify_captures` checks context, fingerprints,
metadata and the bracketed observation window before reusing `verify`. Digests
detect drift, not provenance. It retains `profileLineageSupported=false`, does not
repair date precision, and cannot prove a whole native audience or causal profile
attribution. See [native integration](native-creation-integration.md) for the route.
