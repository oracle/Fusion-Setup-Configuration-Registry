# Certification Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Selected task and authorized environment | Invoking workflow establishes its task, environment, access and read scope |
| 2 | Native package and current definition state | Completed export evidence is evaluated before deriving existing values, absence or translation effects |
| 3 | Resulting configuration | Resolve required new-record values and explicit field-presence choices before preview |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CRT.NATIVE | Current task schema and authorized export evidence | Yes | Configuration or inspection | Satisfied | Owning task-level export workflow result, evaluated locally | verify_certification_native_package | A schema-only export does not prove absence; incomplete access cannot select a native branch | Implementation owner obtains the completed applicable artifact; user action none for a technical acquisition failure | Task/schema/environment/completeness evidence |
| CRT.CURRENT | Current parent and language state | Yes | Configuration or exact-definition inspection | Satisfied | Completed native data export evaluated locally | find_certification_exact_name | Existing values and independent translations must be retained unless explicitly changed | Ask for a more precise business identity only when an evidenced ambiguity needs a business discriminator | Exact match outcome, current fields and language linkage |
| CRT.BUSINESS | Institution, award or project association | No | Definition maintenance | Satisfied | Task scope | | No association must be created or modified to maintain a certification definition | No downstream setup input is required for this definition task | None |
| CRT.CREATE_LANGUAGE | Target language catalog and source code | Conditional | Create needs a native code or verification of generated rows | Lookup in preparation | Selected Fusion target | resolve_create_languages | Identifies installed languages and source code when needed | Hold dependent preparation or verification on incomplete evidence | Catalog and qualified package strategy |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence is complete and correctly scoped; confirmed absence is a normal creation category | Continue task validation; mutation still belongs to the approved import workflow |
| Blocked | Acquisition, matching or required context is unavailable/incomplete/ambiguous | Hold dependent checks; implementation owner resolves technical gaps through the owning workflow |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.DEPENDENCIES | decision | 30 | resolve_dependency | ready->CRT.DEFAULTS;blocked->CRT.ISSUES | CRT.BASELINE | stop | Consume completed local resolver results; confirm task/environment, full native contract and complete definition/language state. Validate retained catalog evidence only on the applicable Create branch. No downstream association is required and no lookup is repeated by this node |
