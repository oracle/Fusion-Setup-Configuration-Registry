# Defaulting and preservation

Sources: ../references/lookup-contract.md, ../references/apps-common-workflow.md, ../references/fsm-import-workflow.md and ../references/fsm-package-contract.md.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Business fields | No inferred business default | Every request | No |  |
| Omitted update fields | Preserve current baseline | Update | No | collections_lookup_code |
| Reference set and enablement | Require explicit business selection | Scope and create | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TSL_DEFAULTS | step | 4 | apply_default | success->TSL_DESIGN;failure->TSL_RETURN_ISSUES | TSL_DEPENDENCIES | stop | Every request |

For new FUN_APP_GENERIC_LOOKUP rows, serialize ChangeSinceLastRefresh=N as derived create-only transport initialization (SRC-CASE-CODE-EO, LookupGenericEO.xml lines 350-363). Its required entity default must not be replaced with a blank import cell. This is not a business default or update capability. Preserve existing flags on update; do not synthesize translation rows.
