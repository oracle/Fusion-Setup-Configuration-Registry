# Manage Collections Scoring and Strategy Assignments

## DFF defaults

Never invent AttributeCategory, segment values, requiredness or value-set choices.
Omitted update DFFs are preserved. Global-only input uses verified global columns,
without a synthetic context. Explicit blank/null is distinct from omission and
from verified clear semantics; use the existing governed update-validation option
only through its exact informed approval and evidence-gap disclosure.

Evidence: refreshed PT source label FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261102.1801.S; deliverable 26.10. Target export observed 27A; deployed compatibility remains unverified. SRC-ADE-REFRESH-VERIFIED and SRC-DEVELOPER-HELPER-CONFIRMATION establish source applicability and trusted framework results; helper internals were not independently reviewed.

## Task Nodes

|Rule ID|Node Type|Sequence|Action Type|Transitions|Prerequisites|On Failure|Applies When|
|---|---|---|---|---|---|---|---|
| ASSIGN-DEFAULTS | step | 40 | apply_default | success->ASSIGN-DESIGN | none | stop | Every requested create or update |

## Standard Defaults

|Field|Default Value|Applies When|Override User Value?|Resolver|
|---|---|---|---|---|
| EnabledFlag | N | EO default only; do not equate blank CSV with default execution | No |  |
| PredelinqFlag | No FSM default established | Serialize explicit reviewed Y or N intent; UI defaults differ by page | No |  |
| LowSegmentCurrencyCode, HighSegmentCurrencyCode | No FSM derivation established | Explicit approved BU ledger currency required with applicable amount | No | assignment_ledger_currency |
| PredelinqCurrencyCode | UI BU LOV derivation; no FSM default assumed | On predelinquent Create, an omitted field may be filled only from one satisfied operation-bound BU currency receipt; validate exact value, environment, baseline, target, effective context, complete scope and eligibility. Show the derived value and source in the preview. Missing/ambiguous evidence and explicit blank remain blocked. | Never replace explicit input | assignment_ledger_currency |
| Name1, ScoreName, GroupName | No synthetic sentinel defaults | UI predelinquent -1 IDs are not FSM default evidence | No |  |
