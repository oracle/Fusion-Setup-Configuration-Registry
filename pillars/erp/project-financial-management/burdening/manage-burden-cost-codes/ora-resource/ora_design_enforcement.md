# Burden Cost Code Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create, compare or update | Error | find_burden_cost_code_by_exact_code | Unknown state, multiple matches or normalized collision | Obtain authoritative exact state; never assume absence after a failure | No automatic rename |
| Explicit create | Error | | Exact code already exists even when fields match | Return ALREADY_EXISTS; only compare intent can return ALREADY_MATCHES; never silently merge | No |
| Update | Error | find_burden_cost_code_by_exact_code | Target missing, incomplete baseline, changed identity or any lost omitted field | Prepare one full six-field business desired row for the unchanged exact code; preserve omitted baseline values; apply the separate field capability gates before native preparation | Reviewed source correction only |
| Final desired row | Error | | Missing/invalid resolved start, end before effective start, invalid reporting, or any unresolved field/reference after defaulting/overlay | Validate the final six-field row, not only sparse customer input; unchanged update is NO_CHANGE without a package | Reviewed source correction only |
| Unchanged-code date update | Error | find_burden_cost_code_by_exact_code | Both desired date values differ from their saved values, the saved EndDateActive is nonblank, and desired StartDateActive is later than saved EndDateActive | Return BCC.DATE_TRANSITION_UNSUPPORTED at BCC.DESIGN before native preparation; retain saved and desired dates and explain the native transition limitation; do not classify an otherwise valid final interval as invalid input | No automatic staging, date substitution or retry |
| Nonempty effective type after operation/presence overlay | Error | verify_burden_expenditure_type | Missing/ambiguous identity, no BTC classification, or a desired native type that differs from or drops the retained nonempty effective business name | Preserve the exact matched business name in ExpenditureTypeName; unresolved supplied values must not become blank | No substitution |
| Effective reporting Y | Error | verify_grants_offering_enabled | Resolver returns not_enabled or unknown | Complete the declared REST reference read before preparation; preserve Y and the requested batch | No Y-to-N change or silent row removal |
| Create or update package | Error | | Wrong task/member/header, unconfirmed date format, stale template or missing ASM metadata | Use current task-owned native CSV package and core validation | Only reviewed source correction |
| Explicit Description clear | Error | find_burden_cost_code_by_exact_code | Clear intent absent/ambiguous, incomplete baseline, another field lost, or desired description not encoded as a native empty cell | Preserve the other five fields; disclose before/desired values; use normal immutable-source approval; verify the exported blank and all preserved fields after terminal import | Reviewed source correction only |
| Explicit EndDateActive clear | Error | find_burden_cost_code_by_exact_code | Clear intent absent/ambiguous, required start lost, another field lost, or desired end not encoded as a native empty cell | Preserve the other five fields; compare dates only when desired end is nonblank; verify saved expiry removal | Reviewed source correction only |
| Explicit ExpenditureTypeName clear | Error | find_burden_cost_code_by_exact_code | Clear intent absent/ambiguous, another field lost, old type restored, guessed null marker/ID column, or desired type not encoded as a native empty cell | Preserve the other five fields; no lookup for desired blank type; retain effective reporting Y prerequisite; verify saved reference removal | Reviewed source correction only |
| DFF value request | Error | inspect_burden_code_dff_transport | Resolver returns unknown or transport_unavailable, or no authored and verified task-specific context/segment mapping and value constraints exist | Retain the full extension; stop before native source preparation; identify the verified native transport gap without task-UI discovery; transport_available alone is not write authorization; no base-only substitute | No |
| Rename or delete | Error | | Operation excluded from supported task scope; native package lacks verified identity-aware representation | Report unsupported operation without creating another identity, clearing a row or attempting deletion | No |
| Other-task setup | Error | | Requested setup belongs to another task | Retain request and identify the owning workflow; do not append guessed fields to this package | No |
| Batch | Error | | Any local row error or duplicate/collision in source | Correct all source errors before submission; preserve row diagnostics | No silent dropping |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_burden_cost_code_by_exact_code | Create, compare or update | Exact current state or verified absence | ora_reference_lookups.md |
| verify_burden_expenditure_type | Nonempty effective type after operation/presence overlay | One exact identity with BTC classification | ora_reference_lookups.md |
| verify_grants_offering_enabled | Effective Y flag | Satisfied offering prerequisite from the current target-bound REST lookup | ora_reference_lookups.md |
| inspect_burden_code_dff_transport | DFF extension requested | Actual current native field/accessor shape and distinct transport availability observation | ora_reference_lookups.md |

Blank lookup cells mean local contract checks. Native import resolves the code
alternate key and can operate on existing rows. Explicit create requires absence;
explicit update requires a complete exact baseline and unchanged key. It does not promise insert-only behavior
or safe replay from the importer's key handling.

Use the input owner's original field presence and the default owner's effective
business row when checking type preservation. A desired blank type is valid only
for an allowed omitted/empty/null create value, a verified preserved blank, or an
explicit supported update clear. A failed lookup of a supplied nonempty name
cannot change that intent to blank. This gate checks the prepared native value
against the retained business intent; lookup mechanics remain owned by
ora_reference_lookups.md and blank-cell serialization by ora_defaulting_rules.md.

This file is the sole owner of operation and field capability holds. Valid input,
resolved dependencies and a business desired row do not remove them. A held DFF
extension stops the complete request before package preparation, preview
or import; never submit only its permitted replacements. Do not remove a hold
based on a ready graph, source inference or a claimed successful submission.
No-op comparison applies only after the applicable capability gates pass. An
explicit optional clear against a verified already blank value is NO_CHANGE
without a package. An uncleared value after terminal import is a readback
mismatch, never a passed clear or permission to retry automatically.

Native preprocessing reports invalid type and nonimplemented-Grants Y failures
per row and removes those rows before the remaining import. Processing errors and
entity validation can also fail. Therefore do not promise all-or-nothing bulk
semantics. Inspect terminal status, row errors and every requested code separately.

The create contract covers blank optional fields, explicit/default N, conditional
Y, dates and optional BTC type. Source-supported behavior and local validation are
separate from actual sandbox verification; see the noship test plan for live gaps.
Development acceptance of update preservation is recorded separately under
noship; prior create evidence cannot establish that coverage. Runtime business
verification uses terminal status, row errors and independent populated-export
comparison.
An active Run Book, complete native package and the installed Loader's artifact-specific approval remain
mandatory regardless of rule readiness.

## Date transition capability

Codex evaluates the date-transition rule against the complete saved row from
find_burden_cost_code_by_exact_code and the validated desired row after overlay.
Compare parsed calendar dates, not date strings or field presence alone. An
omitted or explicitly unchanged date is not a changed date; an explicit end clear
differs from a saved nonblank end. Unknown baseline values follow the existing
unknown-state gate. Invalid final intervals follow the final-desired-row gate.

For a valid final interval, both changed dates plus a desired start later than
the saved nonblank end identify a held transition. Desired end may be a date or
an explicit clear; clearing end does not bypass this gate when start also crosses
the saved end. An end-only clear, omitted start, equal-to-saved-end start, saved
blank end, create, compare or non-date update does not trigger this specific hold;
all other gates still apply. Non-triggering is not proof of native acceptance.

This is a conservative skill support boundary based on a native rejection of a
valid later interval; it does not prove the importer's attribute application
order or that every matching transition fails in Fusion. A valid final pair
alone is insufficient to authorize this transition. Take blocked to BCC.ISSUES
and BCC.BLOCKED. If any requested row is held, stop the complete requested batch
before packaging; never remove that row to produce a partial package.
If an already prepared native source reaches Task Hook validation, apply the
same gate to the captured values and retained operation/baseline evidence;
return the blocker to the executor before preview without altering the captured
source. Do not claim an already supplied package was never created.

Preserve the exact six-column order and original ASM metadata. Do not swap date
columns, clear expiry as an intermediate action, split the request into two
imports, substitute another route or attempt a native correction. Removing this
hold requires an authored supported contract and fresh acceptance evidence;
approval alone does not supply that contract. Other update and optional-clear
capabilities remain governed by their existing rules.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BCC.DESIGN | step | 50 | design_enforcement | satisfied->BCC.EXECUTION_GATE;blocked->BCC.ISSUES | BCC.DEFAULTS | stop | Operation-specific scope and package checks |
