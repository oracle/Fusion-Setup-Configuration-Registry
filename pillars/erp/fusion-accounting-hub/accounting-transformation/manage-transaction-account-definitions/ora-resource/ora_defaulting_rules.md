# Transaction Account Definitions Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AmbContextCode | DEFAULT for all subledger tasks, as confirmed by the developer; emit DEFAULT in the current FSM parent and detail context fields | All TAD operations and rule-context comparisons | No; conflicting supplied or saved context blocks reconciliation rather than silently changing existing identity | |
| Status | Initial saved state is Incomplete; preserve service-owned status and the current FSM column contract | New definition or changed configuration; verify actual returned status | No; do not force a lifecycle status | |
| AccountDefinitionTypeCode | C for every new custom TAD, as explicitly confirmed by the developer. For an existing definition, use its canonical saved owner without defaulting. Rule ownership resolves independently | New custom FSM definition and existing-definition identity resolution | No override to another owner. Conflicting identity blocks input validation. Core authentication and FSM import enforce actual operation privileges | |
| ChartOfAccountStrInstCode | No default; a new generic definition may omit the COA. Preserve the existing COA on unrelated updates. Resolve any supplied portable code to StructureInstanceCode and compare the target StructureInstanceNumber with TAD ChartOfAccountsId | COA supplied on create or explicitly added through the qualified existing generic TAD update | No; never substitute StructureInstanceId or a development-pod numeric COA ID | resolve_tad_coa |
| SegmentRuleApplicationShortName | No default to definition application; resolve the referenced rule application separately and retain its portable short name | FSM assignment create/replacement or migration mapping | No | resolve_tad_application |
| Import mode and business object | Retain the enclosing generated manifest's FSM mode and empty businessObject; no REST registration/sample/DAT controls | All workflows for this task | No; resource authoring does not change generated routing metadata | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAD.APPLY_DEFAULTS | decision | 20 | apply_default | resolved->TAD.RESOLVE_REFERENCES;blocked->TAD.HANDLE_ISSUES | TAD.VALIDATE_INPUT | stop | Apply DEFAULT accounting context and custom definition owner C; preserve unrelated rule ownership and explicit values; distinguish server defaults, omission and unchanged update fields |
