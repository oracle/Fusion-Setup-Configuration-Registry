# Project Note Type defaulting

## Defaulting Rules

| Business Value | Applies When | Default | Can User Override? | What Happens |
|---|---|---|---|---|
| Enabled | New absent code and Enabled is omitted | Y | Yes | Preserve explicit Y or N. |
| Description, dates and Display Sequence | New absent code and corresponding field is omitted | Blank | Yes | Preserve supplied supported values including sequence 0. |
| Existing values | Update or create comparison against a saved row | Saved values | Conditional | Update copies all omitted cells unchanged. A create comparison evaluates required and explicitly supplied fields before applying create defaults. |
| Tag | New absent code and Tag is omitted | Blank | Yes | Retain supplied Tag text or preserve an omitted Tag on update. |
| Audit cells | New absent code | Blank | No | Fusion populates audit values on create. Carry forward saved audit values in update packages. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJF.PNT.DEFAULTS | step | 30 | apply_default | applied->PJF.PNT.DESIGN | PJF.PNT.BASELINE | stop | Apply defaults only to absent create rows. Keep original field presence available for repeat comparison and guarded updates |
