# Profile defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Site scope key | SITE | Site is explicitly selected and confirmed eligible | No | |
| Level, Product, Username and Profile Value | Ask for the intended input | Required input omitted for the selected level | No | |

A new value row in the Receivables task starts with a blank level and value.
The FSM reference export contains Site assignments and level-capability
rows for all three levels. The exported rows describe existing configuration.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPROF.DEFAULT | step | 20 | apply_default | applied->ARPROF.DEFINITION;blocked->ARPROF.ERROR | ARPROF.INPUT | stop | Apply only the fixed Site key after explicit level selection |
