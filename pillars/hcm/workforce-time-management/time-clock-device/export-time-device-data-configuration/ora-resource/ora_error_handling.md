# Export Time Device Data Configuration Error Handling

## Source Basis

- Existing task metadata has no Business Object or authored writable execution contract.
- Developer request, 5 November 2026: add explicit #NULL field-clear input handling without extending the execution route.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Mandatory Restriction Gate blocks an update, field clear or deletion | Report blocked status, the exact source file and heading plus rule or field label, requested effect, and documented supported alternatives. Retain all requested changes and identify those not prepared or executed. For unresolved permission or evidence, report the specific gap. Do not report success or retry through another route; return to the gate only after a supported revised request or the required evidence is available. |
| Execution contract is missing | Report an input-validation and authoring blocker. Do not generate a source archive, request live approval, call Fusion or claim the field was cleared. Obtain the task's registered Business Object and supported writable nullable-field contract before authoring an execution handoff |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETDDC.EXECUTION_BLOCKED | terminal | 20 | terminal | none | none | stop | Return the missing-execution-contract blocker; no mutation or successful completion is authorized |
