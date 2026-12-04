# Assignment operation and evidence guide

## Intent intake

Accept conversation, a table, or a supplied same-task FSM CSV ZIP. A business
table is planning input, not an import file. Capture explicit create, update,
read or comparison intent per definition. Ask only for missing business
decisions, retaining values already supplied. Never infer update permission
from a create collision.

Capture the Intercompany transaction type, Receivables business unit,
Receivables transaction type and memo line. Capture the negative Receivables
transaction type and reversal credit-memo choice when requested. These labels
map to the observed native columns in ora_reference_lookups.md. The supplied
export does not establish native requiredness or database uniqueness.

For updates distinguish omitted, explicitly supplied and explicitly cleared
values. Retain omitted values from a complete current target baseline. An
empty spreadsheet cell is ambiguous until intent and supported native clearing
semantics are known. Never translate omission into a clear, No, zero or a
default reference. Do not borrow Organizations' Enabled default or Transaction
Types' flag encodings.

## Operation decisions

| Intent and evidence | Result |
|---|---|
| Read or compare | Report supplied evidence and coverage; a fresh target read requires a declared lookup route, otherwise report blocked lookup capability |
| Create, complete lookup proves absence | Candidate create, subject to same-task schema, references and native create contract |
| Create, complete definition is equivalent | No-op only if authoritative identity and all requested business values are proven equivalent; no submission |
| Create, existing definition differs | Block collision and show business differences; obtain explicit update intent before preparing an update |
| Update, exactly one current target definition | Preserve supported stable identity and omitted values; apply explicit changes and validate the resulting complete definition |
| Update, target missing | Block; never silently create |
| Lookup fails, has multiple matches or incomplete pages | Unknown, not absent; stop the affected definition |
| Delete, key rename or native XML package | Unsupported route; no omission-as-delete, disable substitution or alternate transport |

Assignment source establishes the resolved type/BU pair as the unique key.
Use the current populated assignment export for comparison, following the
Organizations evidence pattern with assignment-specific fields. Report source row
numbers for duplicate or conflicting intent. Do not silently keep the first or
last row. Do not merge bulk definitions across environments or task contexts.
One invalid row blocks the proposed import; never quietly submit a subset.
An explicitly selected corrected subset requires new source validation and
Core preview approval.

## Evidence required before preparing a package

| Area | Required evidence | Missing-evidence owner |
|---|---|---|
| Native source | Authorized same-task export; original metadata and member/header inventory; source environment/release provenance and target compatibility | Task author and shared export workflow |
| Physical mapping | Business-to-native fields, datatypes, accepted values, key and relationship rules, blank/null and generated-field behavior | Task author using same-task source evidence |
| Existing definition | Complete current target identity and business values, retrieval scope, freshness and pagination completeness | Task author establishing a declared read contract |
| References | Exact target identities and applicable BU/reference-set constraints for types and memo line; invoicing eligibility for reversal option | Owning setup workflow and assignment contract author |
| Operation | Supported create/update semantics, concurrency handling and applicable native validations | Task author using authoritative import contract |
| Execution context | Selected project, target, exact task/positive sequence, active Run Book, privileges and Core approval | Routed project/Core workflow |

Evidence records need source, scope, observed time, verified fields and unresolved
checks. A sibling task's lookup may inform investigation but cannot become an
assignment lookup automatically. An exported template establishes shape only;
it cannot establish current-target absence, permissions or update eligibility.

Preserve the original under the selected project's exports directory. Only
after all preparation contracts are established, create a separate scoped ZIP
under that project, retaining original metadata, members, column order and
header-only unused members where the same-task contract requires them. Include
only requested definitions and required related rows. Never copy baseline
surrogate IDs or audit values into creates. Do not hand-edit captured Core
records or approval objects; corrections require a new source and preflight.

## Core handoff and diagnostics

All applicable rule nodes must pass before Core preview. Keep task notices
outside the unchanged Core preview and use its single contextual approval.
Return initiation immediately; status is a later explicit request. No live
execution is enabled by this guide or by catalog flags.

Persist runtime blockers through the selected project workflow with status,
stage, failure class, task, environment, artifact references, safe external IDs,
affected rows, owner and next action. Distinguish task-author contract gaps from
missing customer business input. Retain successful checks and an errors array
for failures without implying that an import subset succeeded. Keep sensitive
rows, tokens and approval objects out of diagnostics and reusable resources.

## Acceptance scenarios

| Scenario | Expected result |
|---|---|
| Conversation supplies a type, BU, AR type and memo line | Capture business intent; no guessed CSV or execution while contract is incomplete |
| Existing create differs only in memo line | Collision; show requested difference and require update intent |
| Update omits reversal choice | Preserve authoritative current choice; missing baseline blocks preparation |
| Two AR types share a name in different scopes | Require exact scoped identity; never first-match selection |
| Explicit standard credit memo with unknown invoicing eligibility | Block option until applicability is verified |
| Failed or truncated existing-assignment lookup | Unknown target state; no create or no-op inference |
| Equivalent input with incomplete comparison coverage | No equivalence claim; report missing coverage |
| Conflicting rows for the same proven identity | Block with row references; no last-row-wins |
| Source corrected after capture | Cancel and start a fresh Core preflight and Task Hook validation |
| Compiled registry contains incomplete nodes | Import remains blocked even if manifest/schema audit passes |

## Source boundaries

Organizations supplies the existing-definition, authoritative-evidence and
native-check disclosure patterns. Transaction Types supplies explicit operation,
scoped-package preparation, retained-update and single Core approval patterns.
Neither supplies assignment-specific columns, lookups or native restrictions.

[Oracle 26D assignment guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/intercompany-receivables-assignments.html)
supports the type/BU mapping and reversal behavior described in the task's
resources. Rechecked 2026-11-11: the 27A and 27B assignment topics were not
accessible; 26D is the latest accessible topic used. The supplied CSV ZIP reviewed
2026-11-11 establishes two members, 29 ordered headers and XML field types for
source release 11.13.26.07.0. No tenant rows are retained. The 2026-11-17
[assignment source review](assignment-source-evidence.md) independently
establishes the key, native mappings and field shapes. Explicit CSV clearing,
delete and key rename remain unsupported; do not infer these from nullability.

AR reference research updated 2026-11-16: the
[AR REST evidence](ar-reference-rest-contract.md) establishes invoice and
credit-memo type finders plus memo-line search. Use these through the declared
Core client only when selected by a permitted workflow. Assignment-specific
mapping evidence now supplements the AR APIs. The explicit developer decision
on 2026-11-17 delegates remaining native eligibility to Fusion import with
task warnings and business notices before unchanged Core approval. This does
not waive failed retained lookups, incomplete baselines or unsupported changes.
The acceptance scenarios there supplement the operation scenarios above.

| Additional acceptance scenario | Expected result |
|---|---|
| Same type/BU appears with a different memo line | Same key, differing definition; require update intent |
| Complete baseline has one record and update omits the flag | Retain its exact flag, including legacy blank; no create default |
| Explicit standard credit memo with no negative type | Block before preview |
| Explicit CSV clear is requested | Unsupported; do not serialize a guessed clear token |
| Native-only validation is pending but notices are omitted | Block the handoff until warnings and business disclosure are supplied |
| Native import fails after successful preflight | Preserve native error/status evidence; no automatic retry or claim of success |
