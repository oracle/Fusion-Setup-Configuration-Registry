# Burden Schedule Reference Lookups

Use completed current standard exports and supported read-only lookups from the
owning workflows. Bind evidence to the selected target, task, principal and
capture time. Failed, partial, stale or unbound output cannot prove absence.
No custom BI Publisher report, model, SQL or deployment is required.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_burden_schedule_contract | Execution handoff | Current manifest, requested operation, exact native archive, standard evidence and disclosed verification limits | Require supported create, description-only update or held Actual-copy scope; current shape/input checks; available standard reference checks; no known invalid references; explicit disclosure that Fusion owns eligibility/calculation/compilation and global build effects are unverified. No custom report, predicted compiled grid or complete pending population is a prerequisite. Normal Loader validation and exact-archive approval remain mandatory | Draft-prepared or ready-for-owner-preview, with exact failed gate if blocked | Unsupported operation, malformed package, failed mandatory standard export or known invalid/ambiguous reference blocks; unknown server-only eligibility is delegated and disclosed |
| inspect_burden_schedule_artifacts | Before native preparation | Current original task template and complete populated PJF_MANAGE_BURDEN_SCHEDULES export; target/task receipts; requested names | Verify exact metadata, eight members, headers, row widths and full exported baseline. New names must be absent; description update needs one exact existing Firm header and all other fields unchanged. Existing Actual names/links must satisfy the Actual-copy contract | Verified shape, identity and baseline artifact references | Missing/incomplete export, existing create name or ambiguous update blocks; no upsert |
| resolve_burden_schedule_structure | Before preparation | Current standard PJF_MANAGE_BURDEN_STRUCTURES and cost-code exports or qualified supported lookup evidence; exact requested names and target date | Match the exact requested structure and included code using available fields. Reject observed duplicates, inactive dates or a code absent from a complete authoritative association population. Do not require all cost-base/precedence rows to independently recompute compiled rates | Exact structure/code and available eligibility evidence; server-only checks delegated to Fusion | Known invalid/ambiguous reference blocks. If a standard source does not expose a server-only eligibility fact, record that limitation; never invent a report or fabricate an eligible result |
| resolve_burden_schedule_organization | Before preparation | Current supported hierarchy/organization/configuration exports or read-only lookups; requested exact tree structure/code/version, start and multiplier organization names, enterprise and effective fields | Preserve exact native identities and supplied effective fields. Use available standard evidence to reject observed invalid/ambiguous references or ancestry. A complete lookup with no requested match is a real missing reference. Delegate unexposed active-version/classification/ancestry rules to Fusion; do not require a complete descendant population for rate prediction | Exact native hierarchy and organization/enterprise fields plus available standard evidence and explicit unverified facts | Known inactive or invalid references block. An unavailable server-only attribute is disclosed and delegated; failed mandatory task exports, ambiguous identity or missing required input still blocks |
| verify_burden_schedule_native_result | After status retrieval and a fresh post-export | Original process/status/error receipts; approved archive; complete before/after standard exports for the same target/task | Require actual terminal success and reviewed errors before classifying execution complete. Compare requested header/version/raw rows and allowed changes; compare unrelated exported records. Treat missing export as unverified and any observed mismatch as failed. Never infer compiled rates, compiled state or global-build preservation from CSV/status | Separate process, exported configuration and exported preservation results; compilation and global build effects remain not independently verified | Failed process/errors or changed exported configuration requires reconciliation; unavailable evidence stays unverified. Never automatically retry an uncertain import |

Apply scripts/native_shape.py validate_shape to the captured final upload
records and original template metadata; apply scripts/input_checks.py to
captured records after disclosed defaults. Validate the exact final artifact
through the installed Loader workflow before approval; do not reread sources,
rewrite it or rerun task rules after approval.

scripts/structure_checks.py and scripts/organization_precedence.py may inspect
already captured compatible standard reference records. Do not feed invented
values or assume unavailable fields. A helper's complete-input contract is not
a requirement to install a custom report. If the standard route cannot supply
its inputs, delegate that server-only check and record the limitation.

Use standard populated FSM exports for saved configuration comparison, not a
header LOV alone. burdenSchedulesLOV can resolve header identity but cannot
establish a full saved hierarchy, compilation or a global pending population.
Award-project override BuildStatus is scoped to another object and must not be
substituted for the standard schedule's result.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBSC.ARTIFACTS | step | 20 | reference_lookup | verified->PJFBSC.REFERENCES;issues->PJFBSC.ERROR | PJFBSC.INPUT | stop | Inspect the current native template, complete standard baseline and exact new-name absence |
| PJFBSC.REFERENCES | step | 30 | reference_lookup | resolved->PJFBSC.DEPENDENCIES;issues->PJFBSC.ERROR | PJFBSC.ARTIFACTS | stop | Resolve available standard reference evidence; block known errors and delegate unexposed eligibility to Fusion with explicit verification limits |
