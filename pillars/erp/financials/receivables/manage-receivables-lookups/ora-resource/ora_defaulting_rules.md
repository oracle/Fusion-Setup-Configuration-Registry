# Lookup-code defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Enabled | Yes | Omitted, matching the checked control on the new code row | No | |
| Start Date, End Date, Display Sequence, Description and Tag | Blank | Omitted | No | |
| Reference Data Set | Ask for the intended set | Omitted, because the new-row selector starts blank | No | |
| ChangeSinceLastRefresh | N | Every new FSM code row, per the Financials entity default | No | |

The reference export used Common Set for its rows. Select a set for every new
code using current target evidence. Preserve an explicit disabled choice and
a display sequence of zero. Pass independently authored optional values exactly.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARLOOK.DEFAULT | step | 10 | apply_default | applied->ARLOOK.INPUT;blocked->ARLOOK.ERROR | none | stop | Apply only the documented omission defaults |
