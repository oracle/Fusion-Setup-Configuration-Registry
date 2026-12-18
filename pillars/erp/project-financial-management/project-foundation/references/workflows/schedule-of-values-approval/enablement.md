# Schedule of Values Approval enablement

This procedure prepares the SOV SRC workflow without assuming that a supplied template or indexed source establishes a deployed release's feature availability. Use existing eligible setup and an isolated test scope. Do not alter a shared rule configuration merely to check availability.

## Workflow and template identity

| Item | Expected identity |
| --- | --- |
| Product / workflow | Project Foundation / Schedule of Values Approval |
| Workflow code | PrjPjfScheduleOfValuesApproval |
| Shared FSM task | Manage User-Defined Rules for Project Management |
| FSM task code | ORA_PJF_MANAGE_USER_DEFINED_RULES |
| Workflow selection lookup | ORA_PJF_SRC_RULES / PrjPjfScheduleOfValuesApproval |
| Supplied seeded workbook | ScheduleOfValuesApprovalRulesTemplate.xlsm |
| Template version | 11.13.26.10.0 |
| Rule sheet | Approval Rules |
| Stage / SRC collection | PrjPjfScheduleOfValuesApprovalStage / SovVersions |
| Current FARE root | ScheduleofValues |

Record the template version, Fusion application release, database patch level and REST resource version from their respective sources.

## Read-only target checks

1. Open the authorized test pod in the existing Work-profile browser and authenticate to that pod.
2. Read the application's supported About/release information. Record the application release and any relevant delivered patch evidence; a successful REST root request is not a substitute.
3. Search the effective setup task catalog for Manage User-Defined Rules for Project Management. Verify the returned task code and that the current user can open it. If unavailable, report the task/access result; do not grant roles or change offerings as a diagnostic step.
4. Open the task and confirm that Schedule of Values Approval appears in the workflow selection. Record its available template/version and current configuration identity without uploading, activating or replacing anything.
5. Confirm that the product's SOV UI is available for an eligible existing project/contract and that the intended status-change approval flow is supported in this release. Record the observed page/action and target identifiers. Do not manufacture a feature-switch name or equate the enabled seed lookup with deployed feature availability.
6. Verify existing dependencies using the checklist below. If a required value or access is missing, identify the exact dependency before proposing any setup change.

## Product prerequisites and dependent setup

The shared rule task above is the verified FSM entry point for authoring/upload. Other product setup is conditional on the test fixtures; this document does not invent FSM catalog IDs for unrelated setup tasks. Retrieve each owning setup task from the effective target catalog where setup must be inspected. Prefer an existing eligible record over creating or editing one.

| Dependency | Read-only preparation and required evidence |
| --- | --- |
| Project and business unit | Resolve one authorized project by business number and BU. Retain PROJECT_ID, textual SEGMENT1, ORG_ID and the FUN_BUSINESS_UNIT organization/name. Confirm a second project is available for scope-isolation tests. Follow the [project](dependent-objects/src-enterprise-context.md#project) and [BU](dependent-objects/src-enterprise-context.md#business-unit) resolution contracts. |
| Project type / reference data | Retrieve the assigned PROJECT_TYPE_ID, translated type name and SET_ID; verify applicability to the selected project/BU. If a setup lookup is needed, use the target's project-type setup task/export, not an assumed globally unique display name. |
| Primary project manager | Read the primary manager for the project-structure row and resolve its username/person details. Confirm the human-routing requester is different from that manager; missing optional email/person values must not be replaced with another actor's values. |
| Eligible project resources / roles | Read assignments for the same project with active/effective dates and role ID/name. Keep role and user predicates on one assignment row. A project role is not a security-role grant. |
| Project-linked contract | Verify active current-version project-contract links. For SOV contract-dependent conditions, confirm one distinct contract resolves; preserve header ID, major version, number and customer-party evidence. Confirm multiple-customer/population behavior rather than assuming PrimaryYn. |
| Contract type / user status | Read the selected contract-type record with SET_ID and GUID-generated code. Resolve STS_CODE and customer-defined USER_STATUS_CODE separately using their owning code/label domains. |
| SOV version and lines | Read the exact version identity, project-local version number, lifecycle status, currency, line totals and task allocations. Confirm that line amounts are in SOV currency and planned allocations reflect the lump-sum definition. Prepare separate-version values for isolation without altering an existing business version. |
| Approver and requester access | Verify actual target usernames and their existing access to the intended workflow/project. PER_USERS.ACTIVE_FLAG alone does not prove that a user can receive or act on an approval. Do not add privileges or use another person's identity to make a test pass. |
| Currency and controlled values | Validate the exact SOV currency code and each status/type domain. Preserve String versus Long representations and leading zeros. No condition currency conversion is enabled. |
| DFF / KFF setup | Not applicable for arbitrary DFF/KFF rule conditions: these segment bindings are not exposed by this workflow. The explicitly mapped Project Number remains supported through SEGMENT1. No flexfield deployment or new segment is a prerequisite for these policies. |

These are product dependency instructions, not a request to modify all listed setup. Use the [NER register](dependent-objects/src-enterprise-context.md) for lookup evidence, canonical projections and ambiguity handling.

## Authoring and native spreadsheet validation

1. Retain the existing rule configuration and its supported restore method before any approved write test. Select one [FSCR test policy](test-cases/fscr-policy-tests.md); resolve its synthetic references in a working copy.
2. Make a disposable copy of the supplied seeded XLSM. Preserve its VBA project, hidden metadata, field codes, validation and protected layout. Do not use an XLSX export as a replacement for the XLSM template.
3. Review the interpreted scope, predicates, value types, routing-dependent fields, priority, self-approval handling and any dataset before writing the workbook. Keep a runtime manager reference dynamic when that is the policy intent.
4. Open the working copy in the supported desktop Excel environment. Follow the organization's approved trust process for this template; do not weaken global macro/security settings. Verify the workbook opens and that the expected rule controls are available.
5. Populate only supported fields/controls. The supplied workbook enables Data Sets and Add Blocks, disables Lists and Group By in Aggregate, and exposes the supported routing values documented in [policy interpretation](policy-interpretation.md#reviewed-template-behavior). Do not add hidden columns or unsupported aggregate expressions.
6. Choose Generate Rule File. The supplied Instructions sheet states that this validates rules and generates a ZIP in the workbook's folder. Retain the working XLSM, generated ZIP and actual validation messages. Failure to generate a file is not a successful import test.

The metadata XLSX and sample-rules XLSM are reference inputs. They are not substitutes for successful generation from the seeded template. Presence of a VBA binary establishes packaging only, not successful macro execution.

## Upload and transaction validation

Perform these steps only for a separately agreed isolated write test. They are excluded from a read-only availability review.

1. On Manage User-Defined Rules for Project Management, select Schedule of Values Approval.
2. Choose Upload, select the generated rule ZIP and choose Submit. These steps are transcribed from Instructions!B18 of the supplied seeded template.
3. Record the actual upload confirmation, processing status, configuration identifier and reported errors. Record a process/request ID if the supported UI returns one. Do not guess an ESS job/package, UCM account or an additional activation action.
4. Read back the resulting configuration through the supported task before running any transaction. Successful upload alone does not establish a working route or approval outcome.
5. Execute the positive, boundary and negative policies in [FSCR policy tests](test-cases/fscr-policy-tests.md) and the separate [SOV workflow scenarios](test-cases/acceptance-cases.md). Record actual assignments, status and history for the exact submitted version.
6. Restore the prior configuration through the product-supported process, withdraw pending test approvals where supported, and retire only test-owned fixtures. Verify the test rules are no longer active. Follow the cleanup and evidence requirements in the test guide.

## Artifact consistency

Verify compatible delivered versions of the product configuration, four VO usages, ObjectSD, FactSD, WorkflowSD and FARE configuration. Fact names are workflow-prefixed. SRC collection SovVersions, FARE root ScheduleofValues and alias Schedule of Values are distinct. Verify SRC_V2_PrjPjfScheduleOfValuesApproval in publicModel/src/META-INF/adf-settings.xml points to the product configuration resource. Verify the stage collection before upload.

Check preprocessing/postprocessing, shared workflow/TAC seed, metadata JSON, title resource and comments/attachment integrations together. The start participant is SovVersions.submitter with Principal; self-approval prohibition is enabled. HeaderCurrency is Schedule of Values.Currency Code. No line-currency/deeplink value is configured. See [source mappings](source-mapping.md).

Record actual outcomes separately for documentation checks, native spreadsheet generation, upload processing and transaction behavior. Use the [workflow regression cases](test-cases/acceptance-cases.md#sov-workflow-regression-cases) to record results for the selected target.
