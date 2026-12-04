# Collections Methods design enforcement

Run Book owns inputs and orchestration; core.data-loader owns processing, immutable preview, approval and all Fusion writes. These task rules do not authorize a direct service call. Source IDs resolve in ora_input_validation.md.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and fields | Recheck exact task and four-code ownership; all proposed changes explicit. |
| 2 | Preservation | Before/after diff includes every unowned row and unrequested field. |
| 3 | Business design | Disclose row fan-out and conditional method/default effects. |
| 4 | Candidate | Bind final immutable artifact to baseline, environment, task, design and all rule results. |
| 5 | Core handoff | Use Data Loader and its Task Hook before approval/submission. |
| 6 | Verify | Terminal job outcome plus fresh exact-task export; compare Methods and Preferences. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any candidate | Error |  | Unowned questionnaire row or unrequested business field changes | Build from fresh target baseline and limit delta to requested owned keys | Regenerate only before approval |
| Shared carrier | Error |  | A whole-column two-value method enum, blanket numeric rule or row-family replacement changes Preferences semantics | Apply Methods rules only to the four owned codes; preserve unknown/Preferences values | Task-level correction before preview |
| Update | Error |  | Key absent/duplicate, rename, no-op or implicit clearing | Resolve identity and explicit change; no-op returns without mutation | No guessed target |
| New reference | Error |  | Missing/stale target receipt or unresolved business meaning | Complete CMETH_REFS for changed values only | No invented endpoint or automatic reference creation |
| Live design | Error |  | Unresolved target, requested values, expected outcome, restoration ownership or collateral impact | Ask only the bounded business decision; preserve baseline and disclose cleanup limits | No inferred owner or test record |
| Candidate approval | Error |  | Task context, archive SHA, environment, Run Book or payload changes after validation | Revalidate and obtain current candidate-specific approval through Core | No manual approval envelope or uncertain replay |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMETH_DESIGN | step | 5 | design_enforcement | success->CMETH_GATE;failure->CMETH_ISSUES | CMETH_DEFAULTS | stop | Every design before immutable preview |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_APP_PREFERENCE::QuestionnaireCode, IEX_APP_PREFERENCE::QuestionnaireNumberValue, IEX_APP_PREFERENCE::QuestionnaireVarcharValue, IEX_APP_PREFERENCE::SetCode -->
<!-- fscr-update-fields: IEX_APP_PREFERENCE::QuestionnaireNumberValue, IEX_APP_PREFERENCE::QuestionnaireVarcharValue -->
