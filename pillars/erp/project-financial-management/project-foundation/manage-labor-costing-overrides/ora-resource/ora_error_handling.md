# Labor Costing Override Errors and Completion

Version 0.3.9 distinguishes native_schedule_currency_unsupported from ordinary invalid input. The inspected FSM-only validateRateScheduleOverrideType rejects populated schedule currency (PJF_LCO_RATE_CURR_NOT_ALLOWED), historical saved rows contain currency, while the standard transition cleared both fields in fresh acceptance and its retention claim was not reproduced. Hold before ZIP/import, preserve supplied values and refer the disparity to the SME; do not offer clearing currency as an equivalent fix. A full-snapshot update of such a UI target has the same hold. This is source-backed contract evidence, not a newly executed failed native import. RV13 reference-date contradictions remain skill-only validation with no editable task-UI analogue.

## Error Situations

Customer email is optional; missing name, number and email together is an intake error. Resolve exact person identity independently and derive current primary email when omitted. Keep known missing/shared native-email execution holds separate from customer input errors. Terminated/future checkbox parity remains outside scope.

| Situation | What Should Happen |
|---|---|
| Omitted create From Date | Return from_date_required, ask for From Date and offer today's application date, then wait. A configured timezone or acquired lookup calendar does not authorize defaulting. Preserve any subsequently supplied date |
| Historical assignment evidence unavailable | After declared current association and native-key resolution, a backdated override alone proceeds with its supplied date and historical eligibility deferred to Fusion. Do not demand history or a later date solely to release preparation |
| Reference freshness | Apply the workflow-supplied not_before boundary. Missing/invalid boundary, acquisition before that boundary, future capture or changed context holds before preview and requires owning-workflow recovery. Do not fail solely because preparation exceeds five minutes, renew old timestamps, or repeat reference validation after approval of an intact artifact |
| Type lookup resolution | Missing/ambiguous/inactive/wrong-target/language/stale/incomplete PJF_EMP_RATE_OVERRIDE_TYPE evidence holds before ZIP. Return precise helper error; do not use static codes, configured override rows, another environment or a failed read as fallback. Lookup reads use the existing framework workflow/CLI, never private Python functions |
| Currency name resolution | Missing/ambiguous names, wrong target/language/scope, incomplete evidence or conflicting name/code hold before preview. Use the declared currency read; no guessed code or override-history fallback. Code-only input passes unchanged for Fusion validation |
| Missing input or reference | Name missing/ambiguous mapping inputs or references; report no submission. Supplied currency absent from history, rule-date coverage or existing-record overlap is not a preparation failure |
| Unknown contract | Hold only the affected unresolved operation, reference or default; do not blanket-hold established schedule/job/organization or explicit rate/bounded-end paths |
| Missing start default context | Reuse confirmed workflow business context, otherwise execute the declared selfDetails Core GET once for the selected batch. Report default_context_unresolved if acquisition fails, values are unusable, or explicit business contexts conflict. Diagnose the owning read or obtain a business choice/explicit date. Never guess the host date, borrow reference/UI dates, or claim date resolution alone proves native transaction-date parity |
| Native numerical rejection | Retain the exact original and normalized rate and server message; UI-valid zero/negative values may differ from source-version entity validation. Preserve effects/no-change evidence and report the backend capability gap; never replace the value to evade it |
| Update target or preservation failure | Stop before handoff on missing/multiple target rows, changed identity or an unintended blank. On native partial/warning result, reconcile each selected identity before any further action |
| Invalid dates or incompatible values | Return affected fields and reason before preview; never repair by dropping values |
| Native row failure | Retain row errors and terminal process log; distinguish partial success from complete failure |
| Unknown submission outcome | Reconcile saved request and exact target state before retrying; never submit duplicate |
| Missing execution result after submission | Recover identifiers and target state through the owning executor's supported reads; do not rerun import |
| Invalid bulk member | Identify each rejected proposal and cause before handoff; correct or explicitly select a valid subset, never silently omit it |
| PJF_FSM_DUPL_PERSON_EMAIL | Native importer cannot uniquely identify the selected person using its email reference. Retain the original UI name, log the capability gap and verify no-change state. Do not invent an email, blank the native value or automatically retry with a person-number-only package |
| PJF_FSM_NO_PERSON_FOR_EMAIL or evidenced blank email | Classify the known person lookup limitation as FSM import ownership, not customer input or skill mapping failure. Preserve exact business and native data; ordinary execution remains held. If user-requested diagnostic preparation passes all other owning checks, retain its ZIP separately as not released for import. Preserve any actual historical failed submission independently |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation or catalog mismatch | Bad fields, schema or task identity | Correct proposal and rebuild |
| Auth/authz or transport/environment | Read/route fails | Owning service recovery; failed read is not absence |
| Fusion API, process failed or timeout | Process rejects, remains active or partially succeeds | Persist IDs/status/log, use safe status/read checks |
| Artifact persistence or approval blocker | Source ZIP unavailable, stale preview or incomplete contract | Hold and reconcile through the installed Core workflow; missing or changed protected artifacts or target/task context require fresh validation and approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Local proposal | Exact identity, operation, explicit values, defaults and each unresolved contract; no created-object claim |
| Diagnostic source | Separate verified preparation/mapping status from blocked execution and FSM capability ownership. A diagnostic ZIP does not establish import readiness, saved-state parity or permission to bypass Core/task guards |
| Source handoff and runtime approval | Durable task-owned native source ZIP is permitted before validation. Follow the installed Core owner's preview, single artifact-specific approval and protected artifact/envelope persistence policy. Do not require a retained process, construct substitute approval files or add a duplicate task approval |
| Timeout or partial result | Environment, task code, process ID, last state, elapsed wait and safe next check; redact secrets and personal data |
| Completion | Require terminal accepted process and matching independent business readback; registry terminal is validation outcome only |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Planner incomplete | No endpoint invention, direct call, browser fallback or live submission |
| Unknown prior mutation | No blind POST/import retry |
| Changed preview | No reuse of old approval |
| Delete or prerequisite setup | No undeclared destructive action or automatic creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Execution Route | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LCO.PROPOSAL | terminal | 6 | terminal | local | none | LCO.DESIGN | stop | Return validated single/bulk native-source preparation status; Core validation, approval and import remain pending |
| LCO.ISSUES | terminal | 7 | terminal | local | none | none | stop | Return blockers, verified side effects and safe next action |


## Native email source provenance

Customer email is optional. Resolve an exact person name, number or supplied email independently, derive current primary email when omitted, and reject conflicting supplied identity values. A name identifies intent but does not bypass FSM shared-email matching. Historical observations and report verdicts remain unchanged.

The same service implementation, lines 204–235 and 391–428, resolves the person by EmailAddress before alternate-key matching. No match emits `PJF_FSM_NO_PERSON_FOR_EMAIL`; multiple distinct PersonIds emit `PJF_FSM_DUPL_PERSON_EMAIL`. PersonNumber is used in error identity text, without a fallback lookup. `RateScheduleService/view/PersonVVO.xml`, lines 26–39, inner-joins primary email and current person rows and matches `:pEmailAddress`.

An observed blank native email therefore holds ordinary assisted create/update execution as `native_person_email_required`. Retain the blank and exact customer intent; never change HR data, substitute directory email or assume PersonNumber bypasses the importer. Version 0.3.6 permits user-requested diagnostic ZIP preparation after all other preparation checks pass, while execution remains Blocked and the limitation is assigned to FSM import. Known shared-email execution holds have the same ownership distinction when exact mapping is unambiguous. This separates valid transformation from backend acceptance without repairing the importer or authorizing a guard override. Existing historical failed packages remain evidence, not permission to submit/retry another known failing request.

## Assisted acceptance deployment evidence

When the user separately requests direct UI acceptance, exact same-environment literal Deployed status on `10037 / PJF_COMP_DETAILS_DESC_FLEX` can confirm deployment. Capture flexfield identity, observation time, displayed deployment date and linked screenshots/text; verify the requested context/segment controls. The displayed deployment date is not the evidence acquisition time. This limited evidence path performs no deployment and adds no FSCR UI route. Independent registered metadata, value-set validation, native mapping, Core approval and saved-state verification remain required. A field being visible or enabled alone does not prove deployment.
