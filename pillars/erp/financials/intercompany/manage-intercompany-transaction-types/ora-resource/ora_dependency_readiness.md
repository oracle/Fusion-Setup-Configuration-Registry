# Intercompany Transaction Type Dependency Readiness

Dependencies follow the selected read, create or explicit update operation.
This task never creates organizations, conversion rates, agreements or deployed
flexfield definitions. Native usage restrictions remain pending import checks;
they are not invented read-only lookup dependencies.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Same-task package contract | For import, validate original XML, CSV membership and parent/child columns; a declared read-only query needs no load package |
| 2 | Operation and business decisions | Establish read/create/update and standard/multitier intent; preserve omitted update choices |
| 3 | Existing transaction type | Complete exact identity discovery and full-definition comparison; resolve collision/update/identical-skip decisions |
| 4 | Conditional references | Complete supplied conversion type, DFF metadata and translation checks; omitted optional input adds no dependency |
| 5 | Readiness and disclosure | Record retained preflight evidence separately from applicable pending native checks; no missing status-lookup adapter is demanded |
| 6 | Core submission prerequisites | For an actual import, bind active Run Book, environment, identity, privileges and supported action through Data Loader |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| import_contract | Same-task FSM metadata | Yes | Every import | Verify | Captured native package and approved same-task export evidence | resolve_intercompany_fsm_import_contract | Avoid invented import fields and metadata | Obtain a supported export if current evidence is missing or mismatched | Files, headers, source environment/release, encodings and relationship keys |
| processing_decisions | Explicit operation and business settings | Conditional | Create or supplied update settings | Verify | User-confirmed choices and current existing definition captured by the invoking workflow | resolve_intercompany_processing_decisions | No silent defaults or flow change | Supply create decisions or explicit changes; omitted update fields retain existing values | Confirmed operation, flow and processing choices |
| existing_type | Transaction type identity | Yes | Read by code or any proposed import | Lookup | Selected target's complete read-only LOV response | find_intercompany_transaction_type_by_code | Avoid accidental create/update through upsert semantics | Resolve an exact code; a name-only selection uses the name resolver first | Verified identity or complete absence evidence |
| existing_name | Existing name selection | Conditional | Existing type selected by name without code | Lookup | Selected target's complete exact-name LOV response | find_intercompany_transaction_type_by_name | Names may be ambiguous | Supply a precise code only if multiple exact names remain | Verified existing code and identity |
| existing_id | Supplied existing ID | Conditional | Internal ID supplied for selection or consistency checking | Lookup | Selected target's complete exact-ID LOV response | find_intercompany_transaction_type_by_id | Reconcile supplied identities without numeric rounding | Verify internally; do not request generated create IDs | Verified existing code/ID agreement |
| comparison | Complete existing definition | Conditional | Existing match, update, enable/disable or full comparison | Verify | Current authorized same-target populated export and completed identity evidence | resolve_existing_intercompany_transaction_type | LOV fields cannot represent a full update baseline | Review business-field differences and explicitly choose update or new code; skip only proven equivalent records | Existing definition, requested differences and retained-value candidate |
| conversion_type | Transaction-type conversion type | Conditional | Conversion-type name or internal code supplied | Lookup | Selected target's complete conversion-type LOV response | resolve_intercompany_conversion_type | Validate the requested reference before import | Correct unresolved input or select a precise existing code when ambiguous; omission requires no default or lookup | Verified conversion-type reference evidence |
| flexfield_metadata | Supplied DFF values | Conditional | Context or segment supplied | Verify | Authorized supplied deployed DFF metadata and task template | resolve_intercompany_flexfield_metadata | Storage shape alone does not prove segment validity | Obtain authoritative metadata from the setup owner for supplied fields | Applicable deployed segment validation evidence |
| translations | Requested translations | Conditional | Child rows supplied | Verify | Captured task template and authorized language evidence | resolve_intercompany_translation_contract | Preserve language and parent identity | Supply only supported language/source-language combinations | Verified parent/child translation keys |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable retained preflight evidence is complete | Continue to design/disclosure gate; no write permission |
| Blocked | Any required evidence is missing, stale, incomplete or contradictory | Declared read-only discovery only; no submission |
| Pending native validation | Explicit update has passed identity/template checks and applicable native enforcement is established | Disclose pending usage checks before normal Core preview; do not label eligibility verified |
| Identical | Complete requested definition matches the target and no change remains | Skip submission and report existing-object verification only |
| Unsupported | Delete, code rename or conversion-rate maintenance lacks a declared route | Stop the affected operation; do not guess endpoints |
| Downstream | Organizations, agreements, assignments or balancing rules | Separate owning workflow only when requested |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICT_DEPENDENCIES | step | 30 | resolve_dependency | success->ICT_DEFAULTS;failure->ICT_ISSUES | ICT_LOOKUPS | stop | Require operation-appropriate source, identity/comparison and applicable conversion, DFF and translation evidence; distinguish retained blockers from disclosed native checks |
