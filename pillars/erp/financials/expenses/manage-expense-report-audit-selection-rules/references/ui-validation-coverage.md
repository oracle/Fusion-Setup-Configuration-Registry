# Setup UI validation and pre-import protection

Reviewed 2026-11-13, CodeSearch branch `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`. This is source-backed coverage, not release-matched live import qualification. The selected environment package reports 27B; equivalence to that deployment remains a required gate. The live Create page was inspected separately; no Save or invalid-record submission was performed.

| UI field or rule | Evidence and behavior | Pre-import enforcement |
|---|---|---|
| Name | UI binding validator, mandatory model attribute, 60 characters and unique identity | Intake requires exact nonblank identity, length, no duplicate request identities. Baseline gate blocks create collisions and missing/ambiguous updates. Renaming remains unsupported. |
| Description | Binding validator; model precision 240 | Intake checks length; blank update preserves saved value. |
| Random criterion | Checkbox controls percentage and two ignore options | Required positive finite percentage when Yes. Both exclusion choices map Yes/No to Y/N. New dependent input while No/blank is rejected. |
| Percentage bounds | EO CompareValidationBean requires >0, no upper bound declared | Positive finite decimal; no invented 100 ceiling. |
| Amount criterion | Amount and currency required/enabled when flag is true; currency converter | Positive finite amount and exact enabled monetary currency from fresh complete environment list. Resulting retained currency is also checked. Converter display/rounding is not silently reproduced. |
| Required receipts, missing image, policy violations, audit list | Four independent BooleanYN controls | Exact Yes/No or canonical Y/N; no inferred blank-to-No conversion. |
| Age criterion | UI integer converter; EO positive validator and conditional requiredness | Positive whole days in both workbook parser and task runtime. Fractions, zero, negative, NaN and infinity are rejected. |
| Employment status | Flag enables radio group; stored lookup code and UI default BOTH | Exact reviewed codes/labels. Explicit choice required when enabled; no silent import default. New values while inactive are rejected. |
| Confirmation-page labels | Four inputText binding validators; each precision 80 | All four remain optional text, not Boolean criteria; each limited to 80 model characters. |
| At least one criterion | EO expression includes common and later/UI-only criteria | A create requires at least one of the eight supported workbook criteria. Updates validate merged saved state. A rule relying only on unsupported/UI-only criteria is blocked for separate qualification, rather than guessed or silently changed. |
| Editing assigned rules | Bean disableEdit when assignment status=1; AM returns 0 unassigned, 1 past/current, 2 future-only | Update requires fresh reviewed status. Status 1 blocks. Status 0/2 may proceed with verified UI-only preservation. Missing assignment rows in a CSV are never proof of status 0. |
| Keyword flag, lookup and score | UI-only: lookup/score required when enabled, score >0, eligible lookup list; default score 85 only when null | No guessed CSV columns. Unsupported input rejected. Updates require separate UI-only preservation evidence; CSV reconciliation alone cannot prove preservation. |
| Automatic auditor assignment | Controls commented out in reviewed page | Outside selected workbook input; not promoted as UI requirements. |

## Mandatory command

```text
python3 scripts/validate_pre_import.py <saved.xlsx> --baseline <fresh-same-task.zip> --references <fresh-ui-catalog.json> --environment <environment> --ui-evidence <reviewed-ui-evidence.json>
```

The read-only gate reparses the saved values, independently of Excel validation and formatting. Any invalid input blocks the whole workbook. Success is `status=validated`, `ready_for_import=false`, `rows_released=0`; it confirms the listed checks only and produces no package, captured records, approval or live request. Continue through every applicable resource rule, exact-package validation and the active Run Book/Data Loader workflow. Do not treat this gate as a general substitute for Oracle validation or current host-contract qualification.

UI evidence is prepared and independently reviewed through the declared read-only authoring/reference workflow, never inferred from workbook contents or accepted as a customer override. It must include:

- `schema_version=1`, exact `task_code`, `environment`, timezone-aware `captured_at` within one hour and a reviewed `evidence_ref`.
- SHA-256 bindings `workbook_sha256`, `baseline_sha256`, `references_sha256` for the exact saved files. Any edit invalidates evidence and prior approval.
- `baseline_current_and_complete=true` only after the fresh complete same-task export has been verified. The baseline's ProcessEnv must match the selected environment (exact name or its HTTPS Fusion test origin).
- `rules`: one unique entry for each updated name, with exact `name`, integer `assignment_status` (0, 1 or 2), `ui_only_preservation_verified=true` and `evidence_ref`. Verify assignment state from the setup UI or a separately qualified complete source, including past assignments. Unknown status blocks. This file records reviewed facts; it is not a new role/permission or an override mechanism.

All evidence and diagnostics belong in the untracked project workspace, never the reusable customer skill. No secret, token or customer population is shipped. The helper reads these files locally and makes no external calls.

## Source register

Paths below identify files in the reviewed source branch. Full internal source URLs belong only in the restricted project evidence, outside the customer package:

- `fusionapps/fin/components/payables/exm/audit/setup/ui/public_html/oracle/apps/financials/expenses/audit/setup/ui/page/AuditRuleSet.jsff`: identity/description lines 20–38; random/ignore 47–84; amount/currency 93–123; age 150–169; status 172–192; keyword 202–238; confirmation 327–365; Save/Done edit guards 401–427.
- `fusionapps/fin/components/payables/exm/audit/shared/model/src/oracle/apps/financials/expenses/audit/shared/model/entity/AuditRuleSetEO.xml`: Name mandatory/length 103–112; Description 123–129; numeric positivity 176–184, 259–267, 393–401; confirmation precision 552/570/588/606; conditional requiredness/criterion and keyword validators 1150–1291. The EO age attribute is decimal; whole-day enforcement specifically comes from the UI integer converter.
- `fusionapps/fin/components/payables/exm/audit/setup/ui/src/oracle/apps/financials/expenses/audit/setup/ui/bean/AuditSetupBean.java`: lines 118–122 assignment-based edit/delete status; 144–150 delegates save; no additional selection-specific numeric ceiling inferred.
- `fusionapps/fin/components/payables/exm/audit/setup/model/src/oracle/apps/financials/expenses/audit/setup/uiModel/applicationModule/AuditRuleAMImpl.java`: lines 244–261 assignment status semantics. No client date calculation substitutes for its server-derived status.
- [LOV contracts](ui-lov-contracts.json) retain exact source-backed status codes and currency criteria. [Qualification gaps](qualification-gaps.md) retain deployment, import, resolver and preservation limits.

The workbook has stricter intake policies where stated: explicit dependent selectors, explicit status, no ambiguous normalization/clears and no unknown criteria. These are deliberate skill safeguards, not claims that every such input is rejected identically by the Fusion server. Currency precision/display rounding, locale conversions and assignment-date timezone calculation are not guessed. Unsupported or unverified behavior remains blocked at the owning qualification gate.
