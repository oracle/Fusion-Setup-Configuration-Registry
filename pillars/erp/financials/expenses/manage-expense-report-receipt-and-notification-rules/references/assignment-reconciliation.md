# Verify an ended receipt assignment

After the approved FSM submission completes, use the governed Data Loader and
Run Book records to verify the task code, target environment and enterprise,
ProcessId, submitted ZIP SHA-256, terminal status, and completion timestamp.
Retrieve a fresh same-task FSM export and retain its SHA-256 and export time.
Record the business date used by the destination export filter. Escalate a
warning or failure through the normal import workflow before using this path.

If a targeted ended assignment is absent from the fresh export, an authorized
implementor opens the exact receipt rule in Setup and Maintenance. Choose
**All Rule Assignments**, clear other filters, and read the matching row. Record
the exact rule name, business unit, original start date and displayed end date,
and preserve the original UI evidence alongside the observation record. When
the source is ambiguous or the row is absent, report verification as incomplete.

The operator or workflow owner supplies two JSON records from those independent
sources. The adapter validates consistency and package digests. The governed
run record and operator are responsible for provenance and for recording the UI
date in the destination business context.

| Record | Fields |
|---|---|
| Import completion | schemaVersion: receipt-fsm-completion-v1, taskCode, environment, enterprise, processId (positive digit string), status: COMPLETED, candidateSha256, completedAt, exportedAt, exportBusinessDate (calendar date), exportSha256 |
| UI observation | schemaVersion: receipt-assignment-observation-v1, taskCode, environment, enterprise, processId, candidateSha256, observedAt, view: All Rule Assignments, rows |
| Each observed row | ruleName, businessUnit, ruleSetType: RECEIPT, startDate, endDate |

Use offset-aware ISO timestamps and ISO calendar dates for the records.
Supply the environment name from the trusted import record. It must match the
fresh export's ProcessEnv. The baseline, submitted candidate, and fresh export
must carry the same ProcessEnv and ProcessRelease metadata. Use new, distinct
output paths for any adapter report or generated artifact. The
export and UI observation must follow completedAt. The UI evidence must match
the expected exact rule, BU, start date and requested end date. Use it only for
a row absent from the export and an end date no later than exportBusinessDate.

Run the task's standard command with the evidence flags:

```text
python3 scripts/fsm_task_adapter.py reconcile --baseline BEFORE.zip \
  --candidate SUBMITTED.zip --blueprint BLUEPRINT.json \
  --requirements REQUIREMENTS.json --export FRESH.zip \
  --import-completion COMPLETION.json --assignment-evidence OBSERVATION.json
```

Omit the two evidence flags for the standard export-only path. Regular comparison
and checks for unrelated rows still apply. The UI evidence verifies only a
targeted update that changes the end date and whose assignment has the supported
receipt package shape. An open-ended create must have a blank end date in both
the candidate and the fresh export. Neither verification changes the ZIP bytes.
Record the JSON result and mark
the assignment verified only when all requirements pass.
