# Schedule of Values Approval policy interpretation

Use the submitted SOV version as the transaction scope. Read the [object relationships](object-attribute-metadata/associations.md), selected attribute dictionaries and [reviewed source mappings](source-mapping.md) before authoring rules. The mappings document field lineage and verification boundaries.

## Configuration contract

| Setting | Source value |
| --- | --- |
| Workflow code / fact prefix | PrjPjfScheduleOfValuesApproval |
| Display name / workflow type | Schedule of Values Approval / Approval |
| Template version | 11.13.26.10.0 |
| Template file | ScheduleOfValuesApprovalRulesTemplate.xlsm |
| Seeded template path | oracle/apps/projects/foundation/projectDefinition/publicUi/scheduleOfValues/approvalRulesConfig/seededTemplates/ |
| Workflow AM / configuration | ScheduleOfValuesAM / ScheduleOfValuesAMLocal |
| Stage / collection | PrjPjfScheduleOfValuesApprovalStage / SovVersions |
| Start approver label | Schedule of Values Submitter User |
| Start participant / function | SovVersions.submitter / Principal |
| Notifications / self-approval prohibition | EnableNotification = true / ProhibitSelfApproval = true |
| History | Email and online history enabled; family PRJ, product/module PJF |
| Header currency | Schedule of Values.Currency Code |
| Currency conversion alias | CurrencyConversionGlobal; AttributeLevelFromCurrency is empty |
| Other flags | CreateBPMRules = false; CreateQueryFilter = false; SensorEnabled = false |

The stage's default dimension function and skip condition are empty. Do not invent a default route or skip condition. WorkflowSD uses NonApprovalWorkflow.task, NonApprovalWorkflow.rules and NonApprovalComposite; those technical artifact names do not override the Approval workflow type in the product configuration.

## Interpreting conditions

- `SovVersions.sovAmount` sums non-null SOV line Amount values for the submitted version. `sovPlannedAmount` sums non-null task-association PlannedSovAmount values for that version. Both start at zero.
- `soVersionStatus` is the exact configured/registered code for the SOV status display name. `sovVersionStatusCode` is the stored SOV status code. Neither is the associated project's status.
- Submitter User comes from LastUpdatedBy joined to Username. Preprocessing uses LastUpdatedBy as requester. Do not substitute the creator, Task.creator or primary project manager.
- SOV-level contract identity resolves only when active current-version project links identify one distinct contract. Related name, number and customer values are populated by that lookup. Validate nulls and multiple-customer behavior in the fact payload.
- Contract Amount is a whole-contract stored-line total. Project Funded Amount uses contract currency; Project Invoiced Amount sums a project-currency billed measure. Both depend on Bind_ProjectId. REST defines SOV Amount and Planned Amount in contract currency. Preserve these scopes and currencies; see [amount evidence](source-mapping.md#amount-currencies-and-billing-grain).
- Project Resources is a repeating fact. Keep role and resource predicates on the same eligible assignment row. User/person details can be absent.

ObjectSD registers CurrencyConvAllowedFlag = N for all 51 product attributes. A notification header-currency mapping does not enable currency conversion for rule conditions. No arbitrary DFF/KFF segment condition is mapped; the explicitly registered Project Number remains supported through its SEGMENT1 storage. No-match fallback and overlapping rule resolution still require framework/runtime verification.

## DFF and KFF applicability

| Item | Explicit disposition | Authoring behavior |
| --- | --- | --- |
| Product DFF conditions | Not applicable — the reviewed Project Foundation SOV SRC configuration/template exposes no DFF condition attributes. | Do not request or fabricate a DFF code, context, segment alias or value-set binding for the present workflow. DFF storage columns in underlying tables do not establish SRC exposure. |
| Customer-created DFF contexts/segments | Not applicable — no runtime-to-SRC binding exists for these segments in the reviewed workflow. | Explain unsupported exposure. If a future compatible template adds a binding, first obtain the owning product's deployed flexfield definition/export, including application/code, context/segment codes and labels, storage/type/value set and deployment status, then validate that exact runtime binding. |
| Arbitrary KFF segments/combinations | Not applicable — no selectable generic account/KFF fact or segment mapping is exposed. | Do not add a ledger/account segment, decode a tenant's segment positions or deploy flexfields as a prerequisite. |
| Project Number | Applicable as the explicitly registered Project Number attribute; its database source is PJF_PROJECTS_ALL_B.SEGMENT1. | Preserve the project reference as String and resolve it in project/BU scope. This does not enable other KFF segments. |

## Reviewed template behavior

Use the bundled [metadata workbook](sample-templates/ScheduleOfValuesApprovalRulesMetadataTemplate.xlsx), [seeded workbook](seeded-templates/ScheduleOfValuesApprovalRulesTemplate.xlsm) and [sample-rules workbook](sample-templates/ScheduleOfValuesApprovalRulesTemplate_SampleRules.xlsm). The [source mappings](source-mapping.md) document the 51 fact, code, display, VO and type bindings.

The seeded workbook uses worksheet `Approval Rules`. Its Workflow Configuration sheet enables Data Sets, attribute selection in Data Sets and Add Blocks; disables Lists and Group By in Aggregate; and records template version 11.13.26.10.0. Fact-level aggregate/numeric functions are disabled. Those facts do not prevent the product's calculated SOV amount getters from returning totals.

Action Values lists Supervisory Hierarchy, Group in Serial, Group in Parallel, Group First Responder, Job Level Hierarchy, User, Role, Auto Approve, Auto Reject, FYI and Skip Approval. Additional settings include supplementary job-level options, voting outcome properties and rule blocks. Use the corresponding routing-specific fields; workbook availability alone does not certify every route in a tenant.

The sample and seeded workbooks define two Medium-priority rules: route to `Project.Primary Project Manager User` when `Schedule of Values.Submitter User` is NOT that user; Auto Approve when it is that user. This is the supplied sample policy, not an unconditional fallback. The configuration also prohibits human self-approval.

The local metadata workbook contains shifted/copied action-description text: for example the Approval Routing description describes rule descriptions, and Top Approver describes the first approver with a Journal Creator example. Treat action headers/aliases and routing criteria as the binding metadata; do not teach SOV behavior from those incorrect tooltips.

## Status transitions after workflow completion

The AM finds the version by ID, writes StatusCode and commits. APPROVE and FINAL use the approved column. REJECT, WITHDRAW and ERRORED use the other column. Resolve target display names separately from these technical codes.

| Current SOV status code | APPROVE / FINAL | REJECT / WITHDRAW / ERRORED |
| --- | --- | --- |
| SOV_APPROVE_ACTIVATION | SOV_ACTIVE | SOV_DRAFT |
| SOV_APPROVE_REACTIVATION | SOV_ACTIVE | SOV_UNDER_REVISION |
| SOV_APPROVE_CLOSURE | SOV_CLOSED | SOV_ACTIVE |
| SOV_APPROVE_REOPENING | SOV_ACTIVE | SOV_CLOSED |

An absent version or unsupported status/outcome combination throws IllegalArgumentException in the AM. The postprocessing wrapper catches exceptions, records a REJECTED history action and attempts a reset using outcome REJECT when the AM exists. Its return value alone does not prove a successful approval.

## Deployment checks

Use [enablement checks](enablement.md) and [test cases](test-cases/acceptance-cases.md) to verify the stage collection, runtime bindings, notifications and approver comments in the target.

Keep SRC stage/FactSD collection `SovVersions`, FARE root `ScheduleofValues`, display alias `Schedule of Values` and registered fact name `PrjPjfScheduleOfValuesApproval.SovVersions` distinct. The current routing source confirms the separate FARE root and its [association bindings](object-attribute-metadata/associations.md#fare-association-configuration).

## Common workflow integrations

FinancialCommonApprovalMetaData.json registers SovVersionApprovalUtils as action handler, attachment entity PJF_SOV_VERSIONS_B/category PROJECT_SOV, and TAC ModuleGroup/ModuleIdentifier Schedule of Values Approval. TAC Object and Subject are PJF_SOV_VERSIONS_B, ApplicationId is 104 and ProcessOwner is FUSION_APPS_FIN_ADF_APPID. Do not substitute the attachment seed's application ID 10037 for TAC's application ID.

The JSON maps HtOutcmeApprove1/HtOutcmeReject1 to APPROVE/REJECT lookup outcomes and APPROVED/REJECTED transaction/history statuses. NOOUTCOME and ERRORED map to REJECTED transaction status; ERRORED also maps to REJECTED history action. These framework status mappings are separate from the SOV StatusCode transition table.

ApprovalCompositeSD registers an active Schedule of Values Approval process under FinFunSharedCommonWorkflowComposite, task FinancialCommonWorkflow, NO_RULES_FILE and external rule configuration. The SOA bundle defines HtTitle.0RequestedApprovaltoChangetheScheduleofV; preprocessing supplies requester and project-name parameters.

CommentsAndImplParametersValues matches task definition FinancialCommonWorkflow plus category PrjPjfScheduleOfValuesApproval. It configures note type PJF_SOV_APPROVAL, visibility INTERNAL and source object PJF_SOV_APPROVAL_HIST, using InvoiceApprovalServiceAMLocal/getNotes1. This confirms the comments integration configuration; actual ZMM notes persistence and history-line linkage still require a transaction test.

Attachment seed maps PROJECT_SOV to PJF_SOV_VERSIONS_B with primary key sov_version_id. Preprocessing marks attachments available. This establishes the workflow attachment integration, not an application-level attachment UI requirement.
