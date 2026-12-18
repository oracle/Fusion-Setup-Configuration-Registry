# Design enforcement

## Mandatory Restrictions

Source: user-directed enforcement of existing update, field-clearing and deletion restrictions, 5 November 2026.

Apply these Design Rules at the skill's Mandatory Restriction Gate, before preparing a payload, DAT, CSV, ZIP, approval preview or provider handoff, and again on resume or changed intent. This is a pre-execution policy check, not a new execution route or permission. Keep existing release-first lookup order and stage-specific evidence requirements. Resolve conditional restrictions only through their already declared lookups; missing evidence blocks the affected preparation, not an otherwise permitted evidence read.

Cite the exact underlying operation or field rule by file, heading and rule/field label; this general policy alone is not the source of a product prohibition. Use the Restriction Sources below and the selected task's declared provider contract. Preserve explicitly supported exceptions, user choices, usage-review approvals and valid field clears. Do not turn a permitted conditional action into a blanket prohibition.

## Restriction Sources

| Source | Restriction Authority |
|---|---|
| ../SKILL.md#csv-export-import-and-validation-workflow | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ../SKILL.md#ess-execution-generate-data-dictionary-time-attributes | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ora_design_enforcement.md#design-rules | Existing task-specific field and operation rules; identify the applicable original row |
| ora_input_validation.md#required-groups | Existing required groups for the selected operation and field |
| ora_input_validation.md#field-validation | Existing field validation for the selected operation and field |
| ora_error_handling.md#refusal-rules | Existing refusal rules for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Validate task inputs | Include Payroll Time Type is valid or receives the documented default. |
| 2 | Apply LDG scope | Use All LDGs when no LDG input is supplied, without asking a scope question. A supplied specific LDG implies specific scope unless it conflicts with explicit all scope. |
| 3 | Resolve LDG selection | For all LDGs, set display.attribute4.value to null. For a specific LDG, resolve one current LOV ID. |
| 4 | Produce ESS preview | Show only the target environment, business Job name, Include Payroll Time Type as Yes or No, Legislative Data Group display name or All LDGs, applied defaults, and Schedule: Immediately, once. For defaulted scope, show All LDGs (default); for a specific LDG, show its resolved display name without its internal ID. Keep the complete validated request internal and bind approval to that exact request. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Every ESS request | Error | | The job definition, application, product, immediate-only schedule, or resolved argument mapping differs from the verified task contract | Rebuild the request from the verified contract | Yes |
| Every ESS preview | Error | | Job, Include Payroll Time Type, or Legislative Data Group is not visibly shown in the preview | Re-render the preview with all three required fields before requesting approval | Yes |
| Every ESS preview | Error | | Raw JSON, payload fields, Scheduler arguments, job-definition URI, application/product codes, internal IDs, approval hashes, or links to technical request artifacts are exposed to the end user | Re-render a business-only preview while retaining the exact validated request and approval binding internally | Yes |
| Scope is specific, explicit or inferred | Error | resolve_legislative_data_group | The selection does not resolve to exactly one current LOV ID | Select one current Legislative Data Group from the available LOV options | Yes |
| Scope is all, defaulted or explicit | Error | | display.attribute4.value is not null, submit.argument4 is missing, or its value is not JSON null | Rebuild the all-LDG request with null display.attribute4.value and submit.argument4 present with paramType STRING and JSON value null | Yes |
| Immediately before live ESS submission | Error | | The target environment or any editable request value changed after preview, or explicit approval for that exact preview is absent | Revalidate and show a new preview before requesting approval | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_legislative_data_group | Scope is specific, explicit or inferred | Current matched Legislative Data Group ID | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDL.DDTA.ESS_PREVIEW | decision | 40 | design_enforcement | preview-ready->TDL.DDTA.APPROVAL_GATE;blocked->RETURN_ISSUES | TDL.DDTA.RESOLVE_LDG | stop | Every resolved ESS request |
