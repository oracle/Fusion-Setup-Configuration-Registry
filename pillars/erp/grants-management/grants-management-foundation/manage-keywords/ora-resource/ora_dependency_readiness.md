# Keyword Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| baseline | Complete keyword identity and values | Yes | Create absence or Update identity/preservation | Lookup | Exact scoped result from find_keyword_by_exact_name | find_keyword_by_exact_name | Unknown state cannot authorize a Create or replacement Update | No technical input required from user; implementation owner completes the declared read | Exact identity or verified absence and full before-state |
| native_contract | Native FSM task package and applicable key checks | Yes | Automatic Create/Update preparation | Verify | Completed owner-supplied native package, complete baseline and operation-specific proof where required by Native Preparation Scope | verify_keyword_fsm_contract | Catalog CSV support alone cannot verify the current package or resolve uncertain Name matching | Implementation owner obtains the authorized native acquisition and any required operation-specific proof | Verified package and applicable key evidence or the precise unresolved facts |
| KWD.CREATE_LANGUAGE | Target language catalog and source code | Conditional | Create needs a native code or verification of generated rows | Lookup in preparation | Selected Fusion target | resolve_create_languages | Identifies installed languages and source code when needed | Hold dependent preparation or verification on incomplete evidence | Catalog and qualified package strategy |

Project binding, required Run Book, offering/task availability and privileges are checked by the invoking FSCR and Data Loader workflows. Do not copy the alternative FBDI offering-status check, adapter lookup or pending-row window into the FSM prerequisites. No related setup or association is created by this task.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| KWD.DEPENDENCIES | decision | 40 | resolve_dependency | satisfied->KWD.NATIVE;blocked->KWD.RETURN_ISSUES | KWD.INTENT | stop | Eligible Create/Update branch only; require complete baseline and routed target/task/access evidence; qualification itself is evaluated at KWD.NATIVE |
