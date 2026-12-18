# Keyword Defaults and Preservation

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Name | No default; preserve exact spelling/case and all leading/trailing spaces; no trimming; design owner rejects only whitespace-only Names | Every request | No | |
| From Date | Explicit supplied valid calendar date; no assumed FSM current-date default | Create | No | |
| Description and To Date | No invented description or sentinel date; optional absence retained as business presence until qualified native serialization | Create | No | |
| Omitted update fields | Preserve the saved value from the complete verified baseline; overlay only explicitly requested supported replacements | Update | No | find_keyword_by_exact_name |
| Date serialization and field presence | Use the actual qualified native FSM contract; no borrowed FBDI format, blank preservation token or textual null sentinel | Create/Update source preparation | No | verify_keyword_fsm_contract |

The UI initializes a new From Date to its current date. That observation does not establish an FSM importer default. An omitted update field must never acquire a create-time default. Explicit optional empty/null update intent is a clear request, not omission, and remains outside qualified automatic scope. A valid resulting date pair must be checked after baseline overlay and before native serialization. Task rule results cannot rewrite an already approved archive.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| KWD.DEFAULTS | step | 60 | apply_default | prepared->KWD.DESIGN;blocked->KWD.RETURN_ISSUES | KWD.NATIVE | stop | Preserve input presence and complete Update baseline; no invented create values; pass resulting business row and native contract to design checks |
