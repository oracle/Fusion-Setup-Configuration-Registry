# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Profile option code | PJC_ALLOW_ACCOUNT_OVERRIDE | Every run | No | |
| Site key | SITE / SITE | SITE operation | No | |
| Stored Set value | Y for enable; N for disable | Explicit nonblank Set request | No | |
| User key | Exact UserGuid from target lookup | USER operation | No | resolve_target_profile_user |
| Existing configured value | Preserve; no-op on exact current/desired match | Existing Site/User value equals requested state | No | resolve_account_override_profile |
| Effective precedence | User explicit Y/N, otherwise Site | User effective-state review | No | resolve_account_override_profile |
| Product seed | N | Never use as current-state evidence or change default | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCAO.APPLY_DEFAULT | decision | 5 | apply_default | applied->PJCAO.DESIGN_GATE;not_applicable->PJCAO.DESIGN_GATE;blocked->PJCAO.ERROR | PJCAO.DEPENDENCY_READINESS | stop | For view, take not_applicable without mapping or defaulting a desired value; otherwise map only an explicit Set/enable/disable value and preserve removal/no-op semantics |
