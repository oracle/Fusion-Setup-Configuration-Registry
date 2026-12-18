# Manage Suspense Accounts Defaulting Rules

The blank new UI row and populated export values do not establish universal FSM
business defaults. A baseline Other/Other row is not a source/category default.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Name, JeSourceKey, JeCategoryKey, CcidSegments | No universal default; require requested/resolved business values | Create/update | No | |
| ChartOfAccountsId | Target ledger's resolved ChartOfAccountsId; technical derivation, not a business default | FSM preparation | Reject conflicting explicit target context; do not silently switch ledger | find_suspense_ledger |
| ChartOfAccountsIdTrans | Preserve current specification/baseline; reviewed export is blank; no universal numeric value | FSM preparation | No invented value | |
| LastUpdateDate, LastUpdatedBy, CreationDate, CreatedBy, LastUpdateLogin | FSM-managed; no skill-authored actor, login or timestamp | Every package | No skill-authored audit override | |
| Attribute1..5 and AttributeCategory | Do not validate DFF or invent defaults. Preserve unrequested values; carry explicitly supplied values through transport | DFF supplied or preserved | Only explicit requested value changes | |
| Existing unrequested fields | Preserve current row values under the reviewed operation contract | Update | Only an explicit supported change | find_suspense_row |

Keep audit columns in the standard export shape while delegating their handling
to FSM. Do not interpret database not-null status as a requirement to fabricate
caller values. Empty source DFF values are not a general clearing instruction.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.APPLY_DEFAULTS | step | 40 | apply_default | pass->MSA.ENFORCE_DESIGN;blocked->MSA.HANDLE_ERROR | MSA.CHECK_DEPENDENCIES | stop | Apply only documented technical derivations and preservation; no fabricated audit values or DFF validation/defaults |
