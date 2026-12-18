# Payables lookup change prerequisites for view 200

- Before showing a preview, confirm the target Fusion environment, trusted
  server, task, signed-in account and privileges. Use guarded REST for REST reads.
- Change a lookup type only when the user asks to update its own Meaning or
  Description. Read the exact lookup type and verify the Core PATCH requirements
  for the signed-in account, language and requested fields.
- For lookup-code changes, read the parent lookup type only to confirm the code
  change is allowed. Verify the active Run Book, CSV import support, CSV format,
  and current values for the exact code, reference set and language.
- Core Data Loader and Task Hook check the exact ZIP before approval.
  Payables checks what each CSV row will change and blocks approval if the
  CSV format or the effect of any row is unclear.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->APLKP.DEFAULTS;unresolved->APLKP.ERROR | APLKP.LOOKUPS | stop | Qualify the Core Lookups PATCH or code FSM route |
