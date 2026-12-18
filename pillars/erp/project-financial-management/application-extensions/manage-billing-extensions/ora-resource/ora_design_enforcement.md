# Billing extension design enforcement

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MBE_DESIGN | decision | 50 | design_enforcement | allowed->MBE_GATE;held->MBE_STOP | MBE_DEFAULTS | stop | Intended final state is available |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Operation boundary | Allow full-row unchanged copies, new installed-procedure initialization and whitelisted nonempty updates/restoration; hold partial columns, existing-record clearing, rename, retirement, flexfield migration and procedure deployment |
| 2 | State restrictions | Evaluate Process Configurator, predefined, assignment and related-event restrictions on the actual target |
| 3 | Preservation | Compare complete before/intended-after state and prevent unrelated changes |
| 4 | Runtime readiness | Require local native package/manifest integrity and every owning workflow prerequisite; do not infer native acceptance |
| 5 | Approval | Generation, design review and test plans are not approval of a live payload |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any Process Configurator Invoice or Process Configurator Revenue change | Error | | Definition is read-only outside application seed processing | Preserve it; do not enter seed mode | No |
| Existing application-created target update | Error | | Name, Procedure, Order, Amount, Percentage, Transaction Independent, Call Process or call-location flags would change | Preserve protected attributes; a customer copy is a separate new identity and must leave this source unchanged | No |
| Any method assignment exists | Error | | Name, Order, Amount, Percentage, From Date or Call Process would change | Preserve these fields; inactive assignments still count as use | No |
| Any related billing event exists | Error | | Procedure, Order, Amount, Percentage, From Date, Call Process, Transaction Independent or call-location flags would change | Preserve these fields; no event-status or date exemption | No |
| Event Type change | Error | | Reference compatibility or final Event Description is not established | Complete the event reference and explicit final-description requirements | No |
| Copy definition | Error | | Exact current source or target uniqueness is unresolved, source would change, or preparation changes more than name and customer marker | Require complete current source, distinct new name, installed procedure reuse and PredefinedFlag N; native acceptance and independent readback are mandatory | No |
| New installed-procedure initialization | Error | | Source ProcedureName or target uniqueness unresolved, protected source selected, unsupported initial fields, source mutation, procedure/marker override or flexfield migration | Use create_from_installed only; preserve source, initialize a distinct customer record using its own explicit values/defaults, verify native acceptance independently | No |
| Existing-record rename, delete, end-date or clear; DFF migration or procedure deployment | Error | | Request is outside the reviewed existing-setting update scope | Preserve current state; new-record EndDateActive and blank optional initialization are distinct from existing-record retirement or clearing | No |
| Delete context | Error | | An extension is application-created or has any billing-method assignment | Preserve the record; no cascade deletion or retirement is selected | No |
| Proposed full-row update | Error | | Non-whitelisted delta, clearing, change from original absence, stale/unverified source receipt or missing comparison manifest | Preserve all 33 native columns and hold unsupported clearing/partial operations; native terminal status and independent comparison are required | No |

## Field selection boundary

Description, Event Type with final Event Description, and Cost Plan Type are the
reviewed initial existing-settings proposal. Their absence from the
predefined-only locked list is not a guarantee of current-target editability.
Never use application seed-data processing to bypass a field restriction.
