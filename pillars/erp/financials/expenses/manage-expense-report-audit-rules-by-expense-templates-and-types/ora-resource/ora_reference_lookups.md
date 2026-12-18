# Template and type assignment references

Apply the assignment skill's declared UI/export preparation and
[reference evidence contract](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_reference_lookups.md).
The developer selected those verified observations as named local task-context
authority. Preparation must perform the governed Core active-BU read, full UI
history and separate uncommitted selector assessment, and fresh native
reconciliation before this node. No public composite endpoint is invented.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_template_type_assignment_context | Every assignment request | Current-request verified UI/export context from the assignment workflow, with raw UI bytes, exact active BU Core response, current times and validated native snapshots | Apply assignment_workbook.prepare_workbook_model through the assignment skill; exact EXPENSE_TYPE parent Name and BU must be selectable, history complete and native values consistent; preserve actual shared-package task/hash provenance | Verified composite parent, BU, history and choice provenance; no UI indexes as IDs | Block missing, stale, ambiguous, partial or inconsistent evidence; no waiver or stale fallback |
| verify_template_type_definition_context | Every definition request | Developer-approved current-request FSM UI/export evidence defined in references/definition-workflow.md; current Core active-BU, monetary-currency flags and EXM_AUD_EXP_TYPE_PERIOD reads, raw capture bytes and exact baseline hash | Apply reference_catalog.catalog; require same target/request, complete provenance within one hour, exact BU/template/type dependencies, unique currency and period choices, full native-parent/UI inventory agreement and observed Edit eligibility | Current exact definition choices and edit_allowed observations; no stored customer defaults or UI IDs | Stop on absent, stale, incomplete, ambiguous or conflicting evidence; classify service failures separately from invalid values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TYPE_ASSIGN_REFERENCES | step | 3 | evaluate_result | success->TYPE_ASSIGN_DESIGN;failure->TYPE_ASSIGN_ERRORS | TYPE_ASSIGN_INPUT | stop | Assignment mode; classify supplied current-request verified UI/export reference context |
| TYPE_DEF_REFERENCES | step | 8 | evaluate_result | success->TYPE_DEF_DESIGN;failure->TYPE_ASSIGN_ERRORS | TYPE_DEF_INPUT | stop | Definition mode; verify_template_type_definition_context must pass |
