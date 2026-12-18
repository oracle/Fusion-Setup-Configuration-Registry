# Cross-Validation Rules Reference Boundaries

## Lookup Policy

No task-owned lookup is required or executed for this FBDI import. The developer explicitly delegated entire-data validation to FBDI on 2026-11-24. This file has no lookup definitions and no Task Nodes. Do not query COA, segment/value/hierarchy metadata, audit policy or existing rules as prerequisites, and do not ask for substitute confirmations/evidence.

Core Data Loader still owns its mandatory registered FBDI business-object/adapter identification, environment/authentication and Run Book binding. Those operations remain in the core workflow and are not duplicated as task lookup nodes. Do not invent endpoints or invoke an alternate service.

Public Oracle EDM documentation explains schema meaning only; it is not target-environment evidence. No SQL or database access is introduced. Source codes remain supplied input and are not relabeled independently verified.

## Sources

Developer instruction to skip task data validation; existing core.data-loader native FBDI route. [Oracle 26D import processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-cross-validation-rules-import-data-is-processed.html) defines the server-side validation/import process.
