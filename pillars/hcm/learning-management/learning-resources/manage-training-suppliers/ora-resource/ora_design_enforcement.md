# Manage Training Suppliers Design Enforcement

Creation rules below apply to create requests. The update extension has the following additional design rules.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Preserve identity | Keep the user-provided supplier name without business-name rewriting |
| 2 | Resolve ambiguity | Obtain explicit intent for same-name suppliers and ambiguous contacts |
| 3 | Build proposal | Show provenance, warnings, blockers, and exact proposed action per row |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every supplier row | Blocker |  | Name was derived, defaulted, recommended, or is blank | Require a user-provided name | Yes |
| Description is blank | Warning |  | None | Recommend a short operational description but permit creation | Yes |
| Contact is blank | Warning |  | None | Recommend a contact but permit creation | Yes |
| Same-name suppliers exist | Blocker | inspect_existing_training_suppliers | User has not chosen use-existing or create-another | Show identifiers and statuses and request intent | Yes |
| Set filtering is enabled | Blocker | validate_required_supplier_configuration | Set is absent, inaccessible, ambiguous, or invalid | Require one accessible Set and disclose immutability | Yes |
| Every create proposal | Blocker | validate_training_supplier_dataloader_contract | Direct REST POST, browser creation, or an executor choice is proposed | Use `core.data-loader` with the registered `learningTrainingSuppliers` business object | Yes |
| Supplied or generated source | Blocker | validate_training_supplier_dataloader_contract | Friendly Excel has unknown/duplicate/missing required columns, or the mapped technical source is unavailable or invalid | Correct the business fields or regenerate the friendly XLSX; never expose the raw technical template as the fix | Yes |
| Approved artifact | Blocker | validate_training_supplier_dataloader_contract | Source content or mapping differs from the immutable artifact approved through core.data-loader | Regenerate and approve the new artifact through core.data-loader | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_existing_training_suppliers | Before proposing creation | Existing supplier identifiers and statuses | ora_reference_lookups.md |
| validate_required_supplier_configuration | Required tenant configuration applies | Set and required flexfield values | ora_reference_lookups.md |
| validate_training_supplier_dataloader_contract | Every create request | Registered loader columns, template, keys, and validated source | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TS.ENFORCE_DESIGN | decision | 4 | design_enforcement | passed->TS.READY;blocked->TS.BLOCKED;failure->TS.FAILED | TS.CHECK_DEPENDENCIES | stop | Before handing the exact validated Data Loader source and task context to core.data-loader |

## Update Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Update target | Blocker | inspect_supplier_update_target | Target is absent, ambiguous, inaccessible or differs from baseline | Select/rebase explicitly; retain answers and invalidate old approval | Yes |
| Update fields | Blocker |  | Identity, Set, DFF, materials or deletion requested | Explain unsupported scope; never silently discard supplied changes; status uses live validation and guarded inactivation | Yes |
| Update ZIP | Blocker | validate_training_supplier_dataloader_contract | POST fallback, DELETE, extra roots/children/rows/fields or mismatched keys | Require exact one-row MERGE with RestAction=PATCH | Yes |
| Update approval | Blocker |  | Artifact, proposal, target, mapping or hash differs from approved version | Prepare and approve a new immutable archive | Yes |
| Update readback | Blocker | inspect_supplier_update_target | Changed or untouched fields differ; returned fields are missing | Retain loader result and reconcile with GET only; no automatic retry | Yes |
