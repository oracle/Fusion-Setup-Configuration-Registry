> **BOSS execution route:** Use the [existing common-core client procedure](../../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

> **Required policy:** Apply [Transaction Tax Identity and Duplicate Validation](../../ora-resource/ora_tax_identity_and_duplicate_validation.md) first. It supersedes any older statement in this file that waives Tax existence checks or defers exact-key duplicate detection to import. Stop when the relevant endpoint or key mapping is unverified.

# Manage Tax Statuses design enforcement

## CSV value precedence

Apply the task's [Explicit CSV values and validation prompts](../SKILL.md#explicit-csv-values-and-validation-prompts) rule. Preserve populated CSV business fields; use lookups to validate or derive only task-controlled identity/mapping fields, and apply defaults only to blank cells. Ask only about a specific failed validation or missing required value, with its row, field, supplied value, and evidence. Do not ask to reconfirm valid CSV data.


Keep the candidate scoped to the exact FSM task. Collect regime, user-supplied Tax, owner, status code, dates, and supported optional controls anew for each request. When the status name is omitted, default it to the exact status code; preserve a supplied name. Validate requested dates against regime and subscription effectivity; verify the exact parent Tax before proceeding. [SRC-FSM-PACKAGE; BOSS regime/subscription views]

## Design Gates

| Gate | When Required | Required Lookup | Resolver | Values Needed | Blocker | Evidence |
|---|---|---|---|---|---|---|
| Task identity | Every candidate | Same-task template metadata |  | `ZX_MANAGE_TAX_STATUSES`, `ObjectShortName`, exact members/headers | Wrong task or mismatched package | SRC-FSM-PACKAGE |
| Regime, Tax, and subscription verification | Every candidate, before ZIP construction | Exact regime, regime-subscription, parent-Tax, and Status identity checks through assisted BOSS metadata procedure under one workflow run | lookup_tax_regime_by_code | Exact regime and intervals, effective subscription, allowed selected owner; Tax must match the exact regime and selected content owner | Missing/unmapped owner, subscription, or date interval blocks. State the requested and allowed dates clearly. | User direction; BOSS regime/subscription/status views |
| Parent relationship | Every create, before ZIP construction | Fresh same-environment REST evidence from the documented regime, subscription, parent-Tax, and owner lookups in `ora_reference_lookups.md` |  | Exact `TaxRegimeCode`; user-supplied `Tax` whose `taxRegime.code` and `contentOwner.id` match the requested regime and selected owner; allowed subscription and owner identity; regime and subscription effective intervals; requested status `EffectiveFrom`/`EffectiveTo` | Block when any lookup is missing, ambiguous, incomplete, or mismatched, the owner is not allowed, or the full requested status period falls outside either regime or subscription effectivity. Use only same-run sanitized receipts; never infer a relationship from a supplied code alone. | Transaction Tax Identity and Duplicate Validation; SRC-BOSS-TAX-REGIMES; SRC-BOSS-TAX-STATUSES; SRC-REST-SUBSCRIPTION-BU |
| Owner eligibility | Every create and update | FSM owner resolver in `TaxStatusServiceAMImpl.importData`; resolve OU EnterpriseId before candidate creation | lookup_enterprise_id_business_unit | Owner type and matching business identifier | Missing/ambiguous owner, EnterpriseId mismatch, or skipped row | SRC-REST-SUBSCRIPTION-BU; SRC-CODE-STATUS-AMIMPL |
| Field support | Every create and update | Exact composite-key lookup and user-authorized update field set |  | For update only: `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, `DefaultFlgEffectiveTo` | Any attempted change to a different field; ambiguous or multiple existing matches | User direction; SRC-CODE-STATUS-AMIMPL |
| Default status date range | When `DefaultStatusFlag=Y` | Existing default status and effective intervals |  | Default period start/end and status period | Overlap or out-of-period date | SRC-CODE-STATUS-EOIMPL |

An existing status with the same regime, tax, code, and owner uses the import alternate key. Exactly one match routes to update, limited to `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`; all other fields must retain their existing values. Zero matches routes to create. Multiple matches or unresolved identity block. Physical deletion is not established. [User direction; SRC-CODE-STATUS-AMIMPL; SRC-CODE-STATUS-EO]

Before any Data Loader call, inspect the selected current Run Book and resolve its `Manage Tax Statuses` task context. Use an exact matching Data Loader task bound to `ZX_MANAGE_TAX_STATUSES`; prefer Open when available, otherwise accept the exact Completed Data Loader task. Completed status alone does not block Data Loader use. If a same-name Manual task is Open and the exact Data Loader task is Completed, use the Data Loader task. Stop only when the Data Loader task is absent, its task context is unbound or mapped to another task code, or matching Data Loader tasks are ambiguous. Do not ask the user to create, reopen, or activate a task solely because it is Completed. Never substitute direct REST, browser actions, or a one-off override.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| MTS.DESIGN | step | 8 | design_enforcement | pass->MTS.DEPENDENCY;blocked->MTS.ERROR | MTS.DEFAULT | stop | Enforce task identity, owner relation, status key, date/default controls, and field-specific create/update disposition; require fresh exact regime, regime-subscription, and status BOSS reads under the same workflow run, date containment within regime/subscription effectivity, and BU first-party profile mapping plus EnterpriseId resolution where applicable. Require parent-Tax verification before Status creation. |
