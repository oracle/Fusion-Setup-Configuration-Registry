# Manage Journal Categories Design Enforcement

Oracle behavior source: [26D manual-entry exclusion FAQ](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/what-happens-when-i-set-the-option-to-exclude-a-category-from.html).
REST/source boundaries are documented in ora_reference_lookups.md. Preview and
approval boundaries follow the existing task's FSM route and repository workflow.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Review restriction semantics | Distinguish exclusion from manual entry from journal import and existing-journal visibility. |
| 2 | Review execution route | Retain the declared FSM route; lookup GETs and database documentation do not establish write interfaces. |
| 3 | Verify runtime readiness | Preserve the package contract, apply confirmed task rules and require actual intended business changes before declaring mutation readiness. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Manual-entry exclusion is requested | Blocker |  | Proposed outcome claims that exclusion blocks subledger/third-party imports or removes existing journals | State the documented effect: restrict selection for manual journal creation, while imports and existing-journal review remain available | Correct the plan wording; never silently change the requested flag. |
| A lookup or view is proposed as a write route | Blocker |  | Any request to create, change or remove configuration through the read-only journalCategoriesLOV or a database view, direct SQL changes, or a tenant UI fallback | Reject the proposed write route. Preserve FSM through core.data-loader; the authoring workflow declares no Fusion UI operation | No substitute endpoint or UI execution. |
| A candidate is prepared from the attached export | Blocker | inspect_journal_category_fsm_package | Wrong task/release, changed headers/types, broken translation links or malformed rows | Validate the designated package structure before preparation | Reject or correct only through reviewed source preparation; do not silently discard columns. |
| Existing values or keys are used | Blocker | find_journal_category_in_package | JeCategoryKey is substituted for JeCategoryName or a translation is selected without an exact identity/language match | Preserve distinct identities and all nonrequested translations | No guessed identity mapping. |
| An existing category is updated | Blocker | find_journal_category_for_update | Neither original Name nor original Category Key uniquely matches a baseline category, supplied selectors conflict, or the candidate changes the assigned JeCategoryName | Require an exact, unique match on either original Name or original Category Key; when both are supplied they must resolve to the same category. Retain the internal ID unchanged; do not default Name or convert an unmatched update to a create | Correct selectors or obtain an explicit requested change; never rewrite the internal ID. |
| Category Key override changes an existing category | Blocker | find_journal_category_in_package | The source baseline's JeCategoryName is absent or does not parse with Java Long.parseLong; the inspected entity returns non-updateable for the existing key in that case | Evaluate the exact preserved baseline identifier. Entity source 26.07 lines 758-813 permits existing-key editing only when that identifier parses as a Java long; new-row behavior delegates to the superclass | Do not rename or regenerate the internal identifier to bypass the condition; key override on creation is separate from key editing after creation. |
| Runtime change request or FSM field ownership is violated | Blocker | | The run lacks explicit operation/scope/values and their stated authority, or proposes caller-generated audit/version/seed/language values | Require the runtime change request and delegate the enumerated managed fields to FSM; missing runtime values stop that run | Correct the request or candidate within the confirmed contract; never invent business values or managed-field values. |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_journal_category_fsm_package | Any candidate based on the supplied export | Validated task metadata, header/type contract and relationship integrity | ora_reference_lookups.md |
| find_journal_category_in_package | Exported category or translation identity resolution | Distinct identifier/key, exact language match and retained source fields | ora_reference_lookups.md |
| find_journal_category_for_update | Every existing-category update | One exact, unique match on either original Name or original Category Key; consistent selectors when both supplied; immutable internal ID | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJC.ENFORCE_DESIGN | step | 50 | design_enforcement | compliant->MJC.EXECUTION_GATE;blocked->MJC.HANDLE_ISSUES | MJC.CHECK_DEFAULTS | stop | Enforce the documented restriction semantics, source boundaries and the task's declared FSM execution route. |
