# Manage Instructors Design Enforcement

The separate [VILT child workflow](../references/instructor-vilt.md) supports
optional explicit association add/update after parent verification. Its deployed
BO check, current references, duplicate checks and exact captured-child comparison
must pass before Core approval. Reject any parent or unrelated child write in
that load. The root-only exclusion below does not exclude this separate route.

For `operation=update`, first follow the [Instructor maintenance extension](../../references/instructor-maintenance.md). The creation rules below apply only to creation. Updates bind one existing instructor and retained person, preserve Set/DFF values, validate only requested supported changes and never apply the creation duplicate exclusion.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Preserve person intent | Use only a user-provided person identifier and verified HCM identity |
| 2 | Prevent duplicate | Exclude a person who already has an instructor resource |
| 3 | Evaluate assignment | Only ACTIVE enabled; block unresolved inactive/terminated/suspended behavior |
| 4 | Build proposal | Show verified identity, assignment status, warnings, blockers, and exact action |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every instructor row | Blocker | resolve_instructor_person | Person was inferred, is blank, or does not resolve uniquely | Require a supported user-provided identifier | Yes |
| Person resolves | Blocker | inspect_existing_instructor | Existing instructor is found | Use the existing instructor or select another person | No |
| Optional supplier retained | Blocker | resolve_instructor_supplier | Supplier is ambiguous, inactive, incomplete or resolved in another target | Refine the supplier or explicitly Skip; bind its ID to proposal and Core's captured source rows | Yes |
| Materials or virtual account supplied to root adapter | Blocker |  | Separate child operation required | Route to the declared materials or VILT adapter; retain pending inputs on unmet prerequisites | Yes |
| Assignment is not ACTIVE | Blocker | resolve_instructor_person | Assignment execution contract is unresolved | Report unsupported input; acceptance of a warning does not resolve the contract | No |
| Rows alias the same person | Blocker | resolve_instructor_person | Multiple rows have one verified PersonId | Revise proposal to one row for that person | Yes |
| Customer spreadsheet is prepared or parsed | Blocker |  | It exposes technical IDs/actions/root status/audit fields, a Set column, or unknown/duplicate/missing required business columns | Regenerate the friendly workbook; collect VILT inputs separately and populate internal setId from explicit skill selection | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_instructor_person | Every row | Verified person and assignment fields | ora_reference_lookups.md |
| inspect_existing_instructor | After person resolution | Existing instructor identity/status | ora_reference_lookups.md |
| resolve_instructor_supplier | Supplier retained | Exact active supplier ID and target-bound complete evidence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IN.ENFORCE_DESIGN | decision | 4 | design_enforcement | passed->IN.APPROVAL_GATE;blocked->IN.BLOCKED;failure->IN.FAILED | IN.CHECK_DEPENDENCIES | stop | Meeting-template batch: one approved create part containing a new VILT account and nested selected template, or one template-only part on the exact existing account; no unrelated root/DFF writes and independent preservation readback. VILT child add/update: duplicate association check, exact captured child-only values, no parent or unrelated-child writes, preservation baseline and separate Core approval. Root create: creation rules. Root update: exact one-row PATCH, no person reassignment, immutable approval and preserved-field/DFF readback |

## Optional meeting-template child

Capture exactly one allowlisted ADF batch create part: new VILT account with nested template, or template-only on an existing account. Reject duplicates and preserve existing templates, root/DFF and VILT associations. Use its exact live batch preview/approval. See [Instructor VILT](../references/instructor-vilt.md#optional-meeting-template-association).

For the separately selected [native template save](../references/instructor-vilt.md#native-template-save-route),
capture the exact service-root batch body in a live memory-only approval session.
Its own REST preview/approval applies only to that explicit batch route. Recheck all foundations and preservation evidence before dispatch;
no unrelated root/DFF/account edits, automatic fallback or POST retries.

For accepted chat journeys, retain progress using the
[local coordinator](../references/instructor-vilt-journey.md). Its stages and
evidence never replace current foundations, reference checks, Core captures or
live approvals. Workbook VILT inputs are separate workflow intent; Set is selected
in the skill and bound internally. No Core changes or persisted approval authority are introduced.
