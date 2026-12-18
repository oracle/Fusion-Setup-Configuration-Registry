# Workforce Management Rule Sets Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Header and template inputs | Validate the Rule Set header and template-specific inputs. |
| 2 | Existing state | Resolve current Rule Set and Rule V2 state for an update or delete. |
| 3 | Reference values | Resolve documented LOV selections to exact stored values. |
| 4 | Defaults | Apply only documented defaults and preserve supplied values. |
| 5 | Design gates | Enforce payload separation, template behavior, and draft/publish rules. |
| 6 | Complete Summary | Generate the business-only Complete Summary from verified structured values after validation, lookup resolution, defaulting, and design enforcement. |
| 7 | Execution approval | Hand the Complete Summary to the unchanged provider-owned approval process before any write. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| rule_type | Rule Type | Yes | A Rule Set is created or updated | Lookup | commonLookupsLOV | resolve_rule_type | RuleType must be a code, not a display label | Select one returned Rule Type | RuleType code |
| rule_template | Rule template | Yes | A workforce rule is created or updated | Lookup | workforceRuleTemplatesLOV | resolve_rule_template | TemplateCode selects the input contract | Select one template valid for the RuleType | TemplateCode and template metadata |
| current_rule_set | Current Rule Set | Yes | An existing Rule Set is updated or published | Lookup | workforceRuleSets GET | resolve_existing_rule_set | Preserve the server identity and current state | Supply an exact RuleSetId or select one exact result | RuleSetId and current Rule Set fields |
| current_workforce_rules | Current Rules V2 state | Yes | A workforce rule is updated or deleted | Lookup | workforceRulesV2 GET | resolve_existing_workforce_rules | Update and delete require the current WorkforceRuleId and parent identity | Resolve the parent Rule Set first | WorkforceRuleId, WorkforceRuleSetId, TemplateCode |
| fixed_duration | Fixed Duration | Yes | An attendance Period is Fixed | Lookup | repeatingTimePeriodsLOV | resolve_fixed_duration | Fixed attendance periods require the provider identity, not a display name | Select exactly one returned Name | inputs.FIXED_DURATION: RepeatingTmPeriodId |
| absence_type | Type of Absence | Yes | Unplanned Absence is selected | Lookup | absenceTypesLOV | resolve_absence_type | The absence selection is scoped to the logged-in user's PersonId | Select exactly one returned AbsenceTypeName | inputs.TYPE_OF_ABSENCE: integer AbsenceTypeId |
| conditions | Conditions authoring contract | Yes | A scheduling or attendance Rule Set is to be published | Not Applicable | No supplied Conditions design | | The source requires Conditions for scheduling or attendance publish but excludes them from this authoring scope | Keep the Rule Set as draft until a Conditions design is supplied | No Conditions value; `IsDraftFlag=Y` |
| break_payroll_time_type | Resolved Payroll Time Type | Yes | Break Validation creates or changes How to Identify Break Entry | Lookup | timeCardFieldValues | resolve_break_payroll_time_type | The break entry must use the selected payroll time-type stored code | Resolve the name and legislative data group before artifact preparation | inputs.BREAK_TIME_ENTRY, selected DisplayValue |
| break_alternate_message | Resolved alternate message | Conditional | Break Validation selects or changes Message to Use Instead of Default | Lookup | workforceRuleMessagesLOV | resolve_break_alternate_message | Selected message must use its returned bare name | Resolve one message before archive preparation; optional input is omitted on new rules when unselected | inputs.CODE_FOR_ALTERNATE_MESSAGE, selected MessageName |
| break_entries_time_category | Resolved Time Category | Conditional | Break Validation selects or changes Entries to Check if Break Needed | Lookup | timeCategoriesLOV and the verified stored-value contract | resolve_break_entries_time_category | The selected Time Category identifier must match the rule input | Resolve one category and use its integer identifier; no repeated inference confirmation is required under the verified contract | TcatId, TcatName, integer WORKED_TIME_CONDITION |
| absence_lookup_person | Person linked to the authorized Fusion account | Conditional | Type of Absence lookup requires PersonId | Lookup | userAccounts and authenticated username | resolve_absence_lookup_person | PersonId scopes available absence types | Resolve the authorized account before querying absence types; stop if no linked person exists | logged_in_person_id |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required value is supplied in its validated REST form | No |
| Lookup | A displayed value, existing identity, or template selection must be resolved | Yes |
| Blocked | A required operation-case, Conditions, or metadata-generated LOV contract remains TBD | No |
| Not Applicable | The supplied request does not use the conditional dependency | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WMR.DEPENDENCIES | step | 2 | resolve_dependency | ready->WMR.LOOKUP.RULE_TYPE;blocked->WMR.ERROR | WMR.VALIDATE | stop | Always |
