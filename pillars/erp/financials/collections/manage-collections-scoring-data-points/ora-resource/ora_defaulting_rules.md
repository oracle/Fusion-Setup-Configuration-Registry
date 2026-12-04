# Scoring Data Points defaults and preservation

Sources SDP-SCOPE, SDP-TRANSPORT and SDP-UI resolve in ora_input_validation.md. There are no authored creation defaults or inferred enabled-state defaults.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ActiveFlag | No default; require explicit Y/N | Every requested update | No |  |
| ScoreCompName | No default; exact existing selector | Every requested update | No |  |
| Other primary values and all translation columns | Preserve exact authoritative existing transport values, including blanks | Package preparation for existing records | No; reject requests to edit these values |  |

Omitted business fields mean preserve baseline, not clear or recompute. No row, translation or executable definition is synthesized. This authored preservation rule requires controlled import/read-back qualification; it is not a proven generic import omission contract.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SDP_DEFAULTS | step | 4 | apply_default | success->SDP_DESIGN;failure->SDP_ISSUES | SDP_DEPENDENCIES | stop | Every update; preserve baseline, invent no default; SDP-SCOPE |
