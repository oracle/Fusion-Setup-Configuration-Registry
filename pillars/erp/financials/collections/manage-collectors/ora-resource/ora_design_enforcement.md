# Manage Collectors — design enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_COLLECTOR::Alias, IEX_COLLECTOR::Description, IEX_COLLECTOR::ResourceType, IEX_COLLECTOR::InactiveDate, IEX_COLLECTOR::Name, IEX_COLLECTOR::Status, IEX_COLLECTOR::TelephoneNumber, IEX_COLLECTOR::SetCode, IEX_COLLECTOR::OrganizationName, IEX_COLLECTOR::EffectiveStartDate, IEX_COLLECTOR::EffectiveEndDate, IEX_COLLECTOR::ClassificationCode, IEX_COLLECTOR::EmailAddress -->
<!-- fscr-update-fields: IEX_COLLECTOR::Alias, IEX_COLLECTOR::Description, IEX_COLLECTOR::ResourceType, IEX_COLLECTOR::InactiveDate, IEX_COLLECTOR::Status, IEX_COLLECTOR::TelephoneNumber, IEX_COLLECTOR::OrganizationName, IEX_COLLECTOR::EffectiveStartDate, IEX_COLLECTOR::EffectiveEndDate, IEX_COLLECTOR::ClassificationCode, IEX_COLLECTOR::EmailAddress -->

Source basis: reviewed CollectorEO, CollectorServiceAMImpl, CollectorService CollectorVO, actual UI CollectorVO and row implementation, shared setup seeds and user-supplied MigratorHelper. Source IDs below identify the bounded reviewed evidence; FSCORE_MAIN_GENERIC helper equivalence to a deployed release is unverified.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Error |  | An exact Name plus SetCode target already exists | Reject duplicate create before native upsert; require fresh exact-task baseline | No automatic conversion to update |
| Update | Error |  | No exact target or multiple targets | Require one baseline target; do not allow key rename/set move | No automatic create |
| Bulk or mixed requests | Error |  | Any unresolved mandatory input, conflicting operation or invalid row | Preflight all rows together before building candidate; native persistence atomicity is not proven | Ask bounded follow-up |
| All candidates | Error |  | Service-owned audit/derived input, unsupported physical delete or guessed reference identifiers | Preserve audit/derived baseline; remove unsupported business overrides | User corrects requested design |
| Any import | Error |  | Business design unresolved or active loader route unavailable | Use Run Book and Data Loader gates; reconcile fresh export after terminal success | No direct import fallback |
| Requested DFF or SysEffectiveDate | Error |  | Field is outside the current reviewed authoring contract | Stop candidate generation for the requested unsupported field; preserve unrequested baseline values and allow unrelated supported changes | No automatic override |
| Disable or inactive date change | Error |  | Native references prohibit disabling, or date semantics remain unresolved | Retain application validation and actual-state verification; no claim of physical deletion | No implicit cleanup |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COL.DESIGN | step | 50 | design_enforcement | success->COL.EXECUTION_GATE;failure->COL.ISSUES | COL.DEFAULTS | stop | All requests |
