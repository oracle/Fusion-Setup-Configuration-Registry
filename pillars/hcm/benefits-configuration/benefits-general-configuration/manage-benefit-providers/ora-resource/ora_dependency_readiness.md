# Benefit Provider Dependency Readiness

Require an active Run Book, compatible Organization metadata, unambiguous supplied HDL keys, the fixed ClassificationName=Benefit Provider, and either explicit complete location codes or one exact effective-dated location result. Continue independent checks when the location LOV records non-error
`unverified_forbidden`; do not convert that 403 status into a blocking unresolved
dependency or fail a gate solely for the denial. Other applicable dependencies
must be satisfied. Missing required source values or location codes remain
a separate source-readiness gap before DAT preparation or preview. Never invent
values; mandatory metadata and supplied HDL key validation requirements remain in force. Input-only name uniqueness is advisory under design enforcement and is not a dependency blocker; supplied HDL key validation remains mandatory.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PROVIDER.CHECK_DEPENDENCIES | decision | 20 | resolve_dependency | ready->BEN_PROVIDER.APPLY_DEFAULTS;forbidden->BEN_PROVIDER.APPLY_DEFAULTS;blocked->BEN_PROVIDER.HANDLE_ISSUE | BEN_PROVIDER.VALIDATE_REQUEST | stop | Check evidence from the existing assisted workflow for each applicable dependency above; location LOV 403 records non-error unverified_forbidden and continues independent checks via forbidden; other unresolved dependencies, missing required source values, and supplied HDL key validation remain mandatory independently of advisory input-name uniqueness |
