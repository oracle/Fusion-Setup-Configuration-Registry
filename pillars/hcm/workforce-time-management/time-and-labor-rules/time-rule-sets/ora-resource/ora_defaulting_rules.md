# Time Rule Sets defaulting rules

Source: the requested runtime defaults for Time Rule Set parent and member CSV rows, corrected by the observed parent-import and member-verification results.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| RuleType | Exact native code from the explicitly requested business type; no assumed type default | A parent row is prepared and a business type was explicitly requested | No | resolve_parent_rule_set_type |
| ViewInstanceName | RuleSetsVO | ViewInstanceName is blank on a parent row in ORA_HWM_RULE_SET.csv | No | |
| GroupingKey | Copy RuleSetName from the same row | GroupingKey is blank on a parent row in ORA_HWM_RULE_SET.csv | No | |
| EffectiveEndDate | 4712/12/31 | EffectiveEndDate is blank on a new parent row in ORA_HWM_RULE_SET.csv | No | |
| RuleSetUnqId | Leave blank in a new parent input row; Fusion assigns the committed value | A new parent row in ORA_HWM_RULE_SET.csv is prepared | Yes | |
| ViewInstanceName | RuleSetMbrsVO | ViewInstanceName is blank on a member row in ORA_HWM_RULE_SET_MBR.csv | No | |
| RuleSetUnqId | Copy the committed RuleSetUnqId from the matching parent row in the authoritative current Time Rule Sets export | A member row in ORA_HWM_RULE_SET_MBR.csv is prepared after parent commit and export refresh | Yes | resolve_parent_rule_set_unique_id |
| GroupingKey | Concatenate the committed RuleSetUnqId, a comma, and ProcessingOrder with no spaces | A member row in ORA_HWM_RULE_SET_MBR.csv is prepared after RuleSetUnqId is resolved | Yes | |
| ProcessingOrder | One greater than the highest exported positive order for the committed parent | A new member is added to an existing Rule Set and the user does not supply an order | No | resolve_parent_rule_set_unique_id |
| MemberType | `RULESET` | The requested member is a child Time Rule Set and MemberType is unset | No | resolve_member_child_rule_set |
| RuleSetName1 | Exact verified child Rule Set name | MemberType is `RULESET` and the child has resolved uniquely | No | resolve_member_child_rule_set |

## Effective Start Date Selection

| Situation | Value to Use | What Must Not Happen |
|---|---|---|
| A user provides an Effective Start Date | Retain it for validation and explicit user confirmation | Do not assume that supplying the date confirms it, or substitute today's date |
| A user does not provide an Effective Start Date | Leave it unresolved and ask the user for the date | Do not default to the current date or infer another date |
| The user confirms the exact proposed date | Use only that confirmed date in preparation and summary | Do not replace or alter the confirmed value |
| The proposed date changes | Obtain confirmation for the changed date | Do not carry forward confirmation for a different date |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RULESET.APPLY_DEFAULTS | step | 6 | apply_default | defaulted->RULESET.RESOLVE_MEMBER_PARENT;not_applicable->RULESET.RESOLVE_MEMBER_PARENT;failed->RULESET.DEFAULT_ERROR | RULESET.CONFIRM_EFFECTIVE_DATE | stop | A Time Rule Set parent CSV row is prepared after effective-date confirmation, or an unchanged approved operation continues with its confirmed date |
| RULESET.APPLY_MEMBER_DEFAULTS | step | 8 | apply_default | defaulted->RULESET.VALIDATE_INPUT;not_applicable->RULESET.VALIDATE_INPUT;failed->RULESET.DEFAULT_ERROR | RULESET.RESOLVE_MEMBER_PARENT | stop | A Time Rule Set member CSV row is prepared |
