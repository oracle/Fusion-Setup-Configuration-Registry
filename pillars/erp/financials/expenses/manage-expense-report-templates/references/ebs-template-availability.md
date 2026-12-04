# EBS template availability and Fusion lifecycle

## Supported behavior and limits

Fusion template `StartDate` and `InactiveDate` are supported lifecycle fields.
They are not verified equivalents of the independent EBS
`WEB_ENABLED_FLAG` and `MOBILE_ENABLED_FLAG` controls. The inspected Fusion
setup entity and FSM service view expose neither channel flag. A template
being within its effective period does not prove that every user or client can
access it; BU, security, type availability and client behavior still matter.

| Source intent | Target handling |
| --- | --- |
| Template lifecycle dates | Map to workbook `start_date` / `inactive_date` through the existing date validation and fresh-baseline FSM route. Confirm source date meaning; WHO creation timestamps are not effective dates. |
| Preserve an independent web or mobile restriction | No verified import field or supported equivalent route was established. Keep the source requirement and block progression. |
| Both flags N | Do not automatically inactivate the template. That changes lifecycle semantics and can affect historical-date selection; it is not proven preservation of the two restrictions. |
| Both flags Y, mixed flags, or other nonempty codes | Do not infer an unrestricted target or treat the values as empty. Retain issues until supported behavior or an explicit scope change is established. |
| Disable receipt scanning on mobile | `EXM_MOBILE_DISABLE_SCAN` controls scanning, not template availability. It cannot resolve either EBS flag. |

The intake helper emits `unsupported_channel_availability` for nonempty flags.
Generic `value_maps`, including mappings to descriptions or dates, cannot resolve
these issues. Target date overrides do not clear them. A user-authorized exclusion
can still be recorded under the existing exclusions contract, but records a
requirement change, never successful migration of the restriction. Do not create
that decision when the user has required source behavior to be preserved.

A separately approved lifecycle redesign may use the existing date fields. It
must specify actual effective dates and acknowledge changed behavior, satisfy
start <= inactive date, pass baseline/schema checks and the normal Run Book/import
workflow. Do not choose yesterday, today, or an empty date as an inferred solution.
There is no new external execution route in this reference.

## Evidence reviewed 2026-11-02

The [Oracle Financials documentation landing page](https://docs.oracle.com/en/cloud/saas/financials/index.html)
resolved to release **26D** during this review. The
[26D expenseTemplates REST contract](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-expensetemplates-get.html)
documents StartDate, InactiveDate and an org/date finder, with no per-template
web/mobile enable attributes. The
[26D mobile scan profile documentation](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/disable-the-scan-option-on-mobile-expenses.html)
limits that profile to the Scan option. Neither document declares an FSM mapping
for the EBS channel flags.

Oracle CodeSearch was read through authenticated external Chrome after direct
HTTP redirected to IDCS. Project: `SOURCE-SNAPSHOT-a832b44f25f2`.
This is development-source evidence, **not verification of the target pod build**
or a claim that all Fusion releases lack such a feature.

- Setup ExpenseTemplateEO.xml, lines 342–493 (`SOURCE-SNAPSHOT-a832b44f25f2/fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/model/entity/ExpenseTemplateEO.xml:342`): lifecycle columns and start/inactive ordering validation; no channel attributes in the inspected entity.
- FSM expenseTemplateService ExpenseTemplateVO.xml, lines 113–126 (`SOURCE-SNAPSHOT-a832b44f25f2/fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseTemplateService/view/ExpenseTemplateVO.xml:113`): StartDate and InactiveDate map to that entity; no channel attributes in the inspected view.
- REST ExpenseTemplateVO.xml, lines 217–230 (`SOURCE-SNAPSHOT-a832b44f25f2/fusionapps/fin/components/payables/exm/shared/common/expenseService/src/oracle/apps/financials/expenses/shared/common/expenseRest/view/ExpenseTemplateVO.xml:217`): exposes lifecycle dates, not channel switches.
- Expense service ExpenseTemplateVO.xml, lines 29–49 (`SOURCE-SNAPSHOT-a832b44f25f2/fusionapps/fin/components/payables/exm/shared/common/expenseService/src/oracle/apps/financials/expenses/shared/common/expenseService/view/ExpenseTemplateVO.xml:29`): returns dates and matches assignment BU; this SQL alone does not prove how mobile consumers filter dates.
- Receipt-entry ExpenseTemplateVVO.xml, line 18 (`SOURCE-SNAPSHOT-a832b44f25f2/fusionapps/fin/components/payables/exm/entry/receiptBased/model/src/oracle/apps/financials/expenses/entry/receiptBased/uiModel/view/ExpenseTemplateVVO.xml:18`): uses inclusive date comparisons against the bound expense date, or current date, plus available non-itemization-only types. Inactivity is therefore not evidence of a universal channel deny control.
- AllExpenseTemplateVO.xml, lines 23–31 (`SOURCE-SNAPSHOT-a832b44f25f2/fusionapps/fin/components/payables/exm/entry/receiptBased/model/src/oracle/apps/financials/expenses/entry/receiptBased/uiModel/view/AllExpenseTemplateVO.xml:23`): returns dates without a lifecycle predicate in this query, reinforcing the need to check the consuming route rather than claim all clients filter identically.

Exact uppercase and camel-case flag searches under `payables/exm` returned no
matches in that project. Negative search results corroborate the inspected
contracts but do not prove absence throughout Fusion. To enable preservation in
the future, obtain a release-specific supported target control, its semantics,
export/import schema and execution route, then add mapping and behavioral tests.
Until then this skill must not claim the restrictions were migrated.
