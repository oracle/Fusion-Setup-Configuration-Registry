# Labor Costing Multiplier Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Current state | Exclude duplicate keys and same-name effective-period overlap |
| 2 | Usage restriction | Reject referenced rename/delete and hold referenced value/date edits |
| 3 | Operation readiness | Permit ordered new-name sandbox creates with explicit keys/value, one row per import; hold every existing-row or destructive operation |
| 4 | Preview release | Require current native metadata/date/blank encoding, immutable artifact and owning Data Loader approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New-name create | Error | find_labor_multiplier_current_state | Any exact-name row exists at any date, proposed duplicate name exists, or current task export is incomplete/failed | Select a completely unused name. Same-name intervals overlap inclusively when each start is on or before the other's end, with blank end unbounded; the supported branch avoids every existing same-name interval | User correction after reads |
| Rename | Error | find_labor_multiplier_references | Overtime assignment, task or expenditure use exists; reference state unknown | Reject referenced rename and preserve original row | No automatic rename |
| Delete | Error | find_labor_multiplier_references | Any listed use exists, reference state unknown, or import deletion unresolved | Reject referenced delete; hold unreferenced import delete until contract established | No |
| Referenced Multiplier or date edit | Warning | find_labor_multiplier_references | Product application warns; FSCR warned-change policy remains undecided | Hold; show use classes and exact before/after values for impact decision | No automatic warning acceptance |
| One new-name sandbox create through FSM | Error | find_labor_multiplier_current_state | Name is not wholly absent, exact four-column native shape or target metadata differs, required values missing, dates not YYYY/MM/DD, or end encoding differs from native empty field | Prepare one row with explicit name/start/value and supplied end or native empty end. Use exact archive preview and approval, one submission and independent populated export readback; prior sandbox results do not replace current-run verification | No readiness bypass |
| Update, rename, end-date, clear, delete or package repeat | Error | | Existing-row matching, omission/null, warning acceptance, deletion and partial-result semantics are outside the certified create preparation branch | Hold affected operation and preserve current state; reconcile any previously submitted request instead of reimporting | No |
| Multiple distinct new-name sandbox creates | Error | find_labor_multiplier_current_state | Any input invalid, any proposed name repeated or occupied, target export incomplete, native archive fails shape checks, or a preceding row is pending verification | Validate all rows and present a checksum-ready combined proposal with separate one-row archives before submitting any. Delegate each preview-only operation to the documented Data Loader workflow and stop before approval or submission. Execute separately in order using its validation, preview, approval and integrity lifecycle. Require permitted terminal status verification and independent readback before the next row. Stop on pending status, failure or uncertainty and report completed and pending rows; do not claim atomicity or replay successful rows | No subset if initial validation fails |
| Framework handoff | Error | | Required documented executor capability is unavailable, task/target/artifact identity differs, or a proposed route depends on internal framework functions | Use only the installed core.data-loader and shared.setup-export.task-level-export workflows and their documented Codex handoffs. Hold unsupported stages without changing framework code, constructing approval artifacts or directly invoking Task Hook, Task Validator or import adapters | No bypass |
| Production or multirow package writes | Error | | Production and native multirow package behavior remain uncertified | Hold production and multirow package execution; the ordered individual-create workflow does not establish either capability | No |
| Negative value, excess precision or requested rounding | Error | | Negative acceptance and import rounding are unproven; numeric values must remain within declared storage shape | Hold unproven branches; require explicit value with at most four fractional digits; do not invent positivity or rounding | Explicit user correction |
| Runtime route or artifact changes | Error | | Target, operation, native bytes or fields differ from approved preview | Rebuild readiness/preview and obtain owning executor's fresh approval | No reuse of approval |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_labor_multiplier_current_state | Every proposal/repeat/readback | Exact row and all same-name periods | ora_reference_lookups.md |
| find_labor_multiplier_references | Existing-row operation | Use classes and affected references | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCM.DESIGN | decision | 5 | design_enforcement | validated->LCM.PROPOSAL;blocked->LCM.ISSUES | LCM.REFERENCES | stop | Enforce named rules and unresolved-operation holds before any executable artifact |
