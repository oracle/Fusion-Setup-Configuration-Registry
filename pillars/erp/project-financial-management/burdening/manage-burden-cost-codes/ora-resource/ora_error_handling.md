# Burden Cost Code Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing code, invalid explicitly supplied date, unresolved omitted create start, invalid field or malformed CSV | Return row/field findings; use the omitted-start recovery below when applicable; ask only for unresolved mandatory input; no submission |
| Unsupported existing-row change | Distinguish supported unchanged-code replacements/optional clears from held rename/delete/DFF requests; retain all requested changes; no partial package |
| Optional clear intent invalid | Identify the field and missing intent, baseline or preservation fact at BCC.DESIGN; no submission occurred, so do not claim Fusion rejected clearing |
| Native clear rejected or ignored | Retain original submission and native messages; compare all six saved fields; an uncleared value fails verification even after job success; no automatic retry, sentinel substitution or alternate importer |
| DFF native transport unavailable | Retain the full business extension and identify the absent context/segment columns or accessor in the task import contract; a configured UI DFF or metadata lookup cannot supply native value transport; stop the complete request before any base-only package; no direct object-write fallback |
| Existing or colliding code | Compare only with authoritative state; no implicit merge, rename or retry |
| Explicit create finds an existing code | Return ALREADY_EXISTS even for equality; a compare result is not create success |
| Update baseline missing, stale or incomplete | Report unknown/TARGET_NOT_FOUND as applicable; do not create a replacement or default omitted values |
| Date transition capability hold | Return BCC.DATE_TRANSITION_UNSUPPORTED from BCC.DESIGN through BCC.ISSUES to BCC.BLOCKED; disclose saved and requested date pairs, that the final interval is valid, and that the supported native transition is unresolved; retain every requested row and recommend review by the task owner; distinguish a preparation-time hold with no new package from a Task Hook rejection of an already supplied source; neither permits preview, upload or import |
| Native date-pair update rejected | Retain FND_CMN_FRM_ERLY_EQ_TO_DATE or the actual returned message, terminal and per-row results; acquire independent saved-state readback through the supported workflow when requested; report each partial success and date mismatch; do not infer attribute application order, replay successful rows or automatically stage a recovery |
| Omitted create start date | Apply the declared confirmed-business-timezone Codex default. Missing/invalid timezone or aware capture returns BCC.DEFAULT_DATE_UNAVAILABLE; request context or an explicit date together with missing code. Freeze before source preparation; no task-UI or target-clock assumption |
| Missing reference evidence | Retain original requested value; return unknown or blocked separately from invalid input |
| Prepared type differs from retained nonempty business intent | Stop at BCC.DESIGN before handoff; show the requested/effective name and prepared native value; never convert a failed lookup to an optional blank or claim that Fusion rejected an unsubmitted row |
| Grants REST lookup unavailable or unknown | At BCC.REFERENCES report the read failure or exact identity, shape, completeness or provenance problem; classify auth/authz, transport/environment or Fusion API errors by their cause; retain Y and the entire requested batch before preparation; resume only through the declared REST client workflow |
| Grants resolver returns not_enabled | Report the unmet offering prerequisite with its read provenance; do not label it a returned implementation status, enable Grants, change Y or prepare a partial batch |
| Native invalid expenditure type | Preserve PJF_CC_INV_EXP_TYP_VAL and row identity in sanitized diagnostics; do not substitute a type |
| Native Y without implemented Grants | Preserve PJF_GRANTS_INVALID_DIRECT_COST; stop affected row; do not change Y |
| Local validation passed | Continue only to remaining gates; do not report live acceptance |
| Preview pending | Use the installed core.data-loader preview and single artifact-specific approval workflow; let it persist and verify its own preflight/Task Hook envelopes and immutable upload artifact |
| Persisted approval state missing, changed or mismatched | Stop before upload; return through the installed Loader for fresh validation and approval. A process restart alone does not invalidate intact persisted approval state |
| Upload/initiation accepted | Return accepted output immediately; no completion claim or automatic status poll |
| Partial/native failure | Preserve accepted and failed rows; no atomicity claim or automatic replay |
| Uncertain submission | Stop; reconcile through owning services when requested before a new approved attempt |
| Terminal success but no readback | Report import terminal, business verification pending; no passed happy path |
| Readback differs or is incomplete | Report exact field differences or unknown state; do not silently accept missing rows |
| Artifact persistence fails | Stop further side effects and retain safe known references |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing/invalid supplied shape, invalid mandatory clear, unsupported operation intent or inconsistent rule definition | Correct affected input or route authored-contract issues to skill owner; do not classify a well-formed optional removal as malformed |
| catalog mismatch | Valid UI intent has no verified task-native representation | Retain request and identify the exact field/transport contract gap; no native rejection claim without an actual submission and returned diagnostic |
| catalog mismatch | Task identity, context or CSV flags disagree | Resolve exact catalog record |
| auth/authz | Core auth or selected route lacks authentication/access | Use core policy; no direct credential workaround |
| transport/environment | Wrong/unreachable target or interrupted response | Verify target; reconcile possible writes |
| Fusion API | Selected adapter returns native rejection | Retain sanitized response and reference |
| process failed | Terminal failure or row errors | Retrieve core status/log evidence; preserve partial successes |
| process timeout | Owning service's finite wait expires | Return process, last status, elapsed wait and safe next-check route |
| artifact persistence | Required project record cannot be saved | Stop further effects |
| approval blocker | Valid artifact-specific approval is absent, or the protected artifact/context/envelope is missing or changed | Use the installed executor's own validation and approval flow |
| dependency evidence | Grants resolver returns not_enabled or a successful read has unknown identity, shape, completeness or provenance | Report the unmet prerequisite or reacquire through the declared REST lookup; do not classify valid Y input as malformed |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Blocked before preview | Task, stage/node, failure class, exact missing fact, known evidence, not-submitted state and next action |
| Submission approval | Display the installed core executor's prescribed approval report; retain required project evidence and let the executor own protected artifact/envelope storage and integrity checks. Do not add a second task approval or create substitute approval evidence |
| After initiation | Core accepted-initiation output; distinguish accepted from terminal and verified |
| Date default review | Frozen business date, supplied/defaulted provenance, confirmed business_timezone and captured_at; no UI/native-default equivalence claim |
| On requested verification | Terminal status, row errors, independent post-write export and six-field comparison |
| On failure | Sanitized finding, target, task/process references permitted by owning workflow, partial state and safe next action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Applicable evidence or route missing | Do not invent endpoint, value, privilege, successful check or alternative channel; no task-UI fallback |
| Runtime acquisition or verification | Do not navigate task UI, capture screenshots, add unsaved rows or reopen pages |
| Framework execution boundary | Use documented workflows/public CLI entry points or Codex directives; never import/call internal framework Python functions or use the offline task helper as runtime authority |
| Historical waiver exists | Do not make it a product default or transfer it to a different target/operation |
| Optional field absent | Do not ask for optional data or blanket validation waivers |
| Auth/read error | Do not report absence or invalid type without a completed read |
| Uncertain or partially successful import | No automatic replay or compensating setup changes |
| Secrets or Loader approval state | No credentials or tokens in artifacts. Do not copy protected upload artifacts, preflight envelopes or Task Hook approvals into test fixtures; follow the installed owner's storage and cleanup policy for actual runs |
| Synthetic/local happy path | Do not label it a passed live Fusion test |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BCC.EXECUTION_GATE | step | 60 | execution_gate | ready->BCC.READY_FOR_RUNBOOK;blocked->BCC.ISSUES | BCC.DESIGN | stop | Local task checks complete; return readiness to selected runbook |
| BCC.READY_FOR_RUNBOOK | terminal | 70 | terminal | none | BCC.EXECUTION_GATE | stop | Preflight only; no business-state success |
| BCC.ISSUES | step | 90 | error_handler | reported->BCC.BLOCKED | none | stop | Return exact blockers |
| BCC.BLOCKED | terminal | 99 | terminal | none | BCC.ISSUES | stop | Blocked; no new write authorized |
