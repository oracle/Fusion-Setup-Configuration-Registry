# Workforce Management Rule Sets Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| workforceRulesV2 root Content-Type | application/json | Every Rules V2 Data Loader root record; materialize when omitted and validate an explicit value under ora_input_validation.md | No | |
| workforceRulesV2 root REST-Framework-Version | 9 | Every Rules V2 Data Loader root record; materialize when omitted and validate an explicit value under ora_input_validation.md | No | |
| workforceRulesV2 root upsert-mode | true | Every Rules V2 Data Loader root record; materialize the lowercase literal when omitted and validate an explicit value under ora_input_validation.md | No | |
| Rule Set header Source | REDWOOD_UI | A new Time Entry Rule Set (resolved RuleType TER) is created in Workforce Scheduling Management and no explicit Source was supplied; materialize in the workforceRuleSets header source before archive validation | No | |
| IsDraftFlag | Y | Materialize in the Rule Set source payload when it is saved as draft and no explicit state is supplied | No | |
| IsDraftFlag | N | Materialize in the Rule Set source payload when it is published and no explicit state is supplied | No | |
| HTS_EVALUATION_LEVEL | ORA_HWM_ASSIGNMENT | Materialize in inputs when Daily Duration, FTE Validation, Weekly Duration, or Ignore Work Pattern Validation (TemplateCode WORK_PATTERN_VALIDATION_OVERRIDE) has no user-supplied level | No | |
| HTS_EVALUATION_LEVEL | ORA_HWM_PERSON | Materialize in inputs when Fairness, Maximum Consecutive Workdays, Minimum Rest, or Weekends has no user-supplied level | No | |
| HTS_EVALUATION_LEVEL | ORA_HWM_PERSON | Materialize in inputs for a new Number of Shifts per Period rule (TemplateCode Number of shift-type shifts per period) when no level is supplied. Preserve an explicit valid level, including Assignment; do not default an omitted level on an existing rule update. Show Person in Defaults Applied when this default is materialized. | No | resolve_evaluation_level |
| HTS_GENERATION_FLAG, HTS_VALIDATION_FLAG, HTS_MANAGER_EDIT_FLAG, HTS_SELF_SCHEDULING_FLAG, and HTS_WORKER_SHIFT_RQST_FLAG | true | Materialize in inputs for a new scheduling rule when the user supplies no explicit usage selections, unless a template-specific rule says otherwise | No | |
| HTS_VALIDATION_LEVEL | ORA_HWM_WARN | Fixed Validation violation type for applicable scheduling rule creation, duplication, or copying | No; reject overrides | resolve_rule_severity |
| HTS_MANAGER_EDIT_LEVEL | ORA_HWM_WARN | Fixed Manager Edit violation type for applicable scheduling rule creation, duplication, or copying | No; reject overrides | resolve_rule_severity |
| HTS_SELF_SCHEDULING_LEVEL | ORA_HWM_ERROR | Fixed Self-Scheduling violation type for applicable scheduling rule creation, duplication, or copying | No; reject overrides | resolve_rule_severity |
| HTS_WORKER_SHIFT_RQST_LEVEL | ORA_HWM_ERROR | Fixed Worker Shift Request violation type for applicable scheduling rule creation, duplication, or copying | No; reject overrides | resolve_rule_severity |
| Fairness usage flags | Generation and Validation true; Manager Edit, Self-Scheduling, and Worker Shift Requests false | Materialize in inputs for a new FAIRNESS rule when the user supplies no explicit usage selections | No | |
| Work Pattern worker request flag | false | Materialize in inputs for a WORK_PATTERN_VALIDATION_OVERRIDE rule when the user supplies no explicit worker request value | No | |
| ACKNOWLEDGMENT_REQUIRED | false | A new Leave Early, Missing Worked Time or Absence, Tardy, or Unplanned Absence rule has no supplied acknowledgment selection; materialize inputs.ACKNOWLEDGMENT_REQUIRED as false. Preserve explicit true or false and verified values carried into copies. On an existing-rule update, an omitted selection retains the verified saved value rather than applying this creation default. | No | |
| FTE Validation Period | Week | Materialize in inputs for a new FTE Validation rule when the user supplies no period | No | resolve_fte_period |
| Fair Shift Distribution Period | Schedule Period | Materialize the provider-returned Schedule Period code in inputs.PERIOD for a new FAIRNESS rule when no period is supplied. Resolve the code through resolve_scheduling_period; never derive it from the display label. Preserve an explicitly supplied valid period, including Weekly, and retain the saved period on unrelated updates. Show the materialized business default in Defaults Applied. | No | resolve_scheduling_period |

| Any explicitly cleared field | No default; retain the explicit null defined in ora_input_validation.md | An update explicitly clears a field value; run existing validation rather than filling it from a current value or a create default | No | |

## Attendance Acknowledgment Default

Source: user instruction, 5 November 2026: Acknowledgment Required is not selected by default and false must be sent when no selection was supplied.

Materialize the default in the rule inputs, not on the Rule Set header. For REST JSON use native Boolean false; for Data Loader text or workbook cells use the lowercase literal false, never a blank, null, N, or 0. Preserve an explicit true selection. Show Acknowledgment Required: Not selected in Defaults Applied only when this default was actually materialized. Omitted values on existing-rule updates retain the verified saved value; explicit null is invalid rather than an omitted selection. Validate the effective Boolean and its dependent delay using ora_input_validation.md. On a requested status check, verify the saved Boolean against the prepared value before claiming success.

## Time Entry Rule Set Source

Source basis: the user requested this default after comparing a UI-created Time Entry Rule Set with a loader-created one. Fresh Fusion reads showed Source=REDWOOD_UI on the UI-created header; the replacement header explicitly containing REDWOOD_UI was successfully created through Data Loader and read back with that exact value on 14 October 2026. This confirms persisted Source behavior; UI visibility was not independently verified.

- Scope this default to new Time Entry Rule Sets (RuleType TER) under this Workforce Scheduling Management task. Do not apply it to scheduling, attendance, legacy Time and Labor FSM Time Rule Sets, or Time Calculation Rule Sets without separately supported authoring.
- Put Source=REDWOOD_UI on the workforceRuleSets header record. It is a header attribute, not a Rules V2 root, item, input, payroll type, or message identifier. Author it during creation rather than relying on Fusion to populate an omitted Source.
- Preserve an explicit caller-supplied Source, including an intentional explicit empty/null value supported by the selected contract; distinguish that explicit choice from an omitted field. Do not apply the creation default to an existing Rule Set during unrelated header or rule updates, duplication, deletion, or read-only work. A requested Source correction remains a separately validated update.
- Inspect the exact prepared header source and final immutable archive for the effective Source before approval. Record whether it is an explicit value or an applied default in internal validation evidence. Source is an internal implementation attribute: omit its field name and value from business summaries, Defaults Applied, routine progress/status reports, and approval prose. Keep it in the technical archive and internal evidence needed for validation.
- On a requested post-load status check, read the saved header Source through resolve_existing_rule_set and compare it with the approved value. A successful outer data-set status alone is insufficient. Do not claim UI visibility from Source readback alone.

## Default Completeness for Every Rule

### Fixed Scheduling Violation Types

The four violation types above are fixed defaults, not editable choices. This policy takes precedence over general instructions to preserve supplied values or default only omitted inputs. It does not change evaluation levels, usage flags, or unrelated attendance and Time Entry inputs.

- On create, duplicate, or copy, materialize each template-applicable fixed value. Accept matching supplied values; reject conflicting user input before approval rather than silently overriding it.
- Do not inherit a non-default violation type from a copied source. Prepare the supported default for the new rule and disclose the source-to-default difference before approval. Leave the source unchanged.
- On update, reject any requested change or clear and preserve saved creation-time values. A supplied value identical to the saved supported value is a no-op. Omit violation-type fields from partial updates where supported; when the provider requires them, retain verified saved values only. Never re-default existing rules.
- Report missing or non-default saved values without repairing them. If an update contract requires resubmitting an unsupported value, stop with that limitation; do not silently normalize it.
- Verify creation readback against fixed defaults and update readback against the reviewed baseline. A lookup returning other values does not authorize alternatives. Show materialized fixed defaults in Defaults Applied, not as user choices; retained update values are not newly applied defaults.

### Other Applicable Defaults

Evaluate this table for every rule being created, across all supported templates. Do not limit default application to FTE Validation and Daily Duration or to templates mentioned in a previous request.

1. Resolve the template and its applicable inputs, then evaluate every default's Applies When condition for that rule. Preserve explicit user values, including false and zero. Apply only omitted, applicable values; do not add inputs that the template does not support.
2. For each new scheduling rule with no explicit usage selections, materialize all five usage flags. Use the documented FAIRNESS and WORK_PATTERN_VALIDATION_OVERRIDE exceptions when applicable. Apply evaluation level, period, severity, and header defaults wherever their own conditions apply.
3. Before WMR.DESIGN, inspect the final prepared source for each rule and record the expected effective value, its origin (user selection or applied default), and its serialized value. Also inspect every workforceRulesV2 root for the three required downstream request headers. A proposed default or a value present only in a summary does not satisfy this check. Missing or incorrect applicable defaults or root headers block preview approval.
4. Use Boolean true or false in direct REST JSON and exact lowercase true or false literals in Rules V2 Data Loader text/workbook usage fields. Materialize an enabled usage default as true, never Y. Follow the Boolean serialization check in ora_input_validation.md even when loader metadata declares a one-character String; a conflict is a blocker, not a reason to substitute Y/N. Preserve the separate Rule Set IsDraftFlag Y/N convention.
5. Show only business-facing defaults actually materialized in Defaults Applied; internal defaults such as header Source remain internal even when applied. Before submission, describe them as prepared values. On a user-requested status check, verify the saved inputs of each requested rule through resolve_existing_workforce_rules before describing its defaults as applied in Fusion. A successful outer job label is insufficient when failed counts, missing rules, or mismatched inputs remain.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WMR.DEFAULTS | step | 25 | apply_default | applied->WMR.DESIGN;not_applicable->WMR.DESIGN | WMR.LOOKUP.BREAK_ENTRIES_TIME_CATEGORY | stop | After applicable lookup resolution |
