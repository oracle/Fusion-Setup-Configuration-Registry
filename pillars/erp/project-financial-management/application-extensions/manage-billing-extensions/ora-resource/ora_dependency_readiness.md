# Billing extension dependencies

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MBE_DEPENDENCIES | decision | 20 | resolve_dependency | satisfied->MBE_REFERENCES;blocked->MBE_STOP | MBE_VALIDATE | stop | Validated request |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| existing_extension | Existing billing extension or installed procedure source | Yes | Update, restoration, copy or create_from_installed | Verify | Complete selected-target definition | resolve_billing_extension | Identity and editability must be unambiguous | Resolve the exact source independently; new initialization reuses only its ProcedureName, never a failed lookup as insert intent | Current values, installed procedure and editability context |
| event_type | Existing eligible Event Type | Conditional | Event Type is selected | Verify | Target event REST lookup; for Invoice classification missing from REST, current populated Manage Event Types export | resolve_billing_event_type | Selected event must match Call Process; Invoice requires non-prepayment | Resolve the exact event and final Event Description; when REST omits Invoice prepayment classification, use resolve_billing_event_prepayment. Revenue needs no prepayment lookup/export | Event identity, name, process eligibility and Invoice-only prepayment evidence |
| cost_plan_type | Existing eligible Cost Plan Type | Conditional | Cost Plan Type is selected | Verify | Target financial-plan reference | resolve_billing_cost_plan_type | Selected plan must support cost planning | Select a cost-bearing plan type | Plan identity, name and plan option |

Event Type and Cost Plan Type are LOV references. Their owning tasks maintain
the referenced setup. Do not create prerequisite records implicitly. Period
Profiles and Spread Curves are not prerequisites for this task and do not
control the inspected Cost Plan Type selector.

For an Event Type unresolved through REST and the declared CSV export, apply
the Seeded Event Type selection fallback in ora_reference_lookups.md before
blocking the dependency. Reuse the user's compatible prior seeded selection;
otherwise display references/seed-event-types.md and request one selection.
Its listed entries are SME-confirmed non-prepayment. Record that evidence source
instead of claiming the failed lookup/export verified the choice.

## Downstream usage

Invoice Methods, Revenue Methods and contract-plan assignments consume a defined
extension; they are not prerequisites for defining it. Assignment and billing
execution belong to their owning tasks. A plan assignment must be Active for
processing. Changing an extension does not itself run billing or assign it to a
method. Percent-spent calculation data and budget/forecast readiness are
downstream processing requirements, not extra extension inputs.
