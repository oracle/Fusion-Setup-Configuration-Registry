# Manage Lockbox — Defaulting and preservation

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Omitted configuration field | Leave unspecified in the proposed design | Business request omits the field | No |  |
| Existing row and unrequested fields | Preserve every omitted field from the original row; apply only the explicitly requested contact changes. Preserve other rows. | Updating a uniquely matched row | No |  |

The frequency of a status, matching choice, batch size or accounting date source in the export provides no default for a new business request. Ask about a missing material choice. Keep an omitted field distinct from an explicit request to clear it.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LB.DEFAULTS | step | 40 | apply_default | pass->LB.DESIGN;needs_input->LB.CLARIFY | LB.DEPENDENCIES | stop | Reviewing supplied business values against the baseline |
