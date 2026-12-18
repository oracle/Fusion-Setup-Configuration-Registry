# Areas of Responsibility Templates Defaulting Rules

## Purpose

Defines source-backed defaults, preservation behavior, and no-default rules for
Areas of Responsibility Templates. This file does not own input validation,
lookup mechanics, design policy, payload construction, or execution routing.

## Defaulting Precedence

| Priority | Condition | Required Action | Outcome |
|---|---|---|---|
| 1 | A valid explicit value is supplied and user override is allowed | Preserve the supplied value; for TemplateScope Required Flag, normalize an explicit `Y`, `N`, or unambiguous boolean equivalent | preserved |
| 2 | TemplateScope Required Flag is omitted and scope-specific language explicitly says `required`, `mandatory`, or `must` | Set `AttributeRequired` to `Y` | applied |
| 3 | TemplateScope Required Flag is omitted without that scope-specific language | Set `AttributeRequired` to `N` | applied |
| 4 | An edit omits a field that must retain its current value, other than TemplateScope Required Flag | Preserve the freshly read current value | preserved |
| 5 | Exactly one other Standard Defaults row applies | Apply that default | applied |
| 6 | No defaulting or preservation rule applies | Make no change | not_required |
| 7 | A required resolver is unresolved, ambiguous, or failed | Apply no value and stop | blocked |
| 8 | Multiple conflicting default rows apply to the same field | Apply no value and stop | blocked |
| 9 | A supplied value conflicts with a non-overridable default | Apply no value and stop | blocked |

## Standard Defaults

| Field | Default Value | Applies When | Can User Override? | Resolver | If Unavailable or Invalid |
|---|---|---|---|---|---|
| List status | Active | No status filter is supplied | Yes |  | Block when Active is not supported by the current registered object |
| List limit | 25 | Every collection page | Yes |  | Block an explicit unbounded or invalid limit |
| List offset | 0 | The initial collection page omits offset | No |  | Block when the initial offset is invalid |
| TemplateScope Required Flag | N | A TemplateScope row omits Required Flag and scope-specific language does not explicitly say `required`, `mandatory`, or `must` | Yes |  | Block conflicting or invalid explicit values; do not guess |

## Preservation and No-Default Rules

| Field or Situation | Applies When | Required Behavior | Outcome |
|---|---|---|---|
| Omitted edit value | An edit omits an existing value other than TemplateScope Required Flag | Preserve the fresh current value | preserved |
| TemplateScope Required Flag intent | Required Flag is omitted and scope-specific language explicitly says `required`, `mandatory`, or `must` | Set `AttributeRequired` to `Y`; match case-insensitively and do not borrow intent from unrelated prose or another scope row | applied |
| Template identity, mutation field, scope other than TemplateScope Required Flag, criterion, representative, date, or approval | The value is omitted | Never infer or default it | not_required |
| Explicit validated list value | A supported bounded value is supplied | Preserve it instead of applying the list default | preserved |
| Registered-object mismatch | A proposed value is unsupported | Stop and report catalog mismatch; do not substitute another value | blocked |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AORT.DEFAULTS | decision | 5 | apply_default | applied->AORT.ENFORCE;preserved->AORT.ENFORCE;not_required->AORT.ENFORCE;blocked->AORT.ERROR | AORT.READ | stop | After validation, current-state reads, and required resolvers are complete |
