# Manage Training Suppliers Dependency Readiness

Creation requirements below apply only to create. Updates preserve the existing Set and DFF values and use fresh functional access plus replacement-contact visibility.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Contact person | Resolve uniquely when supplied; otherwise allow correction or removal |
| 2 | Existing suppliers | Read same-name tenant records and obtain the user's intent when matches exist |
| 3 | Tenant configuration | Resolve required flexfields and an accessible immutable Set when enabled |
| 4 | Data Loader contract and source | Validate registered `learningTrainingSuppliers` metadata, parse friendly Excel or validate technical Excel/DAT, and map friendly rows internally |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TS.CONTACT | Accessible HCM person | No | Contact is supplied | Lookup or Blocked | User-provided person identifier | resolve_contact_person | Prevents linking the wrong person | Select one match, correct the value, or remove the optional contact | contactPersonId, contactPersonDisplayName |
| TS.EXISTING | Existing training suppliers | Yes | Before every create proposal | Lookup | User-provided supplier name | inspect_existing_training_suppliers | Names are not guaranteed unique | Choose an existing record or explicitly create another same-name supplier | Existing identifiers and statuses |
| TS.CONFIG | Set and configured flexfields | Conditional | Tenant configuration requires them | Lookup or Blocked | Tenant configuration and user values | validate_required_supplier_configuration | Required tenant values must be valid and accessible | Supply the required Set or segment values | Set and flexfield values |
| TS.DATALOADER | Data Loader contract and source | Yes | Before every create proposal | Lookup or Blocked | Fusion Data Loader metadata plus friendly intake or technical source | validate_training_supplier_dataloader_contract | Customer fields must map to the registered object without exposing its raw schema | Supply business values in the friendly XLSX, or provide a valid technical Excel/DAT source | Validated friendly mapping, field catalog and immutable technical source |

## Dependency Classification

For TS.CONFIG, use the supplier DFF applicability decision in the parent foundation
assessment. Verified absence of applicable required and supplied DFF values means
no DFF processing or deployment check. Shared child metadata alone is not a reason
to require deployment. Retain required-field checks when applicable and block on
unknown metadata or unsupported supplied fields rather than discarding values.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every applicable dependency is resolved | Yes |
| Selection required | Multiple people or existing same-name suppliers need user intent | Lookup yes; create no |
| Blocked | A required tenant value is missing or invalid | Lookup yes; create no |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TS.CHECK_DEPENDENCIES | decision | 3 | resolve_dependency | satisfied->TS.ENFORCE_DESIGN;selection_required->TS.BLOCKED;blocked->TS.BLOCKED;failure->TS.FAILED | TS.RESOLVE_REFERENCES | stop | After applicable reference lookups complete |

## Update Dependencies

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TS.UPDATE_TARGET | Existing accessible supplier | Yes | Update only | Lookup or Blocked | User-selected number, ID or exact name | inspect_supplier_update_target | Never create on a miss or assume name uniqueness | Select one existing record | Bound ID, number and snapshot |
| TS.UPDATE_LOADER | PATCH loader schema | Yes | Update only | Lookup or Blocked | Live registration and DAT template | validate_training_supplier_dataloader_contract | Update must use exact supported keys and fields | Correct metadata or input; no alternative executor | Immutable PATCH archive |

Update preparation requires current login-derived access, foundation evidence and
the update-template receipt bound to the same request/run. Unchanged DFF values
are preserved, not replaced by creation defaults. Clearing remains blocked until
its capability gate passes; an explicit fixed-target test probe is separately
marked in the proposal and requires the same exact approval.
