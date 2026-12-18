# Terms and Conditions Dependencies

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MTC.CREATE_LANGUAGE | Target language catalog and source code | Conditional | Create needs a native code or verification of generated rows | Lookup in preparation | Selected Fusion target | resolve_create_languages | Identifies installed languages and source code when needed | Hold dependent preparation or verification on incomplete evidence | Catalog and qualified package strategy |
| MTC.BOUND_BASELINE | Bound project, environment, exact task and complete authorized export | Yes | Before acquisition and reconciliation | Verify | Owning task export workflow | mtc_native_package | Task and acquisition scope establish valid row and destination evidence | Resolve context or permissions through the owner | Task identity, template and baseline |
| MTC.PARENT | Exact category and term identities | Yes | Before package preparation | Verify | Complete saved baseline and validated requested rows | mtc_saved_rows | Same term name can occur in multiple categories | Resolve the intended parent before continuing | Category and term keys |
| MTC.PRESERVATION | Complete saved translation rows and links | Yes | Matched update | Verify | Exact saved rows from the complete native baseline | mtc_saved_rows | Establish which language rows must be preserved | Hold a missing or ambiguous baseline. Verify preservation after import | Language, SourceLang and saved text for each row |
| MTC.OWNER | Native FSM readiness and Run Book binding | Yes | Before task-routed load | Verify | Owning Data Loader and Run Book workflows | | Approval must bind the intended target and final archive | Have the workflow owner resolve a readiness or binding failure | Route and Run Book context |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTC.DEPENDENCIES | decision | 30 | resolve_dependency | ready->MTC.DESIGN;blocked->MTC.ISSUES | MTC.BASELINE | stop | Verify task identity, native readiness, row dependencies and destination evidence appropriate to the current step |
