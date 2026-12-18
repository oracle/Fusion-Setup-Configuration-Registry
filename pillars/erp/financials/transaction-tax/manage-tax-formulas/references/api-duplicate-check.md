> **BOSS execution route:** Use the [existing common-core client procedure](../../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

# API duplicate checks before create

Use the existing common-core BOSS client with assisted instance-metadata interpretation, as in the
other Transaction Tax tasks. No browser/UI fallback and no populated export is
selected for duplicate checking. A missing supported read remains a capability
blocker, not proof of absence. This check is separate from post-load inspection.

For an explicitly regime-scoped ordinary formula:

1. Resolve the exact regime and its ID through the parent TaxSetup contract in
   the same workflow. Verify owner/subscription and Tax dependencies separately.
2. Declare module `ora/erpCore/taxSetup`, resource candidate `taxFormulasView`,
   with logical fields `formula_code: code`, `regime_id: taxRegime.id`,
   `regime_code: taxRegime.code`. Optional diagnostic fields may include `id`,
   `typeCode`, `effectiveFrom`, `effectiveTo`, and `enabledFlag`.
3. Use contract equality on **only** `regime_id` with the verified regime ID,
   `$limit: 100` and complete agent-controlled pagination. Let live metadata prove searchability,
   resolve deployment/locale and construct the GET. Code is not advertised as
   searchable on the inspected target; do not filter it anyway. An exact parent
   regime is a bounded lookup, not a module-wide formula scan.
4. Consume every page in memory and compare the supplied formula code exactly.
   Require HTTP 200, complete pagination, a nonblank code on every returned row,
   and matching returned regime code/ID. Do not restrict by Tax, category, enabled
   state or date: such filters could hide an identity collision.
5. Zero same-code matches across **all owners** in the selected regime proves
   absence for the requested owner in that regime. No formula owner is inferred
   from the associated Tax. If any same-code row is found and its owner is not
   projected, stop for complete owner/key resolution; do not call it a duplicate
   for the requested owner, silently update it, or clear the create gate.

`scripts/check_formula_duplicates.py::assess_absence` implements this local
assessment. Its caller owns the live shared-client request, receipt truth,
parent identity and persistence. Retain origin, timestamp, query regime/key,
contract/metadata hash, page count, row count and match count; do not persist
unrelated formula rows. A JSON receipt alone does not prove a live check.

This conservative code-within-regime check covers the regime component of the
current native six-column parent identity. Oracle's accessible
[26B ZX_FORMULA_B indexes](https://docs.oracle.com/en/cloud/saas/financials/26b/oedmf/zxformulab-6761.html)
also include code, start, enabled flag, owner and regime. A newer 26D/27A table
topic could not be located on 2026-11-26; use the current target template and
live contract as runtime evidence rather than assuming deployed table indexes.
Do not treat Tax/category as additional uniqueness filters.

Generic/blank-regime formulas need a separately confirmed API lookup contract.
This route neither proves their absence nor enables unrestricted scans. A code
match needs owner/key resolution even when an earlier UI search found nothing.
For this create check, fresh API absence replaces the older requirement for a
populated baseline; updates still require complete preservation evidence under
the import contract. Do not create another export to compensate for an API gap.
