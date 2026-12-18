# Defaulting rules

Require an explicit Personal choice. Leave an absent classification with a No choice alone and leave an unchanged exported classification alone. Do not infer other records or defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PE_DEFAULT | step | 4 | apply_default | success->PE_DESIGN | PE_LOOKUP | stop | Require an explicit Personal choice |
