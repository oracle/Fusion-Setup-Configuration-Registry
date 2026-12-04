# Merchant code design gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and references | Validate workbook, exact task type, complete destination identities and lookup checks |
| 2 | Preservation | Bind fresh template/current-export hashes, release/environment, selected identity and retained fields |
| 3 | Preview | Build deterministic ZIP, review exact CSVs and evaluate core immutable source before approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any candidate | Blocking | resolve_merchant_references | Incomplete, stale, cross-environment, missing or ambiguous references | Refresh or correct exact input | Yes |
| Untouched seeded-code import | Blocking | | Existing row is absent from the current FSM export | Unsupported: stop; never synthesize CSV, reinterpret as create, use browser writes or execute a direct PATCH | No |
| Lookup-type labels | Blocking | | Parent Meaning/Description and Lookup Types input are outside this code-only skill | Reject the sheet and normalized parent-label inputs; keep parent CSV members header-only and report unsupported scope | No |
| Existing code text update in FSM | Blocking | | Complete installed-language evidence or retained translation ownership is missing, inconsistent or ambiguous | Follow references/export-backed-text-updates.md: update only supplied text in the unique source and inherited rows; preserve independent groups and SourceLang; verify fresh export after import | Yes |
| Other lookup type fields, DFFs, independent translation authoring or delete | Blocking | | Requested values outside this workbook and verified serializer scope | Only parent Meaning/Description have a separate guarded stage; explain every other exact route gap and do not drop user intent | No |
| Permissions | Blocking | | System code create, or seeded Extension enable/date/tag edits disabled in ordinary admin UI | Correct scope; service validation bypass does not grant authority | No |
| Core submission | Blocking | resolve_merchant_preflight | No active Run Book, source capture, complete task results or current contextual approval | Follow core Data Loader | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_merchant_references | Before candidate preview | Complete fresh type/view/set/code evidence | ora_reference_lookups.md |
| resolve_merchant_preflight | Before submission | Active project, immutable source and core preview | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC_DESIGN | step | 5 | design_enforcement | success->MCC_GATE | MCC_DEFAULT | stop | Candidate and source evidence must pass every applicable gate |
