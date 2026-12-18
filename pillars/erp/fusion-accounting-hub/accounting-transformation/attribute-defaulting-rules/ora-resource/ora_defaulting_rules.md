# Attribute Defaulting Rules Defaults

Source: supplied ADM_fscr rest-contract.md and rule_defaults.py, plus the user's entity-class policy. Policy preferences are not Oracle capability restrictions.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| RuleType | Prefer ORA_CONSTANT | Revenue Accounting (ORA_REV) create, type omitted | No; honor permitted explicit alternatives and obtain missing constant intent | resolve_rule_type_status |
| RuleType | Ask: ORA_COPY or ORA_MAPPING_SET | Purchase transactions (ORA_PT) create, type omitted | No; ORA_CONSTANT excluded by policy | resolve_rule_type_status |
| RuleType | Ask: ORA_COPY or ORA_MAPPING_SET | Accounting Hub transactions (ORA_FAH) create, type omitted | No; ORA_CONSTANT excluded by policy | resolve_rule_type_status |
| RuleType | Preserve subject to context restrictions | Update, type omitted | No conversion; disallowed retained type blocks | resolve_rule |
| Priority | 1 if inventory empty; otherwise max(existing plus batch reservations)+1 | Create, Priority omitted in exact target/context | No; reject invalid/occupied explicit values | resolve_priority |
| Priority | Preserve; exclude current rule from competitors | Update, omitted Priority or uniqueness check | No | resolve_priority |
| StatusCode | Explicit A normally; I when inactive requested | Create | No; honor valid explicit intent | resolve_rule_type_status |
| StatusCode | Preserve | Update, status omitted | No | resolve_rule |
| AttributeRuleId | Omit generated ID; retrieve after execution | Create | No | |
| RestAction | POST, PATCH or DELETE for the explicit operation, only if advertised | Artifact | No | |
| Condition | Unconditional only if no restriction requested and serialization proven; exact No conditions found. is a scoped compatibility representation, not an expression | Create, unconditional intent | No; never replace a requested predicate or omitted update field | |
| Unchanged fields | Preserve; clear Condition only with explicit intent/proven encoding | Update | No | resolve_rule |
| EffectiveStartDate | 1951-01-01 | New mapping-value row, start date omitted | No; preserve an explicit date and every unchanged existing row | |
| EffectiveEndDate | 4712-12-31 | New mapping-value row, end date omitted | No; preserve an explicit date and every unchanged existing row | |
| SourceApplicationId | Populate from the selected ADM source under the user-directed field correspondence | New mapping input | No silent replacement of conflicting explicit input; existing inputs remain unchanged | resolve_source |
| SourceTypeCode | S | Every mapping input prepared by this task | No alternative value permitted; reject conflicting explicit input | |

## Default Application Rules

| Situation | What Happens |
|---|---|
| Priority | Include inactive rules and batch reservations; use max+1, never count+1 or gap filling. Incomplete/malformed/duplicate inventory or overflow/live-bound violation blocks. Do not ask for omitted create priority/status. |
| Concurrency | Refresh inventory before execution. Recomputed generated priorities require a fresh artifact/preview; explicit collisions remain conflicts. Never allocate another priority to retry an uncertain create. |
| Status | Server fallback is I, so serialize A for normal create. Status-only updates preserve other fields; inactivation is not deletion. |
| RuleType timing | Match resolved EntityClass codes, not display labels. Apply preference at ADR.SELECT_VALUE_BRANCH before value lookup; ADR.APPLY_DEFAULTS must not change it. Numeric Priority policy is independent. |
| Other fields | No other invented types, assignments, mapping sets, constants, public SetId, Account Rule names/seeded types, ApplicationId or Description. Inspected implementation sets internal SetId=0. |
| Approval | Defaults and their evidence belong in the owning preview; defaults do not authorize execution. |
| Unconditional evidence | The supplied conversation reports omitted/empty Condition loads failed; exact No conditions found. succeeded and read back empty. Use that encoding only with evidence for the selected environment/adapter or an explicitly scoped controlled test and normal loader approval. This is not a universal Oracle default or proof of the null error's cause. |
| Mapping dates | User-approved defaults are 1951-01-01 through 4712-12-31, corroborated by inspected existing mapping values. Apply each omitted date independently on new rows, then validate range/overlap and disclose the resolved dates. Omitted update dates preserve state; differing existing ranges are evidence, not permission to rewrite them. No date clarification is needed solely because a new row omits dates. |
| Mapping input policy | Apply the user-directed source-field assignment only to new inputs. SourceTypeCode is always S by explicit user policy; no existing-entry lookup is required to default it. Disclose selected values in preparation evidence; do not claim legacy ID equality or proven backend acceptance. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ADR.APPLY_DEFAULTS | decision | 80 | apply_default | applied->ADR.ENFORCE_DESIGN;blocked->ADR.HANDLE_ERROR | ADR.CHECK_DEPENDENCIES | stop | Apply eligible defaults; preserve explicit values and update omissions |
