# Manage Revenue Methods — Defaults

UI defaults and native-import preprocessing are different channels. Materialize explicit values for each native parent; do not apply creation defaults to an existing record or infer clearing from hidden fields.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| User association choice | No default; prompt when missing. Capture NONE, BILLING_EXTENSION or PROCESS_CONFIGURATOR and selected details. This is business intake, not a native column | Before any assignment reference resolution/materialization | Never override or infer the user's choice |  |
| Parent creation in task UI | Status Y, Intercompany N, assignment type PROCESS_CONFIG_BASED, Calculation Level PROJECT_CONTRACT_LINKAGE. No default classification, name, labor or nonlabor value is established here. | New method, before deliberate user choices | No; preserve explicit compatible values and existing-state precedence |  |
| Calculation Level intake | For assignment_choice NONE, materialize omitted level as PROJECT_CONTRACT_LINKAGE and disclose it. For a selected optional billing extension or configurator, obtain the user's level when missing. The UI initializes Associated Project; the native entity requires non-null level conditionally for PROCESS_CONFIG_BASED, not unconditionally for Extension Based. | New method only, after explicit assignment choice | Never replace an explicit compatible level; blank/invalid is not omission; preserve stored level on event-only updates |  |
| Percentage classification selected | Force EXTENSION_BASED. In ordinary UI creation, create matching Percent Complete Revenue or Percent Spent Revenue child, Active Y, ProgramGenerated Y, no processing order. | Setting PERCENT_COMPLETE or PERCENT_SPENT | No; preserve explicit compatible values and existing-state precedence |  |
| Native percentage creation | Do not automatically create the percentage assignment as the UI does. Include the correct child deliberately. Percentage completeness still applies. | Native context AsmFlag Y or application maintenance mode | No; preserve explicit compatible values and existing-state precedence |  |
| New native parent assignment type | Default EXTENSION_BASED, distinct from the UI default. A supplied nonblank type is retained for validation. | No existing R/name method and type element present but blank | No; preserve explicit compatible values and existing-state precedence |  |
| Existing native parent assignment type | Stored type takes precedence over supplied import type. Native import is not an established mechanism for switching mode. | Exact R/name method found with non-null stored type | No; preserve explicit compatible values and existing-state precedence |  |
| Omitted type in a multi-parent native input | A prior supplied type can carry forward because the working value is not reset per parent. Require an explicit type on every included parent. This differs from a present blank element. | A later new parent omits the type element | No; preserve explicit compatible values and existing-state precedence |  |
| Assignment creation | Active Y; UI transaction BILLING_EVENT in either mode; copy assignment type from parent. Process-configurator child derives its predefined revenue backing extension. No callback clears the transaction merely because Extension Based hides it. | Add a child in the task UI | No; preserve explicit compatible values and existing-state precedence |  |
| Native process-configurator extension | Default Process Configurator Revenue for R. A supplied nonblank name is honored then validated. An absent element can fail before defaulting; use explicit extension name in the proposal. | Present blank extension-name element | No; preserve explicit compatible values and existing-state precedence |  |
| Translation initialization and propagation | Installed-language rows are initialized. Updating in a language also affects rows whose Language or SourceLang matches it and may reset SourceLang to that edited language. Independent translations require readback; no language row deletion is inferred from omission. | Creating a translated parent or updating its translated Name/Description | No; preserve explicit compatible values and existing-state precedence |  |

For creation with NONE, default an omitted calculation level to Associated Project. For BILLING_EXTENSION or PROCESS_CONFIGURATOR, ask for Associated Project or Line Level only when not already supplied. An explicit blank/invalid level is rejected. Apply no creation defaults during event-only maintenance; preserve the stored level and all unrelated values.

Percentage child preparation follows the captured user choice: NONE means no additional optional child. The matching percentage child required by the chosen classification is explained and included in the preview. A delivered definition never causes an optional assignment to be added. Native technical defaults do not answer the user's association-choice question.

## Presence and Preservation

| Situation | What Happens |
|---|---|
| New parent automation | Choose the documented channel default only when legitimately omitted on create, then materialize it explicitly in each row. Native new-parent MethodCfgType defaults to EXTENSION_BASED; UI starts PROCESS_CONFIG_BASED |
| Existing parent | Retain stored type; an import value does not establish a mode-switch contract. Preserve all omitted parent, child and translation values |
| Blank or clear | A blank cell can mean explicit null; clearing remains held. Do not represent preservation with blank cells or infer child deletion from omitted rows |
| Native omitted later type | A prior parent type can carry forward in native preprocessing; every included parent must carry its own explicit materialized type |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.RM.DEFAULTS | step | 40 | apply_default | applied->PJB.RM.DESIGN;issues->PJB.RM.ERROR | PJB.RM.DEPENDENCIES | stop | Apply channel-correct create defaults only; preserve existing full state |
