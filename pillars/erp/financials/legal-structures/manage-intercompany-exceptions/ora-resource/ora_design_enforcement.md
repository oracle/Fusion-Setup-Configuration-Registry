# Manage Intercompany Exceptions Design Enforcement

These are setup rules. They do not establish transaction-processing symmetry or launch business ESS activities.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and existing state | Resolve legal entities and validate the native baseline |
| 2 | Desired state | Apply new-row defaults or preserve the selected existing row |
| 3 | Change assessment | Classify each pair as new, explicit update, no-op or blocked |
| 4 | Package and preview | Return only intended changes and evidence to the caller's normal Data Loader preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every pair | blocking | resolve_legal_entity | Either legal entity is unresolved, ambiguous, or supplied name/identifier disagree | Use unique canonical identifiers; numeric IDs remain evidence, not CSV inputs | Correct input and revalidate |
| Effective dates | blocking | resolve_legal_entity | End precedes start; interval exceeds a nonnull legal-entity validity bound; business date/timezone needed for a default is unknown | Confirm dates and record the business date. This skill's interval-fit check is a conservative design policy, not a claim about importer rejection | Explicit corrected dates |
| Business task and transport | blocking | select_association_baseline | Original business-task hierarchy package used; alternate metadata relabeled; wrong type/context, shape or target | Keep Run Book task XLE_MANAGE_INTERCOMPANY_EXCEPTIONS and native transport XLE_MANAGE_ASSOCIATED_BUSINESS_ENTITIES separate; retain actual exported metadata | Re-export through declared stage |
| Existing pair under ensure or create | blocking | select_association_baseline | Requested fields differ from existing state and no explicit update intent exists | Exact desired match is no-op; otherwise request a specific supported update. Omitted dates do not request changes | No silent overwrite |
| Ensure with no explicit dates | blocking | select_association_baseline | Existing row starts in the future or is end-dated on/before the recorded business date | Disclose existing dates; clarify desired effective period or explicit clear. Do not report an expired association as active | Explicit supported end-date update only |
| Existing pair start-date change | blocking | select_association_baseline | Requested EffectiveFrom differs from existing start, or multiple historical episodes exist | Importer selects MAX(EFFECTIVE_FROM) for type+subject+object and can ignore incoming start. Do not promise a new period or changed start | No automatic fix |
| Explicit update | blocking | select_association_baseline | Pair does not exist; end-date omission becomes blank; unrequested business or DFF data changes | Require existing row, retain original start and unrequested fields; only explicit clear produces blank end date | Rebuild selected row from baseline |
| New pair | blocking | select_association_baseline | Existing pair would be recreated, or other context's helper/DFF/audit values copied | Use a blank 40-cell row, fill only canonical required inputs and supported dates | Rebuild new row |
| Scope and direction | blocking | select_association_baseline | Unrequested baseline rows, implicit reverse pairs, unrelated contexts, or conflicting duplicate pairs appear | Include only requested absent pairs or explicitly changed rows. All no-op requests return without import | Remove unintended rows before approval |
| Self association | review | resolve_legal_entity | Subject equals object and user has not explicitly confirmed the business intent | Disclose self association and obtain specific intent; do not claim Fusion universally forbids it. Creation is not live-qualified by this skill's tests | Explicit business confirmation and normal validation |
| Unsupported operations | blocking | | Delete, context/seed change, custom DFF edits, historical new episodes or transaction validation requested | Explain supported create/ensure/end-date-update scope; preserve existing configuration | No silent fallback |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_legal_entity | Every pair | Canonical identities and nonnull date bounds | ora_reference_lookups.md |
| select_association_baseline | Every package or existing-state comparison | Native package identity, context/type, complete header, existing rows and selected change diff | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICEX.DESIGN | decision | 50 | design_enforcement | compliant->ICEX.GATE;blocked->ICEX.ISSUES | ICEX.DEFAULTS | stop | Every requested pair and proposed outgoing row |
