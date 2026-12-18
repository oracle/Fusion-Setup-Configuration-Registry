# Statistical units of measure defaults

Source: [source boundaries](../SKILL.md#sources-and-evidence-boundaries). These are conservative
FSCR handling policies; no silent chart, unit or native-import defaults apply.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Chart/account/unit | No automatic default; require the explicit intended values and resolved identities | Every assignment | No | |
| Description on create | Emit an explicit blank Description cell when no description is requested, retaining every native column; do not copy a unit label or another record's description | Optional description absent | No | |
| Description on update | Preserve the accepted complete BOSS baseline, or the qualified export baseline after BOSS failure, when description is not included in requested changes; materialize it in the full CSV row. No watermark or separate freshness proof is required for successful BOSS. Pass an explicitly requested blank as blank without claiming independent stored-field clearing verification | Update | No | |
| System fields | Keep the five audit cells blank in the compatible native CSV profile. Never fabricate dates, versions or creator identity; revalidate a changed template | Every operation | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SUOM.DEFAULTS | step | 40 | apply_default | pass->SUOM.DESIGN;fail->SUOM.RETURN_ISSUES | SUOM.DEPENDENCIES | stop | Preserve explicit values and omission; no undocumented target defaults |
