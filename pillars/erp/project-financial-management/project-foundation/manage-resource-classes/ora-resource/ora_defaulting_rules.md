# Resource Class Defaults

## Standard Defaults

A spread-curve change affects only the selected resource class. It does not reset, derive or change expenditure-default rows or other defaults. Preserve those values without requiring users to resupply or reselect them. Fixed classes are Labor, Equipment, Material Items and Financial Resources; never infer or create a fifth class.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Omitted existing values | Preserve complete fresh exported values; materialize every changed spread group's full parent and children; omit no-op groups from submission | Update preparation for every batch entry; all-no-op writes nothing | No | inspect_resource_class_artifacts |
| Spread, master and catalog | No automatic reference choice | New reference intent | No; never use the first LOV result | |
| Project Unit and Expenditure Type | No business default | New expenditure-default row | No; both are required | |
| Hidden fields | Preserve EnabledFlag, ObjectId, ObjectType, classifications and exported identity dates | Existing rows | No; hidden-field change is outside scope | inspect_resource_class_artifacts |
| New selected-class child identity | Resolve both class IDs from existing selected parent; ClassificationCode/Name/EffectiveStartDate from same current organization identity | One additive seeded-class association | No caller IDs or date defaults; organization start differs from classification start | resolve_expenditure_association |

UI initialization of an individually missing seeded default uses corresponding class/object identity, ObjectType CLASS and EnabledFlag Y and commits immediately. It does not choose optional references. This is not an import default and does not authorize opening the UI or synthesizing missing rows. Existing ObjectId values must not be normalized to initialization values.

Additive unit/type business values are always explicit. The organization date is
a resolved native identity mapping, not an invented association-start default.
The exact transaction-type assignment supplies the set; neither project-definition
nor default/COMMON set is substituted. A verified current organization occurrence
may corroborate effectivity only; another class's expenditure type never proves
the newly selected selected type eligible.

Changing Project Unit requires revalidation of the selected Expenditure Type; do not assume an automatic clear. The internal unselected expenditure marker is not a valid default. Blank, omitted and explicit-null user input are distinct.

No application date is defaulted from the workstation or inferred from export
timestamps. A supplied qualified date remains an explicit local check. Without
one, current eligibility is `deferred_to_fusion` under the existing native FSM
resolver; preparation does not claim that deferred validation has passed.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFRC.DEFAULTS | step | 50 | apply_default | applied->PJFRC.DESIGN;issues->PJFRC.ERROR | PJFRC.DEPENDENCIES | stop | Preserve existing values; additive seeded-class child uses resolved identity mappings only; infer no business reference or clock |
