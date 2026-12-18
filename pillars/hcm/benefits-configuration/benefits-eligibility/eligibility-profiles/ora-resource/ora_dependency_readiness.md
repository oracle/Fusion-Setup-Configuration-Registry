# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Eligibility workbook, effective date, and task context | Confirm Fusion_Elpro_Setup.xlsx and the Eligibility Profiles task context are readable, and validate the explicit/current effective date. |
| 2 | Selected target environment OAuth configuration | Confirm the OAuth properties identify the target and no credential is copied into an artifact or command. |
| 3 | Target-pod reference resolvers | Resolve all applicable workbook lookup values through the maintained REST catalog using the workbook effective date and required enterprise context. |
| 4 | Captured Plan Copy records or native ZIP | Retain validated records, resolved XML, references and inventory in memory; assemble and validate the workbook ZIP only after approval before any write. |
| 5 | Plan Copy OpenAPI contract | Validate references/plan-copy.openapi.json as OpenAPI 3.1.2 and against the benefitPlanCopyParameters importer. |
| 6 | Live session preview and approval | Bind the captured records/XML or native ZIP, target, metadata, OpenAPI contract, object inventory and task plan to the core live preview ID. |
| 7 | Governed REST runbook | Use references/eligibility-reference.md#import-and-recovery and scripts/eligibility_session.py --interactive-session for the RequestSource FDOS POST, enclosure PUT, single generateMappings ADF action, ESS monitoring, and application-result verification. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| benefits_workbook | Fusion_Elpro_Setup.xlsx, explicit/current effective date, and task context | Yes | Always | Blocked until validated | User-supplied workbook, launcher date, and existing Run Book task context | | The package, effective date, and setup-object inventory must be derived from explicit source data | Supply the maintained workbook and matching task context; override the current date only when required | Workbook path, selected worksheets, setup rows, effective date, and task identity |
| benefits_target | Selected target environment | Yes | Always | Blocked until validated | OAuth `restBaseUrl` plus the host-neutral OpenAPI document | | Lookup IDs and Plan Copy writes must come from the same target pod | Use the selected target environment's OAuth properties and reviewed OpenAPI document | Target origin and environment name |
| target_reference_resolution | Target-pod reference values and identifiers | Yes | When populated workbook fields require lookup codes or target identifiers | Lookup | Maintained resolver catalogs and read-only Fusion REST responses | resolve_eligibility_profile_references | Cross-pod names and IDs are not interchangeable | Correct any missing or ambiguous natural key before package generation | XML lookup codes, object labels, context IDs, source IDs, and target IDs |
| plan_copy_package | Valid captured Plan Copy data | Yes | Before preview or live execution | Blocked until validated | Captured source bytes and validated in-memory records/XML, or validated native ZIP bytes | | Fusion receives the approved package through the PackageContent enclosure | Cancel and start a fresh session after any workbook, lookup, XML, or target change | Captured input identity, object inventory, mapping count, and effective date; generated ZIP conformance is checked after approval before any write |
| plan_copy_openapi | benefitPlanCopyParameters API contract | Yes | Before preview or live execution | Satisfied | references/plan-copy.openapi.json | | The importer permits only the reviewed Plan Copy lifecycle and media types | Update the OpenAPI document, importer, tests, and runbook together when the Fusion contract changes | Resource paths, operations, parameters, responses, schemas, and media types |
| immutable_approval | Live session preview and explicit approval | Yes | Before the first Fusion mutation | Blocked until validated and approved | Core in-memory preview ID and a later contextual affirmative on the same retained process | | Approval must apply to the exact package, contract, target, metadata, and intended effect | Review the preview and approve the current preview on the retained session | Approval fingerprint and approved execution intent |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Input validation | Workbook, task context, effective date, XML, mapping, archive, or conformance validation fails | No |
| Lookup blocker | A target-pod resolver is unavailable, unauthorized, unmatched, ambiguous, inactive, or missing its required ID field | No |
| Approval blocker | The immutable preview is absent, stale, changed, or not explicitly approved | No |
| Transport or authorization | OAuth, TLS, target reachability, REST privilege, or ESS access fails | No |
| Process failed | Combined mapping/import ESS, Plan Copy parent, or processing logs indicate an unsuccessful result | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PLAN_COPY.CONFIRM_DEPENDENCIES | step | 2 | resolve_dependency | ready->BEN_PLAN_COPY.RESOLVE_REFERENCES;blocked->BEN_PLAN_COPY.FAILED | BEN_PLAN_COPY.VALIDATE_INPUT | stop | After input validation and before any target-pod lookup or package generation. |
