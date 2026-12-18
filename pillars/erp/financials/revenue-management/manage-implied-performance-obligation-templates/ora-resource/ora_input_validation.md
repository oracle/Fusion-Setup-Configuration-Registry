# Validate the request

Identify a template by its exact Name. Reject a repeated create key, an absent update target, a changed identity, conflicting changes and an invalid row anywhere in a batch. Check the task, environment, release, ZIP members, CSV headers and baseline hash before preparing a candidate. Header names allow 60 characters and descriptions 240. Require Name, Satisfaction Method, Enabled and Currency for a header create. Ask for the intended promised detail and triggering conditions before treating a new definition as complete. For a Description update, review the target template’s translation rows and disclose any linked Description change before confirmation. If translation preservation is mandatory and the update can propagate, stop.

Fusion assigns node sequence numbers within each export. Validate positive sequences and unique positions within the same service XML file and hierarchy level. The header, translations and details belong to ImpliedPerformanceObligationTemplate.xml. Preserve the current-data metadata byte for byte in the import candidate. Reconcile an independent export by business key and retain its original metadata.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IPOB.INPUT | decision | 10 | validate_input | valid->IPOB.LOOKUP;invalid->RETURN_ISSUES | none | stop | Every request |

## Header input checks before preview

During intake, treat a required string containing only whitespace as missing. Check Enabled against the target's Yes and No choices. Resolve the requested satisfaction method (Require complete or Allow partial) and currency to their FSM codes using current target reference evidence. Ask for a verified mapping if a value cannot be resolved. A successful adapter normalization alone does not verify lookup membership.

## Business rules for a complete template in the setup UI

Apply these checks when reviewing a proposed template design. For a description-only FSM update, preserve the existing promised details and conditions. The supported import package carries the header update and does not serialize condition edits.

| Design input | Check before accepting the design |
| --- | --- |
| Name and conditions | Reject an exact duplicate name on create (VRM-3765333). A complete template, including a disabled template, needs at least one condition (VRM-3765369). Removing its last condition also prevents saving. |
| Promised detail | Resolve either an Item by organization and item number or a Memo Line by set and name. Verify the UOM after selecting the reference. |
| Derive from related line | When cleared, require Currency and a positive Quantity. With derivation selected, the UI permits both to be blank. The qualified offline FSM header-create contract still requires Currency. |
| Satisfaction measurement model | With Devolve Performance Obligation set to No, Quantity and Period can use a blank Performance Satisfaction Plan. Percentage requires a resolved plan. |
| Devolve Performance Obligation | With Devolve set to Yes, require the Period model (VRM-3765453) and a resolved Performance Satisfaction Plan. |
| Amounts | When supplied, Cost Amount, Unit List Price and Base Price must each be zero or positive. Check Quantity separately because zero fails when Quantity is required. |

Use the target's displayed precision when reviewing a UI value with the implementor. Confirm saved values by reopening the template. UI display precision does not establish the precision accepted by an FSM import.
