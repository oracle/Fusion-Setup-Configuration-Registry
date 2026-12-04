# Labor Costing Multiplier Reference Lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_labor_multiplier_current_state | Every new-name create/repeat proposal and independent readback | MultiplierName, StartDateActive and proposed period | Current populated FSM export through the documented shared.setup-export.task-level-export workflow for PJF_MANAGE_LABOR_COSTING_MULTIPLIERS; inspect all PJF_LABOR_COST_MULTIPLIER.csv rows from the verified completed package | MultiplierName, StartDateActive, MultiplierNum, EndDateActive; complete unfiltered task data and exact target/process evidence | Before create require zero rows for the exact name across all start dates. After import require exactly one Name plus From Date row and exactly one same-name row; compare decimal value and both dates. Parse native YYYY/MM/DD and blank end; Decimal comparison must ignore display-only trailing zeros | Name absence before create or independently matching row after import, full same-name interval evidence and returned process identity | Failed or incomplete export is unknown, not absence; any existing name blocks create/repeat and requires reconciliation rather than resubmission |
| find_labor_multiplier_references | Existing-row rename/delete/value/date edit requested | Existing name and intended changes | Not applicable to the supported new-name create branch; existing-row operations are held before preparation | No reference read is claimed by this branch | Refuse existing-row operation; do not infer absence of downstream use from the multiplier CSV | Held-operation status and named use classes requiring separate certification | Preserve current row; all three reference classes need a supported independent read before any future existing-row operation |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Declared export | Instruct Codex to invoke the documented shared.setup-export.task-level-export workflow, explicitly requesting populated setup data for PJF_MANAGE_LABOR_COSTING_MULTIPLIERS and the selected target. Use its returned package, process identity and actual status; do not call engine functions or assume a task-specific receipt file exists |
| Export evidence gate | Before using returned rows, verify exact task and target ownership, terminal successful status, populated-export mode, native metadata and complete unfiltered scope. A template, missing binding, warnings, failed process, incomplete result or uncertain coverage is a blocker. Read every business row; never infer absence from partial evidence |
| Supplied names or IDs | Inputs identify proposed scope; they do not prove current target state |
| Coverage | Exact-key search alone does not exclude a same-name overlapping period or downstream references |
| Independent readback | Read through the established owning workflow, require the exact single new row and compare the full pre-import baseline so every pre-existing row remains unchanged; the submitted CSV and process receipt are insufficient |
| Multiple creates | Check all distinct proposed names against one complete baseline before presenting the combined plan; refresh the complete target state before each individual one-row preparation and independently verify each sole addition before the next. A failed read or newly occupied name stops the remaining sequence. |
| Pending import | Submission acceptance is not a resolver result for readback. Wait for the documented status workflow to verify terminal success before requesting the independent export; do not auto-poll or advance another row |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCM.REFERENCES | decision | 4 | reference_lookup | verified->LCM.DESIGN;unresolved->LCM.ISSUES | LCM.DEPENDENCIES | stop | Establish current state and applicable downstream references |
