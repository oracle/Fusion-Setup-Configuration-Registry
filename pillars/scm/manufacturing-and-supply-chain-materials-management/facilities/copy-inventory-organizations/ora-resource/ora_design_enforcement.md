# Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Source selection | Error | | Source eligibility, plant classification where relevant, or expected master organization is unresolved. The source is an item organization or is enabled for contract manufacturing or item sourcing | Use current, environment-bound evidence for the exact source. A master source becomes the new organization's master. A child source contributes its existing master | Yes, before capture |
| Target selection | Error | | Location identity or uniqueness of a target name or code is unknown or conflicts with existing data | Use current, environment-bound evidence for locations and target uniqueness. Resolve any conflict before starting a new validation session | Yes, before capture |
| Plant parameters or locators selected | Error | | Plant parameters are selected for a non-plant or without both subinventory structure and locators. Locators are selected without subinventory structure | Correct the selection and capture a new source. Inventory organization parameters accompany the base copy | Yes, with a corrected source |
| Organization data security selected | Error | | Explicit scope for copying source user assignments to all target organizations is missing | Include the access effect and exact targets in the reviewed task scope before handing off to Data Loader approval | Yes, through explicit scope |
| Data Loader handoff | Error | | The selected environment lacks the exact RAW_REST business object, the registered parent and child metadata, the supported POST operation, or evidence that the loader preserves the required array and linkage semantics | Require the routed runtime preflight to confirm the contract. Reconcile metadata and validate again before preview | Yes, after metadata is corrected or verified |

Use the captured source and current evidence already supplied for the selected
project and environment. Where evidence is missing, return the required facts
as blockers for the implementation owner.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COPYORG.ENFORCE_DESIGN | decision | 2 | design_enforcement | compliant->COPYORG.CHECK_HANDOFF;blocked->COPYORG.BLOCKED | COPYORG.VALIDATE_INPUT | stop | Check design, target-environment evidence, and the Data Loader mapping before preview |
