# Memo line create policy

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Compare the request and candidate | Check every parent, type, optional choice, translation and revenue assignment |
| 2 | Check create-only scope | Require fresh qualified absence for all keys and disclose any concurrent change |
| 3 | Preview | Identify defaults, dates, unsupported fields and downstream accounting implications |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create request | Blocker | | Any matching key, unknown visibility, unexpected record or missing requested child | Stop before handing the candidate to Data Loader | Rebuild after resolving the discrepancy |
| Reference account supplied | Blocker | resolve_memo_line_references | Ledger, BU or segmented revenue account cannot be positively matched | Present the target combination and verify it is valid for that BU and ledger | Explicit business correction |
| Revenue Management exclusion or extension supplied | Blocker | | No corresponding writable target template attribute or deployed context/segment evidence | Surface the exact field in the preview blocker. The observed export omits the exclusion field | Only an evidenced mapping or an explicit change of request |
| Setup accounting scope | Information | | None | A memo line revenue account contributes to AutoAccounting when the setup uses that source. Keep downstream changes separate | No automatic dependent changes |
| Debit memo reversal usage | Information | | None | Oracle uses its predefined memo line for the reversal process. Creating a REV line alone does not select it for receipt reversal | No seeded-line replacement |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_memo_line_references | Reference accounts or rules requested | Matched values and effective target context | ora_reference_lookups.md |

[Revenue accounts and memo lines](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/revenue-accounts-and-memo-lines.html) · [Debit memo reversals](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/debit-memo-reversals.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SML.DESIGN | decision | 80 | design_enforcement | passed->SML.GATE;blocked->SML.ERROR | SML.READINESS | stop | Validate candidate scope and requested behavior against the resolved template and references |
