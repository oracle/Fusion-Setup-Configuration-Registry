# Dependency readiness

Sources: ../references/lookup-contract.md, ../references/apps-common-workflow.md, ../references/fsm-import-workflow.md and ../references/fsm-package-contract.md.

## Dependencies

| Dependency | Resolver | Value Source | Values to Fill | If Missing |
|---|---|---|---|---|
| Task and consumer | collections_lookup_scope | Exact task navigation plus current consuming page/VO/service | Verified scope, IEX ownership, customization and consumer | Stop; seed-only and noship references are insufficient |
| Baseline and set | collections_lookup_code | Qualified fresh Core reads or exact-task FSM exports plus explicit current set/parent/UI/code-state evidence and effective actor | Exact set, permissions, baseline and predefined status | Stop; never infer COMMON or unrestricted access |
| Runtime |  | Explicitly selected Apps Common/Core or FSM Data Loader/Task Hook contract | Qualified destination/actor/cache and approvals | Report dependency blocker without alternate transport |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TSL_DEPENDENCIES | step | 3 | resolve_dependency | success->TSL_DEFAULTS;failure->TSL_RETURN_ISSUES | TSL_REFERENCES | stop | Every request |
