# Corporate card issuer dependencies

No prerequisite creation is authorized by this task. Run Book owns cross-task routing. Evaluate identity and geography references in ora_reference_lookups.md; record any explicit test waiver through Task Hook.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Resolver | Values to Fill | User Guidance |
|---|---|---|---|---|---|---|---|
| CCI.IDENTITY | Existing party/site identity | Yes | Every request | Blocked |  | None | Close alternate-key, ambiguity and ownership handling before import |
| CCI.LOCATION | Address and country validation | Conditional | Missing-site creation intent | Blocked |  | None | LocationEO reviewed; tenant territory and geography validation remains required |
| CCI.PROFILE | Organization profile validation | Conditional | Missing-party creation intent | Blocked |  | None | OrganizationDEO Status A/I/M confirmed; do not infer all inherited rules |
| CCI.PAYMENT | Company account and payment configuration | Conditional | Payment readiness requested | Blocked |  | None | Route separate company-account/payment setup; do not infer issuer import support from Help |

Evidence: SRC-CS-IMPORT, SRC-CS-ORGAM, SRC-CS-SITEVO, SRC-HELP-26D. Export absence is not an existence check: SetupPartyReferenceVO selects parties associated with company accounts (SRC-CS-VO).
