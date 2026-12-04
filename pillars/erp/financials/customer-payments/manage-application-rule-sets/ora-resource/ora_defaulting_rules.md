# New rule set defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| FreezeFlag | N | Freeze omitted. The blank create form opens unchecked. | No | |
| Description | Empty | Omitted | No | |
| AttributeCategory and Attribute1 through Attribute15 | Empty | No requested flexfields at that specific level | No | |
| Overapplication rule | One child named Overapplication Rule, OverappFlag Y | Every set. Generate it once. Its name and sequence are disabled on the new form. | No | |
| Overapplication detail | LINE, PRORATE, Y | Standard singleton detail is created automatically. Honor a supported explicit change to its type, treatment or rounding. When type changes to Freight or Charges, apply the dependent tax rule below. | No | |
| Ordinary rule | OverappFlag N | Each user-defined rule | No | |
| RuleSequence | Position starting at 1 | User gives a complete ordered list without explicit sequence numbers. Preserve explicit distinct numeric positions. | No | |
| Freight or Charges tax treatment | NONE | Either type selected, treatment omitted. Entity setter supplies None. Reject an explicitly incompatible value. | No | |
| Ordinary detail rounding | N | Box omitted on a new ordinary detail. For a frozen single-detail rule, explain that its only detail must take rounding and propose Y in preview. Ask for the recipient if several details qualify. | No | |

The ordinary detail editor starts with blank Type and Tax Treatment and rounding unchecked. An ordinary Line has no observed default tax treatment. Rule names are authored text. A named allocation pattern can express the intended grouping or tax order, but it does not name a new rule set on the user's behalf.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARS.DEFAULT | step | 10 | apply_default | applied->ARS.INPUT;missing->ARS.ERROR | none | stop | Expand the user-approved design and report all omission defaults |
