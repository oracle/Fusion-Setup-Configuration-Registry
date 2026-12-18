# Configure Plan Type Groups Defaulting Rules

Source: developer-mandated translations RestAction=PATCH and UsageCode=SS defaults.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| benefitsPlanTypeGroupings.translations.RestAction | PATCH | Every supplied translations row with omitted, null or blank RestAction, after the update-only operation check passes | No; retain exact PATCH and reject conflicting nonblank actions under ora_input_validation.md before defaulting | |
| benefitsPlanTypeGroupings.translations.UsageCode | SS | Each supplied writable translations row has omitted, null or blank UsageCode | No; preserve an explicit nonblank value and let Data Loader validate it | |

Apply the default before metadata-driven source validation and preview. Never
ask the user to enter UsageCode, including during missing-input recovery. If
metadata rejects SS, report the metadata mismatch without requesting this field.
Always prepare permitted translations updates with exact RestAction=PATCH;
do not ask for this action or infer it from the parent operation. A prohibited
child operation must be rejected before this default, never converted to Update.
Do not create translations rows merely to populate defaults or add UsageCode to
a key-only row. Deletion is rejected under the input operation contract. Do not
default other fields. Preserve explicit valid
UsageCode values; this is a default rather than a forced overwrite policy.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PTG.DEFAULTS | step | 20 | apply_default | applied->BEN_PTG.LANGUAGE;blocked->BEN_PTG.HANDLE_ERROR | BEN_PTG.BOOLEANS | stop | After the update-only operation check passes, prepare each supplied translations update with exact RestAction=PATCH and apply UsageCode=SS under Standard Defaults; record absent translations as not applicable without synthesizing rows; do not prompt for RestAction or UsageCode |
