# Manage Contract Identification Rules — error handling

Report the affected rule, entity and failed check. Validate the full batch together. On import failure or uncertain completion, preserve the process identifier and logs and reconcile the original request before any retry. After success verify the requested field, remaining header, grouping details, translations and unrelated rules in a fresh exact-task export.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.END | terminal | 50 | terminal | none | CIR.DESIGN | stop | All applicable checks passed |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | A check failed |
