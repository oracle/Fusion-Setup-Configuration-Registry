# Service Types Input Validation

## Fractional sequence business clarification

SME decision2026-11-06: suggest unused whole-number sequences and wait for the
user to confirm the selected business values. Raw fractional values remain
invalid native payload input; they are a clarification opportunity rather than
the final customer outcome. Follow SKILL.md and the native contract's proposal
workflow before preparing any load source. Reserve complete current sequences
and batch choices; never silently round, assign a default, treat blank as zero,
or infer a numeric selection from generic execution approval. Recheck occupancy
after confirmation and stop for a new choice on drift. The existing Task Hook
nodes validate the final confirmed integer input, not an unresolved fraction.

## Native FSM branch

Select the route before applying route-specific rules below. For native FSM,
follow [the native contract](../references/native-fsm-contract.md) and run the
task-local original-input producer. Accept create, explicit guarded update and
review; accept Tag in addition to the seven REST business fields. DFF,
translations, parent/audit inputs and unknown fields remain unsupported.
Business dates are ISO calendar dates mapped explicitly to native slash dates.
Optional empty text means an explicit native empty cell; null is rejected,
and empty-cell clearing remains subject to live verification. Create defaults
Enabled only when omitted. Updates require expected-current guards and preserve
all unspecified fields. Integer sequence follows native signed-long type.
Reject duplicate codes, malformed archive/header/metadata/scope, foreign rows,
wrong target/project/run, changed originals/logs and stale evidence before import.
Validate the exact selected original package against its task-owned mapping and
fresh baseline, then supply the domain findings to the owning Data Loader
workflow. It owns source-integrity checks for execution. Structural inspection
does not establish reference freshness or grant approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.FSM_VALIDATE | step | 2 | validate_input | valid->PJFST.FSM_DEPENDENCIES;issues->PJFST.ISSUES | PJFST.ROUTE | stop | Native exact business input and captured schema checks |

## Read-only Apps Common and local comparison rules

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request context | Operation, selected project and environment from routed FSCR workflow | Return MISSING | Resolve from active project; ask only when ambiguous | Every request | |
| Create identity | LookupCode and Meaning for every requested code | Return MISSING | Ask for missing business values; no invented meanings | Create | |
| Review identity | Exact code, explicit code list, or explicit all-values review | Return MISSING | Clarify which values to review | Review | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Scope shape | Only create and review are supported operations; route other operations to unsupported, not an alternative executor | Every request | |
| Input fidelity | Retain every supplied value exactly. When a JSON input artifact is supplied, read it directly rather than retyping its strings. Measure decoded text lengths with a local tool and retain those counts before selecting valid; do not estimate repeated text visually or substitute a shortened value in evidence | Every request | |
| LookupType | If supplied it must equal PJF_SERVICE_TYPE; otherwise derive fixed parent from task scope | Every request | |
| LookupCode | Required nonblank text, 1–30 characters, no whitespace for new codes; do not uppercase or silently trim; preserve exact existing identity for review | Create; review requires exact supplied identity without imposing new-code naming on seeded values | |
| Meaning | Nonblank text, 1–80 characters; required for create; no silent trim or case change | Create | |
| Description | Optional text up to 240 characters; blank or null requires clarification rather than silent omission | Supplied on create | |
| EnabledFlag | Exactly Y or N; reject boolean, null, empty or other strings | Supplied on create | |
| Dates | Valid calendar dates in YYYY-MM-DD; reject impossible dates; relative dates must be resolved and displayed before approval | Supplied on create | |
| Date order | Reject when EndDateActive is earlier than StartDateActive after date normalization; equal or later EndDateActive is allowed. Ask for corrected dates without swapping or changing them. Do not invent an omitted endpoint. This check uses only supplied input and needs no target lookup | Both effective dates supplied on create | |
| DisplaySequence | Optional JSON integer; reject boolean, fractional and string values. Omit when not supplied; do not invent a minimum, maximum or positive-only restriction | Supplied on create | |
| Presence | Omitted optional fields stay omitted except declared defaults. Blank and explicit null are not omitted; clarify rather than discard them in this create-only scope | Create | |
| Allowed fields | LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence only; reject translations, DFF, Tag, module, audit and other unknown fields | Create | |
| Duplicate input | Reject repeated LookupCode in the same request, including conflicting duplicate rows | Multiple creates | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.VALIDATE | step | 10 | validate_input | valid->PJFST.DEPENDENCIES;issues->PJFST.ISSUES;unsupported->PJFST.UNSUPPORTED | none | stop | Every request; approval is not an input prerequisite |
