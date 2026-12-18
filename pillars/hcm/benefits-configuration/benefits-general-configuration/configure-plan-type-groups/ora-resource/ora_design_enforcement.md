# Configure Plan Type Groups Design Enforcement

Source: developer Boolean conversion and no-prompt default policy. The supplied
data is the transformation input; current Data Loader metadata identifies
attributes declared as Boolean or Flag, matching the other Benefits General
Configuration skills' Loader Boolean Values policy.
These transformations require no live design lookup.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Normalize Boolean or Flag fields | Apply the loader Boolean policy to included attributes throughout the root and all metadata-defined descendants before source validation; do not change REST read values |
| 2 | Apply defaults | Use the owning defaulting file before source validation; do not request UsageCode input |
| 3 | Final gate | Confirm complete child coverage, validated references and unchanged normalized captured values before returning to Data Loader |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Included attribute declared by current loader metadata as Boolean or Flag in the root or any child | Blocker | | A recognized Boolean value has not been converted within the declared Data Loader route | Write true or Yes as Y and false or No as N; preserve Y or N; retain task-specific input restrictions and required defaults | Yes; only this deterministic loader conversion |
| Omitted attribute or REST read value | Blocker | | A workflow adds an omitted attribute for Boolean conversion or changes a REST read value | Do not add an omitted attribute or change REST read values; apply conversion only within the declared Data Loader route | No Boolean-driven addition or REST read conversion |
| Attribute not declared Boolean or Flag, or unrecognized Boolean input | Blocker | | A workflow converts arbitrary text, treats a nonempty string as true, or guesses a meaning for 0/1 or other values | Leave other attributes untouched; let Data Loader reject unsupported Boolean or Flag values rather than guessing; preserve null/blank values for its requiredness checks | No guessed conversion |
| Intake, preparation and error recovery | Blocker | | A workflow prompts for translations.UsageCode | Follow ora_defaulting_rules.md; report incompatible metadata without asking for this field | Yes; remove the prompt |
| Child processing | Blocker | | Supplied descendants are discarded, flattened, assigned guessed parent keys or restricted to a translations-only allow list | Use the full metadata hierarchy and preserve row association | No silent data loss or invented relationships |
| Final preparation | Blocker | | Pending source capture differs from normalized/defaulted validated input or an applicable language check remains unverified | Cancel stale session and revalidate corrected source through Data Loader; return only after all required checks pass | Yes; fresh session and preview |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PTG.BOOLEANS | step | 10 | design_enforcement | normalized->BEN_PTG.DEFAULTS;blocked->BEN_PTG.HANDLE_ERROR | BEN_PTG.TRANSLATION_OPERATION | stop | Apply the Loader Boolean Values policy from Design Rules to included attributes declared by current loader metadata as Boolean or Flag in the root and every descendant, within this task's HDL route; preserve omitted attributes and REST read values, retaining task-specific input restrictions and required defaults |
| BEN_PTG.DESIGN | step | 60 | design_enforcement | passed->BEN_PTG.GATE;blocked->BEN_PTG.HANDLE_ERROR | BEN_PTG.DEPENDENCIES | stop | Enforce the no-UsageCode-prompt policy, full child scope and final normalized-source consistency; generic schema validation remains with Data Loader |
