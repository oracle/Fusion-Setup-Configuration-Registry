# Corporate Card Expense Types Mapping Reference Lookups

Scope: EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING. The active workflow selects shared.setup-export.task-level-export for fresh current-data/template evidence and core.fusion-api.rest-api-client for standard-service read-only lookups. Use REST-Framework-Version: 9.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_mapping_template | Before candidate and Task Hook | Complete captured EXM_EXPENSE_TEMPLATE and EXM_CARD_EXP_TYPE_MAP | Exactly one template by BuName/Name; mapping identity adds CardExpenseTypeCode. Create requires absent mapping; update requires one | Exact context and existing business values | Stop; do not switch action or create template |
| resolve_mapping_expense_types | Every effective row | Complete captured EXM_EXPENSE_TYPE and EXM_EXPENSE_TYPE_ITEMIZATION | Each Name/nonblank Name1 matches one type in the selected BU/template. A differing default must match one permitted child of the mapped type in that same context | Verified names and relationship | Stop with field/template; no global or first-match lookup |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_enabled_card_expense_type | Before candidate | LookupType=EXM_CARD_EXPENSE_TYPE and exact code | GET /fscmRestApi/resources/11.13.18.05/genericLookups?q=LookupType='EXM_CARD_EXPENSE_TYPE', then returned same-origin lookupCodes child link | LookupType, LookupCode, EnabledFlag, links, hasMore | Exactly one fixed-type parent; paginate child to completion; exactly one enabled exact code. No guessed set identity or date-active rule | Independent captured code result | Zero missing; multiple ambiguous; unavailable distinct from zero; stop |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Freshness | Require complete evidence from selected environment within one hour, baseline hash, target origin, captured time and source references. Workbook assertions do not prove references |
| Local enforcement | Run scripts/workbook_intake.py::validate_references against actual baseline and independently captured lookup evidence before adapter normalization and again on captured Task Hook context. Never fabricate satisfied prerequisites |
| Source semantics | AMImpl resolves BU in enterprise context, template by OrgId/Name, and expense names by ExpenseTemplateId/name. Name1 resolves only for Y. Exact preflight rejects missing/ambiguous references without relying on unreviewed helper error behavior |
| After approval | Submit the already validated immutable artifact through current core.data-loader. Do not recapture sources during approved submission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCETM.REFERENCES | step | 30 | reference_lookup | success->CCETM.DEFAULTS | CCETM.DEPENDENCIES | stop | Evaluate all three declared resolvers and retain exact results |
