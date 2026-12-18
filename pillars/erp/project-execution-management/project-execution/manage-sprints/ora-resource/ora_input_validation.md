# Sprint Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | list, read, plan_create, create, plan_update or update | Operation is unclear | Resolve the intended read, plan or import from the request | Every rule evaluation | |
| New sprint | SprintName, StartDate and EndDate | A required name or date is missing | Supply a name and both planning dates | plan_create or create | |
| Existing sprint | SprintId or exact SprintName. If both are supplied they must identify the same record. | Sprint identity is missing | Supply either the current name or Sprint ID | read, plan_update and update | |
| Proposed changes | At least one of StartDate, EndDate or Description | No proposed field is present | Specify a date or provide a Description | plan_update or update | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| SprintName | Require text containing a non-whitespace character and at most 30 characters. Preserve case and spacing. Reject blank, null and oversized values. | Name supplied | |
| StartDate and EndDate | Require an actual calendar date in YYYY-MM-DD for each supplied date. Reject invalid, blank or null dates. Preserve omission on update for defaulting from the saved sprint. | A date is supplied | |
| Description | Optional. Accept an explicit empty string or text containing a non-whitespace character. On a new sprint, an empty string saves a blank Description. On an existing sprint, an explicit empty string clears it. Retain omission for defaulting. Return unsupported for whitespace-only text or null. Fusion validates Description length during import. | Description supplied for create, plan_create, plan_update or update | |
| SprintId | Accept an exact positive decimal integer identifier of at most 18 digits and retain its digits without floating-point conversion. A new sprint receives its identifier from Fusion. | ID supplied | |
| Request fields | Create accepts either one sprint object or a non-empty sprints list of create objects. Reject both forms together. Validate SprintName, StartDate, EndDate and optional Description for every create record and report its position on failure. plan_create takes one sprint object with those fields. Update and plan_update accept one sprint object with its identity and editable fields. A read accepts only its selector and list accepts no sprint selector or changes. | Every rule evaluation | |
| Operation boundary | Reject standalone import, rename and translation changes before any lookup. A proposed replacement SprintName is a rename, even when a SprintId identifies the existing record. | Request outside the supported operation or field scope | |
| Final create archive | Check the exact archive validated by Data Loader against the verified target template and native CSV contract in SKILL.md. Require its verified SHA-256 to equal the prepared archive digest. Compare all decoded parent rows in request order, including count and exact values. Require empty SprintDesc for an omitted Description on a new sprint or an explicit blank, and the verified saved value for an omitted Description on an existing sprint. Require unchanged metadata and a header-only translation member. | create after the design node returns create_candidate | |
| Final update archive | Apply the same package, metadata and SHA-256 checks as for create. Compare the original requested fields and the freshly verified saved baseline to the final full parent row. Require the unique exact import name of that same SprintId and every preserved value. Require an empty SprintDesc cell for an explicit clear or a preserved null Description. | update after the design node returns update_candidate | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.SPRINT.VALIDATE_REQUEST | decision | 10 | validate_input | valid->PJT.SPRINT.TARGET;invalid->PJT.SPRINT.RETURN_ISSUES;unsupported->PJT.SPRINT.RETURN_ISSUES | none | stop | Validate the requested operation and the fields supplied by the current task request. Accept an explicit empty Description on create, plan_create, update and plan_update. Leave Description length validation to Fusion. Return invalid for missing or malformed fields and unsupported for out-of-scope operations or Description values. |
| PJT.SPRINT.VALIDATE_CREATE_ARCHIVE | decision | 65 | validate_input | valid->PJT.SPRINT.READY_FOR_LOADER;invalid->PJT.SPRINT.RETURN_ISSUES | PJT.SPRINT.DESIGN | stop | Evaluate the Final create archive rule after create_candidate. Return invalid if the exact archive, its template or owner preflight binding is missing or mismatched. |
| PJT.SPRINT.VALIDATE_UPDATE_ARCHIVE | decision | 66 | validate_input | valid->PJT.SPRINT.UPDATE_READY_FOR_LOADER;invalid->PJT.SPRINT.RETURN_ISSUES | PJT.SPRINT.DESIGN | stop | Evaluate the Final update archive rule after update_candidate. Return invalid when the archive or preflight binding differs, or the approved row would target a different ID or replace a preserved value. |
