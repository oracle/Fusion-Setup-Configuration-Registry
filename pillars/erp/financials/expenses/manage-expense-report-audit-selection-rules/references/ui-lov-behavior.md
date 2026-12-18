# Setup UI LOV behavior

Reviewed on 2026-11-13 in CodeSearch branch `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`. The machine-readable companion is [ui-lov-contracts.json](ui-lov-contracts.json). Source mappings qualify product semantics; current environment populations, translations, edit eligibility and target release still need live workflow verification.

| Setup control | Display / stored value | Skill behavior |
| --- | --- | --- |
| Currency | `CurrencyCodeAndName` (`code - name`) / `CurrencyCode` | Refresh the selected environment list, applying `CurrencyFlag=Y` and `EnabledFlag=Y` from `findMonetaryCurrByName`. Sort by preference order then code. Show display values and resolve exactly one stored code. Reject incomplete lists, duplicates and unknown values. The 5000-row provider limit cannot prove complete coverage. |
| Employment Status | `DisplayedField` / `LookupCode` | Present On leave of absence → `LEAVE_OF_ABSENCE`, Both → `BOTH`, Terminated → `TERMINATED` in display-sequence order. Exact mapping comes from system lookup `EXM_AUDIT_EMPLOYMENT_STATUS`, application 0, set 0, customization S. Accept readable labels in intake and emit stored codes. Require an explicit selection when enabled; the UI's BOTH default is not silently applied to imports. |
| Keyword Lookup Type | `LookupType` / `LookupType` | UI-only: the CSV template has no keyword members. Eligible types are distinct Expenses lookups created outside SEED_DATA_FROM_APPLICATION/-1 plus the explicit ORA_EXM_KEYWORD_AUDIT exception. Never substitute all lookup types or a UI row index for the code. |

Currency and amount are dependent on TotalAmountFlag. Employment Status is dependent on EmploymentStatusFlag and edit restrictions. Keyword dependent inputs require KeywordEnabledFlag and a nonempty eligible list. UI keyword default selection prefers ORA_EXM_KEYWORD_AUDIT, otherwise the last iterated type; the availability probe may return the first type. Score defaults to 85 only when enabled and null. These UI defaults are not CSV defaults.

Do not add currency date eligibility from another view criterion: preference lookup dates affect ordering, and the bound monetary criterion itself does not apply a currency start/end-date filter. The Employment Status accessor applies ByLookupType and DisplaySequence; optional enabled/date criteria on the shared lookup VO are not applied by this accessor. Automatic auditor assignment controls are commented out in the reviewed page and are outside this workbook.

## Source locations

All paths are under the reviewed CodeSearch branch. AuditRuleSet.jsff (audit/setup/ui page, lines 103–123, 172–238); AuditRuleSetVO.xml (audit/setup/uiModel/view, lines 61–126); AuditRuleSetEO.xml (audit/shared/model/entity, lines 16–37); CurrencyPVO.xml (generalLedger/currencies/manageRate/publicView, SQL lines 52–76 and criterion 445–497); CurrencyPVOImpl.java (provider row limit); fin/exm/db/data/StandardLookupTypeSD.xml lines 492–558 (seed mapping); KeywordLookupTypeVO.xml lines 19–21; AuditSetupBean.java lines 429–483; AuditRuleAMImpl.java lines 469–487. Full branch URLs and review evidence are retained in the project source review, outside the customer workbook.
