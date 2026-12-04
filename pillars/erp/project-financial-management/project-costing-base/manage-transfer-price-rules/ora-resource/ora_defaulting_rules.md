# Transfer Price Rule Defaulting

Defaults apply to normalized new-record requests before serialization. A supplied valid value always takes precedence. They never fill or clear an existing Fusion rule.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CalcMethodCode | Basis Only, resolved to A | New logical request omits method; write resolved A explicitly into the CSV | No | |
| PercentageApplied | 100 | New logical request omits percentage; write 100 explicitly into the CSV | No | |
| Description | No description requested; native empty cell | New logical request omits Description | No | |
| EndDateActive | No end date requested; native empty cell | New logical request omits To Date | No | |
| StartDateActive | Supplied date, or verified target database calendar date disclosed in preview | New record; if the target date is unavailable require a supplied date | No | |
| RuleTypeCode and MarkupCalcBaseCode | No automatic package default | Require explicit Type and Basis even though new product records initialize Labor / Raw Cost | No | |
| Inactive schedule fields | Native empty cells; no internal IDs | Basis Only: both empty; burden method: rate name empty; rate method: burden name empty. Reject a conflicting supplied schedule instead of silently discarding it | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTPR.DEFAULTS | step | 20 | apply_default | resolved->PJFTPR.REFERENCES;issues->PJFTPR.ERROR | PJFTPR.INPUT | stop | Valid normalized new-record input |
