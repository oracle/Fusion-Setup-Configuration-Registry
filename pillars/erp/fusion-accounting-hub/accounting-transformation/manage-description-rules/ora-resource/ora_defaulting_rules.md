# Manage Description Rules Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AmbContextCode | DEFAULT | Server-owned root context; omit from direct REST create body. In a Data Loader workbook, prove whether the root key cell must carry DEFAULT for same-file child linkage and whether the loader excludes it from the REST body; blank is not automatically safe | No | resolve_task_contract |
| DescriptionRuleTypeCode | C for every new rule in this task | Use C for create identity and finder binds; omit from direct REST create body and verify C on readback. In a Data Loader workbook, prove whether the root key cell must carry C for same-file child linkage and whether the loader excludes it from the REST body; blank is not automatically safe | No | resolve_task_contract |
| EnabledFlag | true | Root create when omitted and target BooleanYN mapping confirms server Y default; never on omitted PATCH | Yes; preserve explicit boolean |  |
| EnabledFlag for explicitly requested parent-only create | false until the requested children are verified | Only when the user explicitly requests staged creation; never split a complete new-rule request to work around a missing child mapping | Yes; preserve an explicit choice after disclosing partial-load risk |  |
| New row surrogate IDs | Server generated | Omit the rule's own DescriptionRuleId, priority's own DescriptionPrioId, and detail's own DescriptionDetailId on POST | No |  |
| Existing rule ID in a Data Loader priority row | Exact DescriptionRuleId returned by target readback | An explicitly requested child-only change may carry the ID when the registered template accepts it. Confirm parent ownership; do not use this to split a complete new-rule request or claim it bypasses a failing resolver without evidence | No | find_description_rule |
| Existing priority ID in a Data Loader detail row | Exact DescriptionPrioId returned by target readback | An explicitly requested child-only change may carry the ID when the registered template accepts it. Confirm priority ownership; do not use this to split a complete new-rule request or claim it bypasses a failing resolver without evidence | No | find_description_priority |
| DisplayDescriptionFlag | N | Hidden detail server default; omit from client fields | No |  |
| Conditions | Omitted for an unconditional new priority | On PATCH, omission preserves existing conditions. Serialize a clear only on explicit request. | No | |
| UserSequence | No REST default | Child create requires positive integer; no implicit reorder | Yes; require caller value unless disclosed skill proposal is approved |  |
| ApplicationId | No universal default | Resolve an exact supplied application name, short name or ID | Yes; preserve a consistent supplied ID | resolve_application |
| Name | Humanized explicit code or descriptive business intent; follow a clear same-application Description Rule naming pattern when present | Root create omits Name; finish before final required-field validation and preview | No; preserve explicit Name | resolve_description_rule_create_naming |
| DescriptionRuleCode | Normalized explicit Name or business intent; append a checked suffix on collision; at most 30 characters including suffix | Root create omits code; finish before source/condition finder binds and preview | No; preserve explicit code | resolve_description_rule_create_naming |
| Value type and source origin | No universal default | Resolve each new or changed detail from its selected value or source | Yes; preserve supplied input |  |

## Create Naming Procedure

| Input | Derivation | Uniqueness and Preview |
|---|---|---|
| Name and code supplied | Preserve both exactly; validate code against [A-Z0-9_ ]{1,30} and Name length at most 80 | Check both in ApplicationId/DEFAULT/C; an explicit collision blocks |
| Name supplied, code omitted | Uppercase ASCII letters in Name; replace each non A-Z/0-9 run with _, collapse and trim underscores; use RULE if the result is empty | Truncate only the generated stem to fit 30 including any _2, _3 suffix; preserve explicit Name |
| Code supplied, Name omitted | Replace underscores with spaces, collapse whitespace and humanize the result; use supplied business intent when it yields a clearer descriptive Name | Fit the generated Name within 80 and suffix only that Name if occupied; preserve explicit code |
| Both omitted | Require clear business purpose or description-rule intent; derive a readable Name from it, optionally following one clear same-application pattern, then normalize the generated code | Check the generated pair together; use matching numeric suffixes for collisions and reserve accepted values in request order |

Generated candidates are provisional until `resolve_description_rule_create_naming` proves absence over complete target pages and any current-batch reservations. Try the base, then _2, _3 and successive suffixes for a generated code; shorten the stem again for each suffix. Use readable numeric suffixes for a generated Name. Never alter an explicit value, reuse an occupied identity as a no-op, infer intent from unrelated rules, or change an approved preview. Show the final pair and its explicit/generated provenance before submission.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DR.APPLY_DEFAULTS | step | 40 | apply_default | passed->DR.ENFORCE_DESIGN;blocked->DR.HANDLE_ERROR | DR.CHECK_DEPENDENCIES | stop | Only documented create defaults and explicit update preservation |
