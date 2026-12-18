# Evidence boundaries and operational readiness

Reviewed 2026-11-10.

The skill is source-backed and offline-testable. It is not live-certified. The package metadata reports release 11.13.27.01.0, public documentation is 26D, and CodeSearch uses FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. Refresh relevant evidence for another release; identical task name alone is insufficient.

| Topic | Confirmed | Remaining boundary / action |
|---|---|---|
| Create-only scope | Main EO/FSM mappings reviewed; service-level create/update/merge capability is broader than this skill | User scope exposes creation only. Always skip existing setups; reject update/delete/end-date/rollback. Historical live create evidence remains tied to its tested version and case. |
| Audit and defaults | EO history fields, generated technical ID, EBTAX/Y/USER_DEFINED creation defaults | Adapter blanks audit cells intentionally; verify target FSM path handles these fields before claiming live readiness. Template Required=Y on audit is not a request for invented history |
| Nullable context | Current data includes blank event/entity/WHT and all full tuples are unique | New-create acceptance of omitted/null context is not live-proven; preserve explicit context and resolve the exact mapping |
| BU/application | Import hook resolves portable identifiers; missing BU skips/warns | Actual target existence is time-sensitive; generic helper multiple-match semantics were not separately reviewed |
| Hierarchy | Correct application lookup family, no holes, UI prior-code/account exclusions | Full seeded code inventory and import membership enforcement, especially order7, unresolved; require exact source or target receipt |
| Currency | Currency LOV source and CSV field mapping | Import FK validation not established; 26D database length15 conflicts with package/EO30; enforce15 conservatively and disclose discrepancy |
| Classification | Conditional requiredness and canonical clearing; input/output VO sources | PL/SQL set-ID helper internals and every TaxModelHelper conditional path not reviewed |
| Tax method | EBTAX default and lookup type | Complete current domain and precise FSM invalid-code rejection not verified |
| Tax type | WhtTaxFlag I/W documented in 26D EDM | Blank historical context is distinct from I or W; never translate blank to N |
| UI display state | Precision/MAU enabled condition depends on method/currency | No evidence that choosing currency automatically assigns precision/MAU; do not invent currency-derived defaults |
| Delete/end date | No supplied field/service route establishes these operations | Report unsupported by this skill; do not claim product-wide impossibility |
| Live test cleanup | This skill has no update, reverse-update, delete or end-date cleanup route | A live test requiring cleanup remains blocked unless a separately approved retained-state policy applies; ordinary requested setups are not automatically removed. |
| Public REST/BOSS | No task-specific contract was verified | No invented URL or writes; retain FSM route and current reference evidence where required |

## Generic adapter compatibility

The canonical builder was invoked and its unmodified contract exposed two limitations: it requires every identity component to be nonblank, and equates the template report's alternate-key set with the complete portable identity. This task has nullable event/entity/WHT context and reports only Name as an alternate key. The task-specific extension keeps the shared generator unchanged, validates report key Name separately, and enforces full tuple uniqueness. Native refresh must retain this extension; do not regenerate a generic Name-only adapter. Python 3.10+ is required by current builder tooling; the task runtime itself uses the declared Python entrypoints.

The report ZIP is genuine HTML-based XLS schema evidence and must bind by process name to its current CSV export. It is not a native empty CSV template. Both source hashes, ordered columns, types, lengths, exact task/entity mapping and unchanged metadata must be verified. A regenerated candidate is a derived import artifact.

## Template reconciliation

The supplied prompt contains copied tax-registration best practices, unresolved placeholders, and conflicting application/hierarchy mappings. These were excluded or corrected using task catalog and source evidence. No registration or PTP workflow was added. The supplied workbook is an intake/workflow workbook; it does not provide a complete field-level contract. The generated Attributes Workbook supplies the 34-field review. Retired ora-resource names were replaced by the six current supported resource files.

## Exceptions

A missing source fact is not a proven invalid value. A disclosed exact-field application-validation exception can apply only where the active framework permits it. It cannot override unresolved identity, an unsupported operation, audit restrictions, proven invalid values, malformed ZIPs, missing authorization or an uncertain earlier write. No exception is preapproved by this skill. Preserve a failed attempt, retrieve diagnostics, refresh current state and prepare a newly approved candidate; never retry automatically.
