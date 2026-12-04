# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| jobDefinitionId | JobDefinition://oracle/apps/ess/projects/foundation/resources/PjfRbsRefreshResourceNames | Submit; fill only when omitted | No; reject conflicts |  |
| application / product | FscmEss / PJF | Submit | No; reject conflicts |  |
| wait / poll | 300 seconds / 10 seconds | Core tracking; a caller may choose another positive bounded wait | No; preserve valid supplied bounds |  |
| requestParameters | Omitted | Every new request | No; reject selectors rather than converting them to null |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RBN.DEFAULTS | step | 2 | apply_default | passed->RBN.DEPENDENCIES;failure->RBN.ISSUES | RBN.INPUT | stop | Fill documented omitted defaults only; no configuration mutation |
