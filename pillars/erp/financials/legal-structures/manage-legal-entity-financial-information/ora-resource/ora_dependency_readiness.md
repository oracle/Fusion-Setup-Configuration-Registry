# Dependency readiness

This task changes financial attributes on an existing legal entity. Related setup retains its owning workflow. Dependencies are conditional on the requested financial field; this resource does not create them or select cross-task execution order.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| LEFI_PARENT | Existing legal entity | Yes | Every row | Verify | Current public legalEntitiesLOV response | resolve_legal_entity_financial_parent | Financial information is keyed to the legal entity, not an independently named record | Route an absent parent to Manage Legal Entity; do not create it through this task | Validated parent identity and preserved Name |
| LEFI_COUNTRY | Existing legal country and required native country name | Yes | Every submitted parent row under the supported native financial-update encoding | Verify | Current same-target parent-owner read or qualified scoped owner-export receipt; otherwise explicit existing-country input plus current owner country-reference receipt | resolve_financial_owner_evidence | Native Country resolution uses TerritoryShortName; financial context and optional code columns do not replace it. The normal parent LOV omits country | Use the narrowly scoped owner export when the preferred read cannot supply the dependency and export is permitted. Ask only for remaining missing business facts. No parent change, UI or financial-task data export | Required TerritoryShortName, existing legal country and provenance; optional codes must be consistent; explicit stored financial context only when needed |
| LEFI_MAPPING | Applicable financial flexfield definition | Conditional | Requested context/custom field lacks an explicit compatible source-backed mapping | Verify | Current exact-task financial template and same-target configuration definitions returned by the owning DFF workflow | resolve_financial_field_contract | Context and configuration decide meaning, native code, requiredness and dependencies | Discover the field contract through the declared resolver; do not require the user to supply internal columns. Return only an actual unresolved mapping or authorization gap | Applicable global/context field matrix and source evidence |
| LEFI_VALUE_SET | Segment validation definition | Conditional | A requested segment references a value set | Verify | Fresh public valueSets and configured validationTable metadata | resolve_financial_value_set | A text label cannot establish format, range, referenced object or stored key | Resolve each distinct requested value set once per current target/request and validate its actual type | Datatype, limits, predicates and ID/value representation |
| LEFI_REFERENCE | Eligible existing reference | Conditional | Requested field uses an enumerated or table-backed value | Verify | Supported reference GET, compatible source-backed mapping or fresh owning-workflow receipt | resolve_financial_reference_value | Native code and display label can differ across contexts | Resolve uniquely and apply the configured predicates before upload | Exact native stored value and eligibility evidence where applicable |
| LEFI_OWNER | Specialized reference or additional parent context | Conditional | The configured table/native rule requires evidence beyond the mandatory parent-country check | Verify | Current same-target receipt from the owning setup workflow | resolve_financial_owner_evidence | Specialized references have distinct keys | Return the exact owning-workflow handoff if absent. Do not require a calendar or supplier-site dependency for unrelated optional fields | Exact existing context/reference or precise unresolved issue |
| LEFI_CALENDAR | Existing accounting calendar | Conditional | A documented calendar association lacks validated owning-workflow evidence | Blocked | Fresh evidence returned by the accounting-calendar owning workflow | | Calendar labels and internal IDs are not interchangeable | Use Manage Accounting Calendars for creation or reference resolution; pass its exact native mapped value | Validated calendar reference and mapping |
| LEFI_RELATED | Legal registrations, tax profiles, reporting units, addresses or ledger assignments | Conditional | Requested design relies on those objects or tries to change their fields | Blocked | Owning setup workflows | | A multi-object native package does not transfer ownership of related setup to this skill | Route each related change to its own task. Return here with fresh dependency evidence | Owning-task completion/reference evidence |

Conditional blocked rows remain blocked until the owning workflow returns complete authoritative evidence for the exact mapping/reference. Verify rows use their declared resolver; a local handoff does not authorize an undocumented API or change the other workflow's execution order.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required fresh evidence establishes the exact dependency | Only reads selected by the declared resolver/owner route |
| Missing | A complete supported lookup establishes absence | Parent GET is allowed; creation belongs to the owning workflow |
| Ambiguous | Multiple matches, conflicting keys or unclear business mapping | Stop; no automatic selection or creation |
| Unverified | Failed/partial lookup or missing compatible mapping evidence | Stop the dependent row; no synthetic defaults |

Country example: Oracle's [India withholding reconciliation guidance](https://docs.oracle.com/en/cloud/saas/financials/25d/fauap/receivables-receipt-processing-with-withholding-tax-amounts.html) associates an accounting calendar through this task and places PAN in Manage Legal Entity Registrations. This older country topic is context guidance, not a CSV-column mapping or a generic calendar default; the current-release equivalent was unavailable.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LEFI.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->LEFI.DEFAULTS;blocked->RETURN_ISSUES | LEFI.REFERENCE_VALUE | stop | Resolved parent, mandatory native country context, field contract and requested conditional dependencies |
