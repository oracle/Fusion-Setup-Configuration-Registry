# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| jobDefinitionId | JobDefinition://oracle/apps/ess/projects/foundation/setup/burdenRates/BuildNewOrganizationMultipliersJob | Submit; fill only when omitted | No; reject conflicts |  |
| application / product | FscmEss / PJF | Submit | No; reject conflicts |  |
| Organization lookup REST framework version | Follow the enclosing SKILL.md Organization lookup REST preflight policy: applicable Core policy, compatible explicit run selection, then reviewed task fallback 9 | Submit preparation; the owning workflow creates target-bound preflight evidence before resolve. Missing Core policy alone is not a blocker. | Preserve a compatible explicit selection; stop on a specific applicable policy or established target conflict. Record the actual selection source. |  |
| wait / poll | 300 seconds / 10 seconds | Core tracking only; a caller may choose another positive bounded wait. Do not announce these defaults in routine confirmation; explain timing on request or timeout. | No; preserve valid supplied bounds |  |
| OrganizationId / OrganizationName | No business default; resolve the omitted identity from the supplied name or ID | Submit, when one identity is omitted | No; reject a conflicting supplied pair and distinguish OrganizationId from OrganizationClassificationId | resolve_expenditure_organization |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BNM.DEFAULTS | step | 2 | apply_default | passed->BNM.DEPENDENCIES;failure->BNM.ISSUES | BNM.INPUT | stop | Fill documented omitted defaults only; no configuration mutation |
