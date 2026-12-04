# Defaults on a new rule set

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ActiveFlag | Y | Active omitted on CREATE | No | |
| StartDate | Current target database date | Omitted. Confirm the target date for relative expressions such as today. | No | |
| EndDate | Current target database date | Omitted on the observed create form. Disclose the resulting end date before approval. An explicit open-ended request leaves the field empty. If a future start makes the omission default invalid, ask for end-date intent. | No | |
| Description | Empty | Omitted | No | |
| Amount weight exceptions | Empty | No exception requested. Retain explicit zero when enabled. | No | |
| Transaction and remittance lines | Empty lists | No stripping requested. Each side independently yields its no-strip expression. | No | |
| Line number and SetCode | One-based insertion position within the new header, and the parent's canonical set code | New rows in user-specified order | No | |

AutomatchRuleUIAMImpl.createRow sets both dates from the current database time, clears the Set and marks Active. Both create methods supply their side code and the parent set. On the tested form, adding TRX, REM, TRX yielded displayed line numbers 1, 2, 3 across the two grids. Preserve a supplied interleaving. If given two ordered lists without interleaving, add transaction lines first and then remittance lines, matching the order of the grids. Retain explicit positions that are unique within each side and consistent with its order. The detail primary key includes string type, and exported configurations can reuse the same position across types. The blank UI has no suggested numeric thresholds, weights or days. Preserve zero as a supplied value. Never choose a set or synthesize a score from the most frequent value in the full export.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.DEFAULT | step | 10 | apply_default | applied->AM.INPUT;missing->AM.ERROR | none | stop | Apply only omission defaults and record their origin |
