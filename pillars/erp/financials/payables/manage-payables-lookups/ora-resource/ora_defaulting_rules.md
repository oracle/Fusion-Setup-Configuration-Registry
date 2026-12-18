# Payables lookup defaults

- **View.** Default to view application ID `200` when omitted. Match the exact
  requested type and keep its configuration, module, REST access and reference group.
- **New codes.** Use Common Set (`SetId 0`, CSV `SetCode COMMON`). Default
  `EnabledFlag` to `Y` if the user leaves it out.
- **Existing codes.** Keep the current reference set and any values the user omits.
- **Clearing values.** For an existing code, `null` or `""` requests a Description
  clear. Other nullable fields require an explicit clear request and verified
  CSV blank-cell behavior.
- **Language.** Use target evidence and the current task specification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.DEFAULTS | step | 40 | apply_default | resolved->APLKP.DESIGN;unresolved->APLKP.ERROR | APLKP.DEPENDENCIES | stop | Scope to view 200, default Enabled only on create, and retain omitted values on updates |

## FSM refresh flag

Set `ChangeSinceLastRefresh` to `N` in `FUN_APP_GENERIC_LOOKUP.csv` for every
new code. Preserve the current value when updating an existing code.
