# Schedule of Values Approval source mappings

The guidance below is self-contained: it records all 51 SRC attribute mappings,
amount currencies, fact/child scope, null handling and unresolved runtime checks.
Use it with the local [policy semantics](policy-interpretation.md),
[object dictionary](object-attribute-metadata/objects.md), and
[association dictionary](object-attribute-metadata/associations.md).
Implementation identifiers establish lineage; they are not external prerequisites
or authorization to query a customer database.

## Bundled interpretation and description precedence

Use live REST descriptions first, public Oracle documentation for business meaning, and workflow code for exact SRC bindings and derivations. Use .table comments only where REST has no adequate description. Database lineage below is supplementary.

These groups cover all 51 SRC attributes. REST names supply descriptions; they do not replace exact SRC codes, types, joins or aliases.

| SRC attributes | Description evidence and workflow supplement |
| --- | --- |
| SovVersions: sovVersionId, sovVersionNumber, sovVersionDescription, sovVersionStatusCode, soVersionStatus | sovVersions.SovVersionId, VersionNumber, VersionDescription, StatusCode, Status respectively. Code confirms SOV status domain and exact soVersionStatus spelling. |
| SovVersions: sovAmount, sovPlannedAmount, sovCurrencyCode | sovVersions.TotalAmount, TotalPlannedAmount, CurrencyCode. Getters define version-scoped sums and null/zero handling. |
| SovVersions: sovProjectId, sovProjectName, sovProjectNumber | sovVersions.ProjectId, ProjectName, ProjectNumber. |
| SovVersions: sovContractId, sovContractNumber | sovVersions.ContractId, ContractNumber. Code additionally requires one distinct active current-version linked contract. |
| SovVersions: sovContractName, sovContractCustomerName | contracts.Cognomen describes contract name; workflow code defines the linked-contract projection and CUSTOMER-party name. No direct SOV REST descriptions found. |
| SovVersions: submitter, submitterDisplayName, submitterEmail, submitterPersonNumber | No exact REST requester projections found. Preprocessing and SovVersionsVO define LastUpdatedBy-to-user/resource/person joins. The version REST LastUpdatedBy description refers to a line and is unsuitable for defining the requester. |
| Project: projectId, projectName, projectNumber, businessUnitId, businessUnitName, projectTypeId, projectTypeName, projectStatusCode, projectStatusName | projects.ProjectId, ProjectName, ProjectNumber, BusinessUnitId, BusinessUnitName, ProjectTypeId, ProjectTypeName, ProjectStatusCode, ProjectStatus respectively. Code retains setup/language scope. |
| Project: primaryProjectManagerDisplayName, primaryProjectManagerEmail | projects.ProjectManagerName/ProjectManagerEmail describe the business role; ProjectVO defines actual enterprise-resource projections and nulls. Physical email/name sources need not be identical. |
| Project: primaryProjectManager, primaryProjectManagerPersonNumber | No exact REST username/person-number projections found; ProjectVO defines them. Deprecated ProjectManagerResourceId is not a substitute. |
| ProjectResources: projectId, projectRoleName, projectResourceDisplayName, projectResourceEmail | projects.ProjectTeamMembers.ProjectId, ProjectRole, PersonName, PersonEmail describe the concepts. ProjectResourcesVO defines exact assignment/resource projections and date eligibility. |
| ProjectResources: projectRoleId, projectResource, projectResourcePersonNumber | No exact REST projections found; code and supporting role/user/person metadata define these. PersonId and TeamMemberId are not substitutes. |
| Contract: contractId, contractNumber, contractName, contractType, contractStatusCode, contractStatus | contracts.Id, ContractNumber, Cognomen, ContractTypeName, StsCode, Status respectively. Code confirms major-version identity and status lookup. |
| Contract: contractTypeCode, contractUserStatusCode, contractUserStatus | No adequate exact REST descriptions: ContractTypeCode/UserStatusMeaning absent; UserStatusCode text ambiguously refers to a user's status. Code/setup .table definitions establish GUID-generated type code, SET_ID and customer-defined contract status. |
| Contract: contractAmount | No matching aggregate REST description. ContractVORowImpl sums stored line amounts for contract/version/type. REST EstimatedAmount has an unrelated description and is not this field. |
| Contract: projectFundedAmount | contracts.ContractLine.AssociatedProject.FundingAmount is linkage funding with currencyCode=CurrencyCode, titled Contract Currency. Code sums eligible active project links; do not equate this automatically with sovVersions.TotalFundedAmount. |
| Contract: projectInvoicedAmount | No matching aggregate REST description. ContractVORowImpl and billing producer code define its project-currency sum, as detailed below. |

Public corroboration: [SOV REST (26D)](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-sovversions-sovversionid-patch.html), [Projects REST (26B)](https://docs.oracle.com/en/cloud/saas/project-management/26b/fapap/op-projects-get.html), and [associated projects REST](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-contracts-contractsuniqid-child-contractline-lineid-child-associatedproject-get.html). Reference releases do not prove the target release.

### Amount currencies and billing grain

Live REST defines SOV currency as contract currency. Its line total and planned financial-plan total use that currency. The workflow getters establish the specific stored-line/task-allocation sums.

Project Funded Amount uses contract currency. AssociatedProject.FundingAmount binds to CurrencyCode (Contract Currency). The billing funding source independently reads PJB_CNTRCT_PROJ_LINKS.FUNDING_AMOUNT in ASSOC_PRJ_FUND_AMT_CON_CURR.

Project Invoiced Amount sums PC_BILLED in project currency. PJS_SUM_EXTR derives PC_BILLED from PROJECT_CURR_BILLED_AMT and identifies project currency with currency-type bit 8. PJS_SUM_LOAD loads period/currency dimensions and rollups P = project linkage, L = contract line, C = contract. Workflow criteria constrain contract, line and linkage but do not explicitly filter PERIOD_NAME, AGGR_LEVEL or CURRENCY_TYPE_ID. Linkage constraints can exclude rollup rows; the getter alone still does not establish a reconciled invoice or inception-to-date total. Runtime reconciliation remains unexecuted. Do not assume project and contract currency match; condition conversion is disabled.

## Workflow behavior and field lineage

| Metadata area | Bundled interpretation |
| --- | --- |
| Configuration | Template version, workflow flags, stage, start approver and exact fact/display/VO mappings. |
| Application module | The four VO usages: SovVersions1, Project1, ProjectResources1 and Contract1. |
| Status postprocessing | Version lookup, supported workflow outcomes, status transitions and commit. |
| SOV view | SOV key, status domain, submitter joins and transient attributes. |
| SOV calculations | Version totals and unique-contract resolution. |
| Project view | Project key, primary manager, business unit and status joins. |
| Project resources view | Resource row key, active assignment dates and nullable user/person joins. |
| Contract view | Composite row key, current version and contract status lookup. |
| Contract calculations | Line amount, project funding and billed amount calculations. |
| Contract project links | Project/contract/version and active-link criteria. |
| Contract headers | Current-version header and customer-party criteria. |
| Contract lines | Contract/version filters for line amounts. |
| Billing summary | Contract, line and linkage filters for PcBilled. |
| Approval preprocessing | Transaction ID is the SOV version ID; requester comes from LastUpdatedBy. |

## Product fact mappings

The configuration maps 51 attributes across four product facts. Every mapped VO attribute is present in the corresponding reviewed view XML. ObjectSD.xml independently confirms all 51 attribute codes, registered display names and types; it sets CurrencyConvAllowedFlag to N for each. The SOV and Contract row getters additionally confirm their exposed Java return types.

Seed sources: FactSD.xml establishes prefixed fact names, parentage, repetition and collection keys; ObjectSD.xml establishes object/attribute registration; WorkflowSD.xml establishes workflow code/display name and technical task/rules/composite artifacts.

### SovVersions

Display name: `Schedule of Values`. Runtime view: `SovVersionsVO`.

| SRC attribute code | Configuration display name | VO attribute | Database source / derivation |
| --- | --- | --- | --- |
| `sovVersionId` | Version ID | `SovVersionId` | PJF_SOV_VERSIONS_B.SOV_VERSION_ID |
| `sovVersionNumber` | Version Number | `VersionNumber` | PJF_SOV_VERSIONS_B.VERSION_NUMBER |
| `sovVersionDescription` | Description | `VersionDescription` | PJF_SOV_VERSIONS_TL.VERSION_DESCRIPTION (session language) |
| `sovVersionStatusCode` | Status Code | `StatusCode` | PJF_SOV_VERSIONS_B.STATUS_CODE |
| `soVersionStatus` | Status | `ProjectStatusName` | PJF_PROJECT_STATUSES_TL.PROJECT_STATUS_NAME via SOV status code and STATUS_TYPE = SOV |
| `sovAmount` | Amount | `TotalAmount` | Derived SUM(PJF_SOV_LINES_B.AMOUNT) for SOV_VERSION_ID |
| `sovPlannedAmount` | Planned Amount | `TotalPlannedAmount` | Derived SUM(PJF_TASK_SOV_ASSOCIATIONS.PLANNED_SOV_AMOUNT) for SOV_VERSION_ID |
| `sovProjectId` | Project ID | `ProjectId` | PJF_SOV_VERSIONS_B.PROJECT_ID |
| `sovProjectName` | Project Name | `ProjectName` | PJF_PROJECTS_ALL_TL.NAME via owning project |
| `sovProjectNumber` | Project Number | `ProjectNumber` | PJF_PROJECTS_ALL_B.SEGMENT1 via owning project |
| `sovContractId` | Contract ID | `ContractId` | Derived unique PJB_CNTRCT_PROJ_LINKS.CONTRACT_ID for active current-version project links |
| `sovContractName` | Contract Name | `ContractName` | OKC_K_HEADERS_TL.COGNOMEN populated after contract resolution |
| `sovContractNumber` | Contract Number | `ContractNumber` | OKC_K_HEADERS_ALL_B.CONTRACT_NUMBER populated after contract resolution |
| `sovContractCustomerName` | Contract Customer Name | `CustomerName` | HZ_PARTIES.PARTY_NAME via OKC_K_PARTY_ROLES_B CUSTOMER party |
| `submitter` | Submitter User | `Username` | PER_USERS.USERNAME joined to PJF_SOV_VERSIONS_B.LAST_UPDATED_BY |
| `submitterDisplayName` | Submitter Display Name | `DisplayName` | PJT_PRJ_ENTERPRISE_RESOURCE_TL.DISPLAY_NAME for submitter resource |
| `submitterEmail` | Submitter Email | `Email` | PJT_PRJ_ENTERPRISE_RESOURCE_B.EMAIL for submitter resource |
| `submitterPersonNumber` | Submitter Person Number | `PersonNumber` | PER_ALL_PEOPLE_F.PERSON_NUMBER for submitter person |
| `sovCurrencyCode` | Currency Code | `CurrencyCode` | PJF_SOV_VERSIONS_B.CURRENCY_CODE |

### Project

Display name: `Project`. Runtime view: `ProjectVO`.

| SRC attribute code | Configuration display name | VO attribute | Database source / derivation |
| --- | --- | --- | --- |
| `projectId` | Project ID | `ProjectId` | PJF_PROJECTS_ALL_B.PROJECT_ID |
| `projectName` | Project Name | `Name` | PJF_PROJECTS_ALL_TL.NAME |
| `projectNumber` | Project Number | `ProjectNumber` | PJF_PROJECTS_ALL_B.SEGMENT1 |
| `businessUnitId` | Project Business Unit ID | `OrgId` | PJF_PROJECTS_ALL_B.ORG_ID |
| `businessUnitName` | Project Business Unit Name | `BusinessUnitName` | HR_ORGANIZATION_UNITS_F_TL.NAME through HR_ORGANIZATION_V and FUN_BUSINESS_UNIT |
| `projectTypeId` | Project Type ID | `ProjectTypeId` | PJF_PROJECTS_ALL_B.PROJECT_TYPE_ID |
| `projectTypeName` | Project Type | `ProjectType` | PJF_PROJECT_TYPES_TL.PROJECT_TYPE via PROJECT_TYPE_ID and SET_ID-scoped setup |
| `projectStatusCode` | Project Status Code | `ProjectStatusCode` | PJF_PROJECT_STATUSES_B.PROJECT_STATUS_CODE joined to PJF_PROJECTS_ALL_B.PROJECT_STATUS_CODE |
| `projectStatusName` | Project Status | `ProjectStatusName` | PJF_PROJECT_STATUSES_TL.PROJECT_STATUS_NAME for project status |
| `primaryProjectManager` | Primary Project Manager User | `Username` | PER_USERS.USERNAME via PJF_PROJ_ELEMENTS_B.PRIMARY_RESOURCE_ID and enterprise-resource/person joins |
| `primaryProjectManagerDisplayName` | Primary Project Manager Display Name | `DisplayName` | PJT_PRJ_ENTERPRISE_RESOURCE_TL.DISPLAY_NAME for primary-manager resource |
| `primaryProjectManagerEmail` | Primary Project Manager Email | `Email` | PJT_PRJ_ENTERPRISE_RESOURCE_B.EMAIL for primary-manager resource |
| `primaryProjectManagerPersonNumber` | Primary Project Manager Person Number | `PersonNumber` | PER_ALL_PEOPLE_F.PERSON_NUMBER for primary-manager person |

### ProjectResources

Display name: `Project Resources`. Runtime view: `ProjectResourcesVO`.

| SRC attribute code | Configuration display name | VO attribute | Database source / derivation |
| --- | --- | --- | --- |
| `projectId` | Project ID | `ProjectId` | PJT_PROJECT_RESOURCE.PROJECT_ID |
| `projectRoleId` | Project Role ID | `ProjectRoleId` | PJT_PROJECT_RESOURCE.PROJECT_ROLE_ID |
| `projectRoleName` | Project Role | `ProjectRoleName` | PJF_PROJ_ROLE_TYPES_TL.PROJECT_ROLE_NAME |
| `projectResource` | Project Resource User | `Username` | PER_USERS.USERNAME via assignment resource/person |
| `projectResourceDisplayName` | Project Resource Display Name | `DisplayName` | PJT_PRJ_ENTERPRISE_RESOURCE_TL.DISPLAY_NAME via assignment RESOURCE_ID |
| `projectResourceEmail` | Project Resource Email | `Email` | PJT_PRJ_ENTERPRISE_RESOURCE_B.EMAIL via assignment RESOURCE_ID |
| `projectResourcePersonNumber` | Project Resource Person Number | `PersonNumber` | PER_ALL_PEOPLE_F.PERSON_NUMBER via assignment resource/person |

### Contract

Display name: `Contract`. Runtime view: `ContractVO`.

| SRC attribute code | Configuration display name | VO attribute | Database source / derivation |
| --- | --- | --- | --- |
| `contractId` | Contract ID | `Id` | OKC_K_HEADERS_ALL_B.ID (runtime key also MAJOR_VERSION) |
| `contractNumber` | Contract Number | `ContractNumber` | OKC_K_HEADERS_ALL_B.CONTRACT_NUMBER |
| `contractName` | Contract Name | `ContractName` | OKC_K_HEADERS_TL.COGNOMEN |
| `contractTypeCode` | Contract Type Code | `ContractTypeCode` | OKC_CONTRACT_TYPES_B.CONTRACT_TYPE_CODE (GUID-generated; SET_ID-scoped) |
| `contractType` | Contract Type | `ContractType` | OKC_CONTRACT_TYPES_TL.NAME |
| `contractStatusCode` | Contract Status Code | `StsCode` | OKC_K_HEADERS_ALL_B.STS_CODE |
| `contractStatus` | Contract Status | `Meaning` | FND_LOOKUPS.MEANING for OKC_STATUS (physical table definition not located in this index) |
| `contractUserStatusCode` | Contract User Status Code | `UserStatusCode` | OKC_K_HEADERS_ALL_B.USER_STATUS_CODE |
| `contractUserStatus` | Contract User Status | `UserStatusMeaning` | OKC_USER_STATUSES_TL.STATUS_MEANING |
| `contractAmount` | Contract Amount | `ContractAmount` | Derived SUM(OKC_K_LINES_B.LINE_AMOUNT) for contract/version/type |
| `projectFundedAmount` | Contract Project Funded Amount | `ProjectFundedAmount` | Derived SUM(PJB_CNTRCT_PROJ_LINKS.FUNDING_AMOUNT) for active project links |
| `projectInvoicedAmount` | Contract Project Invoiced Amount | `ProjectInvoicedAmount` | Derived SUM(PJS_CN_INV_REV_F.PC_BILLED) for matching active contract/project linkages |

## Task framework mapping

The same configuration also maps `Task.creator` to display name `Creator`. It supplies no `viewAttributeName`, and `ScheduleOfValuesAM.xml` has no Task VO usage. Treat this as a framework mapping; verify its availability and value semantics in the target template/framework before authoring a condition. The four product VOs do not establish its type or population.

## Review boundaries

The reviewed product configuration has an empty `JoinConditions` element and the AM has no view links. The separately reviewed current ApprovalRoutingConfig.xml establishes the FARE root ScheduleofValues, child associations and runtime keys recorded in the association dictionary; FactSD establishes SRC parentage/repetition. Runtime project-bind population, conflict resolution and no-match fallback still require controlled tests. The bundled seeded workbook explicitly enables Data Sets and Add Blocks and disables Lists; verify compatibility with the target deployment before activation.

The config contains no DFF/KFF attribute mappings, Boolean attribute mappings or dataset name mappings. Empty mappings do not, by themselves, establish whether the common framework supports datasets or other features.

`ContractVO` declares a literal default for `Bind_ProjectId`; the project-specific amount getters depend on that bind. Verify that runtime population replaces it with the transaction's project. The reviewed getters and billing-summary criteria do not apply explicit aggregation-level, period or currency-type filters to `PcBilled`; test the returned total where summary rows exist at multiple grains. These are review findings to validate, not changes to product source.

## Runtime and integration checks

Use the bundled metadata and verify the selected target deployment.

| Area | Bundled behavior and required check |
| --- | --- |
| Workflow artifacts | Template, fact/object registration, preprocessing, postprocessing, notifications and transaction-history integration are separate concerns. Successful metadata loading does not certify their combined execution. |
| Display names and sample routing | Schedule of Values is the workflow display name. Sample primary-manager routing, automatic approval and voting choices are examples, not business defaults. Submitter fields remain under the facts in the current dictionaries; do not move them to a proposed Approval Task fact. |
| Stage collection | Preserve the configured `SovVersions` stage collection. Verify that the selected template retains it. |
| Runtime collection | Preserve the documented distinctions between the SRC display name, `SovVersions` collection and FARE `ScheduleofValues` root. |
| Fact prefixes | All four fact names and their parent references retain the `PrjPjfScheduleOfValuesApproval` prefix recorded in the association dictionary. |
| Transaction administration | Invocation, preprocessing/postprocessing, attachments and metadata JSON require matching deployed components. Verify those components in the target. |
| Approval comments and history | Comments integration is configured, but approver display, notes persistence and history-line linkage remain explicit regression tests. Verify persistence separately from status postprocessing. |
| Notification currency | Header/line notification currency support is separate from rule-condition currency conversion. The reviewed SOV configuration maps header currency only; do not infer user-preference conversion or additional line mappings. |
| Notifications and actions | Reviewed SOV deeplink settings are empty. Verify Redwood action APIs and notification customization separately when in scope. |

Routing metadata, notification context, attachments and comments must agree with
the selected target workflow. The local association dictionary records the
`ScheduleofValues` root and child joins. Verify actual notes/history behavior in
the target when that behavior is in scope; this metadata does not record a pass.

## Table definitions and database provenance

The mappings trace each attribute through view metadata to a database column or getter. Use the definitions below for lineage and verify SRC exposure and lookups in the selected template and target.

### Table meanings and lineage

| Table definition | Verified use |
| --- | --- |
| PJF_SOV_VERSIONS_B | Version identity, project, sequence, status, currency and Who columns. |
| PJF_SOV_VERSIONS_TL | Translated version description. |
| PJF_SOV_LINES_B | Stored line amount and version membership. |
| PJF_TASK_SOV_ASSOCIATIONS | Nullable lump-sum task allocation for planned totals. |
| PJF_PROJECTS_ALL_B | Project identity, textual reference, BU, type and status. |
| PJF_PROJECTS_ALL_TL | Translated project name. |
| PJF_PROJECT_TYPES_B | Project-type identity and reference-data SET_ID. |
| PJF_PROJECT_TYPES_TL | Translated project-type name. |
| PJF_PROJECT_STATUSES_B | Status code and owning-entity status type. |
| PJF_PROJECT_STATUSES_TL | Translated status name. |
| PJF_PROJ_ELEMENTS_B | Primary-resource identity and element object type. |
| PJF_PROJ_ROLE_TYPES_B | Project-role identity. |
| PJF_PROJ_ROLE_TYPES_TL | Translated project-role name. |
| PJT_PROJECT_RESOURCE | Resource-to-project assignment, role and active dates. |
| PJT_PRJ_ENTERPRISE_RESOURCE_B | Enterprise-resource identity, person and email. |
| PJT_PRJ_ENTERPRISE_RESOURCE_TL | Translated resource display name. |
| PER_USERS | Latest principal username, optional person and user-state caveat. |
| PER_ALL_PEOPLE_F | Person identity/number and effective dates. |
| HZ_PARTIES | Customer-party identity and name. |
| OKC_K_HEADERS_ALL_B | Header identity/version, number, type, status and currency. |
| OKC_K_HEADERS_TL | Translated contract name in COGNOMEN. |
| OKC_K_LINES_B | Stored line amount used by the contract total getter. |
| OKC_CONTRACT_TYPES_B | Type identity, GUID-generated code and reference-data SET_ID. |
| OKC_CONTRACT_TYPES_TL | Translated contract-type name. |
| OKC_USER_STATUSES_B | Customer-defined user-status code. |
| OKC_USER_STATUSES_TL | Translated custom-status meaning. |
| OKC_K_PARTY_ROLES_B | Contract-party role, party reference and PrimaryYn backing column. |
| PJB_CNTRCT_PROJ_LINKS | Active versioned project-contract links and funding amount. |
| PJS_CN_INV_REV_F | Billed amount, period, aggregation and currency-type grain. |
| HR_ORGANIZATION_UNITS_F_TL | Translated organization/BU name. |
| HR_ALL_ORGANIZATION_UNITS_F | Effective-dated organization identity. |
| HR_ORG_UNIT_CLASSIFICATIONS_F | Organization classification and effective dates. |

### Interpretation corrections and definition caveats

- PJF_SOV_LINES_B.AMOUNT is the stored line total (quantity multiplied by unit price) in SOV currency. PJF_TASK_SOV_ASSOCIATIONS.PLANNED_SOV_AMOUNT is specifically the task allocation for lump-sum lines; the getter sums stored allocations rather than recalculating all line types.
- Project number is PJF_PROJECTS_ALL_B.SEGMENT1; project name is translated NAME. A mapped project-number attribute is supported despite its KFF storage origin. Contract name is translated COGNOMEN, not a presumed CONTRACT_NAME database column.
- Project Type and Contract Type are reference-data entities with SET_ID. OKC_CONTRACT_TYPES_B describes CONTRACT_TYPE_CODE as GUID-generated. NER therefore classifies both exposed contract-type fields as Yes and resolves the setup record before projecting its name or code; do not manufacture a category code from a name.
- PER_USERS.USERNAME is the latest principal username, not an immutable historical username. Its ACTIVE_FLAG indicates an LDAP-deleted record and is not set to N merely for suspension; it must not be used alone to certify that an approver can receive work. Enterprise-resource EMAIL is documented for a user-defined person and must not be treated as an authoritative populated HCM email.
- OKC_K_LINES_B.LINE_AMOUNT can already roll up sublines. The reviewed getter sums matching stored line amounts; this is not evidence that a leaf-only, estimated-header or non-duplicated contractual amount is being returned.
- Database nullability is not fact nullability: a required column can be null in an outer-joined fact, while a calculated amount getter can return zero despite no contributing rows. Keep the documented getter behavior.
- PJF_SOV_VERSIONS_B.STATUS_CODE has database default DRAFT, while the reviewed approval postprocessing writes SOV_DRAFT. PJF_PROJ_ELEMENTS_B.OBJECT_TYPE comments mention TASK/STRUCTURE, while the reviewed manager criteria use PJF_STRUCTURES. Do not replace runtime codes with those comment/default examples; preserve the reviewed runtime bindings. No upstream changes are part of this metadata review.
- Several table comments remain placeholders or insufficient definitions, including project/type/status/role translated names, COGNOMEN and funding/link columns. The package supplies business explanations from the verified runtime joins and derivations instead of presenting those placeholders as business definitions. Upstream .table documentation was not edited in this workspace.
- Contract Status remains traced to FND_LOOKUPS.MEANING through the reviewed ContractLookupPEO and OKC_STATUS predicate. The FND_LOOKUPS view and FND_LOOKUP_VALUES_TL physical .table source were not located in this series index; physical lookup-table documentation is not certified by this review. This does not justify replacing the verified view binding with an assumed base table.
