# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Organization Start Date | Supplied valid date, otherwise captured business date for a new key; preserve baseline on update omission | New assignment on a new or existing resource, or existing assignment update | No | resolve_nlr_assignment_start |
| Equipment Resource | Explicit business choice, otherwise verified CostRateFlag for a new key; preserve baseline on update omission | New create or existing row | No | resolve_nlr_equipment_default |
| Resource Start Date | Supplied valid date, otherwise captured current business date for a new key; preserve baseline on update omission | New create or existing row | No | resolve_nlr_resource_start |
| Optional fields | Blank on create; copy baseline value on update before overlaying explicit changes | Omitted | No | |
| DFF | Blank on base create; explicitly copy unchanged native DFF/context cells on update, without interpreting or changing their mapping | DFF omitted | No | |
| Global-only DFF AttributeCategory | Blank on create; a global segment does not require a context code | Only global DFF values supplied on create | No | |
| Context-sensitive DFF AttributeCategory | Exact context code independently resolved from the requested context name/code in the selected scope; no default and never the flexfield code | Context-sensitive values supplied | No | |
| DFF values across scopes | No inheritance or copying between resource and organization assignments | Either DFF scope supplied | No | |
| Explicit optional clear | Empty native cell for the explicitly cleared field only; no carry-forward or create default may replace clear intent | Existing optional mapped field, subject to acquired DFF constraints | No | |

Resource and assignment business starts follow the resolution below, including
offline drafts. Existing-key omissions preserve the independent baseline.
Business defaults never replace technical effective-date context.

## Business Start Date resolution

Adapted from Expenditure Categories: use task-owned scripts/resolve_from_date.py
after independent identity resolution, before candidate capture and local rules.
A native StartDateActive remains mandatory; omission is allowed only at business
intake. This helper performs no network, framework import, ZIP generation or load.

1. A valid supplied calendar date wins; blank, null, invalid dates and explicit
   required-date clears are not omission. Existing updates require a complete
   independent baseline and preserve omitted dates, including a known blank end.
2. For an omitted create start, use the selected workflow/project established
   business IANA timezone. An agreed user/project zone is acceptable; retain its
   source and do not claim application-timezone parity unless established. Never
   silently choose the execution host timezone or UTC. Missing context holds only
   requests requiring the default; explicit dates and preservation need no clock.
3. Invoke scripts/resolve_from_date.py --batch-file dates.json --timezone with
   the established IANA zone. The JSON list supplies scope (resource/assignment),
   exact row_key (NlrName; also Name for assignments), operation and only present
   from_date, to_date, baseline_from_date and baseline_to_date fields. Baseline
   values come from the independent native export; a known open end is empty.
   Capture one aware instant for the entire batch. --captured-at accepts that
   same ISO instant when continuing preparation; never recapture per child.
4. Bind each returned scope/key to StartDateActive in PJF_NON_LABOR_RESOURCE.csv
   or PJF_NON_LABOR_RESOURCE_ORG.csv. Serialize YYYY-MM-DD and retain provenance,
   timezone, context source and captured instant. Single-resource CLI usage
   remains supported. Never copy the parent start into an omitted child start.
5. Validate the resolved parent interval and every current/final assignment under
   existing containment and date-transition rules. Do not clamp/move child dates
   to accommodate a default. Technical dates keep their own rules.
6. Freeze resolved dates in the immutable candidate before Data Loader captures
   it. Midnight after preparation does not recalculate dates. Intentional new
   preparation captures a new instant and follows a new normal preview/approval.
   No claim is made that FSM defaults an empty native start cell.

## Equipment resolution

Use resolve_nlr_equipment_default only for an omitted Equipment choice on a
genuinely new resource. If its evidence cannot establish a single rate flag,
request explicit Yes/No. Explicit choices always win. Keep supplied,
reference-derived and baseline-preserved provenance distinct.

## Existing-row merge

Before evaluating native candidate rules, the preparation host uses the task's
baseline workflow and find_nlr_baseline. Copy the selected resource's complete
rows and relationships, then overlay only requested changes. Copy unchanged
required values rather than treating an update as an incomplete create. Preserve
all existing assignments when adding or changing one. Resolve new assignment
starts under the policy above; preserve an existing assignment's omitted date.
Keep native Language/SourceLang keys. For a base-description change, establish the
intended source identity from verified native provenance and operation context;
never infer inheritance from equal text alone or assume a fixed language. Update
the requested source description and only verified inherited rows whose SourceLang
identifies that source. Preserve independently localized descriptions, including
text equal to the old base. Missing, conflicting or ambiguous inheritance evidence
blocks the affected description change before approval; clarify or acquire
authoritative evidence without guessing. Verify descriptions after native import.
Record requested, carried-forward, derived and create-defaulted fields separately.
Omission is not a clearing request. Maintain business-field presence separately
from the native empty-string representation. After the baseline copy, apply
explicit clears as well as nonempty changes. A changed resource start/end date
does not silently move existing assignment dates; retain them unless requested
and evaluate the complete resulting intervals. A changed expenditure type does
not silently redefault an existing equipment flag. Adding a new assignment keeps
all prior assignments. Requested description clearing uses the same verified
source-language/inheritance handling as a nonempty description change.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| NLR.APPLY_DEFAULTS | step | 3 | apply_default | applied->NLR.RESOLVE_DEPENDENCIES;failure->NLR.RETURN_ISSUES | NLR.CHECK_EVIDENCE | stop | Valid supplied inputs and applicable acquired evidence |
