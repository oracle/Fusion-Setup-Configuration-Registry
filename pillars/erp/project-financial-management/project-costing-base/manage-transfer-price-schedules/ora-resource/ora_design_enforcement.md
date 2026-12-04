# Transfer Price Schedule Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Create scope and current state | Refuse any existing header or orphan line; do not convert create to update or no-op replay |
| 2 | Rule and interval compatibility | Check typed slots, date coverage and line-within-header policy |
| 3 | Line identity and default | Check per-parent line numbers and one-default limit across the complete intended set |
| 4 | Organization, amount and overlap | Check resolved identities and inclusive pair/type/date conflicts |
| 5 | Native route and preview | Check technical serialization and bind the exact target, task, complete values and package to preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every create | Blocker | find_transfer_price_schedule_state | Name or parent-qualified line already exists; state read incomplete or inconsistent | Refuse existing-record changes and replay. Use a genuinely absent name after a fresh read | No automatic update, rename or retry |
| Every line | Blocker | resolve_transfer_price_schedule_rules | Neither rule is supplied, a typed slot is wrong, or the rule interval fails to cover the whole line interval | Use at least one exact eligible rule in its matching slot; rule coverage is approved FSCR policy | Correct input and revalidate |
| Header and lines | Blocker | | A line interval is outside the header interval | Keep the line within the header, including an open-end restriction when the header is closed; this is approved FSCR policy | Correct input before preview |
| Multiple intended lines | Blocker | | SortOrder duplicates within the parent, or more than one DefaultFlag Y | Assign distinct positive line numbers and at most one default across all dates and amount types | No silent renumbering or flag reset |
| Fallback intent | Blocker | | No default line without an explicit decision accepting unmatched-transaction failure | Normally choose one default line with the intended rules; SortOrder is identity and does not override organization specificity | Customer may explicitly choose no default |
| Nondefault line | Blocker | resolve_transfer_price_schedule_organizations | Provider missing or any supplied portable organization name ambiguous/ineligible | Resolve the provider and optional receiver before package construction | No guessed identity or organization creation |
| Same organization pair | Blocker | | Intended lines have inclusive date overlap and the same amount type, or either is COST_REVENUE | Separate intervals or use a valid nonconflicting design. Treat null as the same absent role for pair comparison; one-default uniqueness independently protects both-null default lines | Correct design before preview; do not claim a default bypasses all database overlap checks |
| Amount type | Blocker | resolve_transfer_price_schedule_amount_type | Selected code is not currently enabled/effective; combined code not returned | Use the actual supported code | No substitution without new preview |
| Organization-specific native fields | Blocker | resolve_transfer_price_schedule_organizations | Reference-context/date serialization cannot be established without inventing or writing joined organization values | Hold the affected line; establish the exact native context first. Organization dates are distinct from line dates | No sentinel dates or changes to organization setup |
| Operation scope | Blocker | | Update, rename, end-date change, deletion, raw presence experiments, replay, DFF or downstream assignment requested | Route a separately reviewed change to its owning operation/task. Keep matching-attribute invalidation and usage restrictions out of this create operation | No scope expansion during loading |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_transfer_price_schedule_state | Every create and verification | Complete baseline, absence and independent header/line results | ora_reference_lookups.md |
| resolve_transfer_price_schedule_rules | Every supplied rule | Exact typed name, calculation attributes and dates | ora_reference_lookups.md |
| resolve_transfer_price_schedule_amount_type | Every line | Current enabled/effective code | ora_reference_lookups.md |
| resolve_transfer_price_schedule_organizations | Organization name supplied | Unique current eligible identity and established native context | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPS.DESIGN | decision | 5 | design_enforcement | compliant->TPS.EXECUTION_GATE;blocked->TPS.ISSUES | TPS.DEPENDENCIES | stop | Enforce the approved create-only business design before immutable package preview |
