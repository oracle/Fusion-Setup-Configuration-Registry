# Product-code reference lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_product_code_references | Before generating the workbook and before candidate preflight | Selected configured environment; EXM_MC_PRODUCT_CODE as the task's seeded anchor; requested product-code lookup types | Core GET /fscmRestApi/resources/11.13.18.05/genericLookups; exact LookupType query for the anchor; ModuleId query using the returned anchor module; follow returned same-origin lookupCodes child links with expand=lookupsDFF; core GET /fscmRestApi/resources/11.13.18.05/setIdSets | LookupType, ViewApplicationId, ModuleId, CustomizationLevel; code identity, Meaning, Description, EnabledFlag, dates, DisplaySequence, Tag, CreatedBy; expanded DFF identity SetId; SetCode, SetId, SetName; offset, count, hasMore | Complete pagination; exact type/view identity and module; unique set code/ID; exactly one expanded code identity; fresh evidence no older than one hour; requested custom types require explicit product-code scope | Environment dropdown options, type/view/module, code existence, retained values, configuration level, reference set identities | Missing anchor, incomplete population or ambiguity blocks; a requested type must already exist; lookup-type mutations are unsupported. Missing code is new only in a complete selected-type population |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Dynamic choices | Regenerate all lookup-dependent dropdowns from the selected environment for each intake. Yes/No is the fixed EnabledFlag enumeration, not a lookup. Never ship an environment-populated workbook as the portable asset |
| Package omission | The shared importer/exporter can omit untouched seeded rows. A missing export row does not establish absence. Use complete live code populations before create/update classification |
| Scope | The task is routed in EXM/APPLICATION search mode. Module membership alone does not prove a lookup is a product-code type. Require explicit custom product-code scope and route other lookup requests to their own tasks |
| Set resolution | Import resolves SetCode through the reference-set resolver; missing sets can remove rows with a warning. Validate every set before preview; verify rows after import, not merely process completion |
| Failures | Successful zero/multiple matches are input/dependency issues. Auth, transport, API and pagination failures are unavailable evidence. Do not replace them with empty options or stale snapshots |
| Task Hook | Use captured reference evidence only; no recursive export, lookup refresh, workbook generation or submission |

Sources: SRC-PUBLIC-LOOKUPS, SRC-PUBLIC-SETS, SRC-CODE-00, SRC-CODE-04, SRC-CODE-07, SRC-CODE-08, SRC-CODE-12, SRC-CODE-14. See references/evidence.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPC_LOOKUP | step | 3 | reference_lookup | success->CPC_DEFAULT | CPC_DEP | stop | Evaluate resolve_product_code_references against complete captured destination evidence |
