# Enterprise context and NER resolution

This register defines named entity recognition (NER) eligibility and value resolution for Schedule of Values Approval, workflow PrjPjfScheduleOfValuesApproval. Each of the 51 mapped attributes has an explicit Yes or No classification in its owning dictionary: [Schedule of Values](../object-attribute-metadata/attributes/src-sov-versions.md), [Project](src-project.md), [Project Resources](src-project-resources.md) and [Contract](src-contract.md).

| Object | Yes | No | Total |
| --- | --- | --- | --- |
| SovVersions | 11 | 8 | 19 |
| Project | 11 | 2 | 13 |
| ProjectResources | 7 | 0 | 7 |
| Contract | 5 | 7 | 12 |
| Total | 34 | 17 | 51 |

## Classification contract

Yes means that a policy reference can identify a named master-data entity or a person in a specific transaction role. It does not certify that a live lookup connector is configured. The linked profile supplies the entity type, scoped aliases and examples, lookup method and canonical field projection. ID fields qualify as possible targets of entity resolution; their numeric literals themselves are not names.

No means the field is a typed literal, controlled vocabulary, transaction key or free text for this authoring contract. The dictionary states the reason for every No. Currency and status labels still require controlled-value validation; No does not mean arbitrary text is accepted. Project Type and Contract Type are named setup entities. Contract Type Code is GUID-generated rather than a readable category derived from the name; resolve the setup record and project the exact selected field.

The examples below are synthetic policy phrases, not seeded enterprise records. Replace them with authorized target values for execution. A phrase such as "the primary project manager" is a runtime role reference, not a request to freeze the current manager's username into every future transaction.

## Resolution method and execution boundary

Use a supported, authorized product search/lookup, target setup export or approved read-only result that returns the fields specified by the profile. Apply the required scope before selecting a candidate. The [reviewed VO mappings](../source-mapping.md#product-fact-mappings) establish field provenance and canonical projections; they do not expose those internal VOs as public APIs.

The resolution methods below specify the product record and required returned values. Live GET describe metadata for projects, sovVersions and contracts was verified; see [description mappings](../source-mapping.md#description-sources-and-precedence). This verifies schema descriptions, not live entity resolution or lookup permission. Follow returned resource links and supported query metadata while preserving exact SRC projections. If the configured FSCR execution environment cannot retrieve the scoped record through an approved facility, request the specific product search/export result and mark that lookup Blocked until supplied. Never replace a missing resolver with a fabricated ID, an unscoped result or an invented endpoint.

Table/column provenance for these projections is recorded in the [verified database mappings](../source-mapping.md#table-definitions-and-database-provenance).

For every resolved entity retain input phrase, object/attribute code, entity type, environment, scope, lookup evidence, candidate count, canonical identity and exact projected value/type. Re-resolve internal IDs after migration. Do not silently convert a name predicate to an ID predicate: changing the selected attribute requires an explicit interpreted-rule change.

## Shared ambiguity and value rules

1. Resolve the field and its object before resolving the policy value. Unqualified "project", "contract", "manager" and "status" can refer to different fields or roles.
2. Zero candidates: report the missing record or scope. Multiple candidates: ask for a project number, BU, contract number/version, username/person number or other identifying detail. Do not take the first or closest result.
3. A display name or email address is not guaranteed unique. Cross-check the returned canonical identity; never assume it is a routing username.
4. Project, contract and person reference numbers are text; preserve leading zeros and exact stored representation. IDs use the selected Long field's numeric type. Do not use a business number as an internal ID.
5. Restrict records to the user's authorized scope. A BU is an organization scope, not evidence of person identity or a substitute for data access.
6. Missing optional person details remain missing; do not populate them from another role. The source joins are outer joins.
7. Return the selected field's exact stored name/code or identifier. Normalization may help find candidates, but must not rewrite the emitted canonical value.

## Project

Entity type: Project. Applies to SovVersions.sovProjectId, sovProjectName and sovProjectNumber; Project.projectId, projectName and projectNumber; and ProjectResources.projectId.

Scoped aliases: "SOV project", "project number", "project reference", "project name" and "project identifier", always qualified by the selected object. Example: "for project number FSCR-SOV-001 in FSCR Construction BU". An unqualified project name requires its BU or another unique identifier when results are ambiguous.

Lookup method: retrieve the authorized project by exact project number, or name plus BU, using product project search or an approved project export. Return ProjectId, ProjectNumber (stored in PJF_PROJECTS_ALL_B.SEGMENT1), the translated project name and OrgId/BU. Check that the resolved project is the submitted SOV version's ProjectId when interpreting its related facts. ProjectResources.projectId scopes an assignment; it does not introduce another project.

Canonical identity: the target ProjectId plus environment/BU. Emit the ID for sovProjectId or projectId; emit the returned project name for sovProjectName or projectName; emit the textual ProjectNumber for sovProjectNumber or projectNumber. The exact VO projections are recorded in the source mappings.

## Contract

Entity type: Project-linked Contract. Applies to SovVersions.sovContractId, sovContractName and sovContractNumber; Contract.contractId, contractName and contractNumber.

Scoped aliases: "SOV contract", "project-linked contract", "contract number", "contract reference" and "contract name". Example: "for contract number FSCR-CON-001 linked to project FSCR-SOV-001". A contract number or name alone must not be assumed globally unique.

Lookup method: retrieve the current contract through authorized contract search/export and verify active links to the resolved project. Preserve contract ID and major version with VersionType C. For SOV fields, apply the reviewed unique-contract rule: multiple active links to one contract may resolve; no contract or multiple distinct contracts do not resolve. Do not pick an arbitrary contract.

Canonical identity: current contract Id and MajorVersion in the target environment/project context. Emit Id as Long for either mapped contract-ID field, the returned ContractName for either contract-name field, or textual ContractNumber for either contract-number field. MajorVersion is lookup provenance, not a new SRC condition attribute.

## Contract type

Entity type: Contract Type setup record. Applies to Contract.contractType and contractTypeCode.

Scoped aliases: "contract type", "type of the project-linked contract" and "contract type code". Example: "when the contract type is FSCR Project Contract". Do not interpret this as Project Type or infer a code from the displayed type name.

Lookup method: retrieve the current contract's CONTRACT_TYPE_ID and the corresponding authorized contract-type setup record/export. The reviewed OKC_CONTRACT_TYPES_VL joins OKC_CONTRACT_TYPES_B and OKC_CONTRACT_TYPES_TL; return CONTRACT_TYPE_ID, SET_ID, translated NAME and CONTRACT_TYPE_CODE. Restrict the reference-data set to the applicable setup and clarify duplicate names across sets.

Canonical identity: CONTRACT_TYPE_ID with SET_ID and environment. Emit translated NAME for contractType or the exact GUID-generated CONTRACT_TYPE_CODE for contractTypeCode. The type ID and SET_ID are resolution provenance, not additional SRC condition attributes. Never manufacture the GUID or use the display name in the code field.

## Customer

Entity type: Contract Customer Party. Applies only to SovVersions.sovContractCustomerName.

Scoped aliases: "SOV contract customer", "customer of the project-linked contract" and "contract customer name". Example: "when the SOV contract customer is FSCR Customer A". "Customer" alone does not mean project manager, supplier or submitter.

Lookup method: resolve the project-linked current contract, then retrieve its CUSTOMER-role parties through an approved contract/customer search or export. Retain party identity and name with the contract/version. Confirm which party name actually populates the submitted SOV fact: the reviewed getter uses the first matching header row and does not restrict PrimaryYn. If multiple customer parties or conflicting payload names exist, report ambiguity; do not assert a primary customer or use an arbitrary party.

Canonical identity: returned customer-party identifier plus contract/version. Emit the exact CustomerName string only after confirming that the selected party matches the runtime sovContractCustomerName value. No customer-ID condition is exposed by this workflow.

## Business unit

Entity type: Project Business Unit. Applies to Project.businessUnitId and businessUnitName.

Scoped aliases: "project BU", "project business unit", "business unit of the SOV project". Example: "for projects in FSCR Construction BU". Do not interpret this as the approver's organization or the contract's organization.

Lookup method: retrieve the authorized project and its OrgId, then verify the organization/name against the target project's business-unit lookup or approved setup export. The reviewed project view requires classification FUN_BUSINESS_UNIT. Disambiguate repeated names using canonical organization identity and project scope.

Canonical identity: target project OrgId. Emit that numeric ID for businessUnitId; emit the exact returned BusinessUnitName for businessUnitName. Do not infer a ledger from the BU or add a ledger field that is absent from the template.

## Project type

Entity type: Project Type setup record. Applies to Project.projectTypeId and projectTypeName.

Scoped aliases: "project type", "type of the SOV project". Example: "for projects of type FSCR Construction Type". "Type" alone is ambiguous with Contract Type.

Lookup method: retrieve the actual project type assignment and the corresponding authorized target project-type setup record/export. Return its identifier and display name, retaining any applicability scope supplied by that setup. PJF_PROJECT_TYPES_B.SET_ID defines reference-data sharing scope. Retain SET_ID and applicability to the target project/BU; do not assume a display name is globally unique.

Canonical identity: returned ProjectTypeId and SET_ID in the target environment. Emit that Long for projectTypeId or the exact returned ProjectType name for projectTypeName. Do not use Contract.contractTypeCode.

## Project role

Entity type: Project Role setup record. Applies to ProjectResources.projectRoleId and projectRoleName.

Scoped aliases: "project resource role", "project assignment role", "role on the SOV project". Example: "where the project's active resource role is FSCR Contract Reviewer". A project role is distinct from a security/application role used as a routing action.

Lookup method: resolve the project and retrieve its eligible ProjectResources assignments and role definitions through authorized project resource search/export. Verify StartDateActive on or before today and EndDateActive empty or on/after today, with effective dating as described in the source mapping. Match role and person predicates on the same assignment row.

Canonical identity: returned ProjectRoleId in the assignment/project context. Emit the Long ID for projectRoleId or exact ProjectRoleName for projectRoleName. Do not choose a person merely because another resource row has the requested role.

## Submitter

Entity type: User/person in the SOV Submitter role. Applies to SovVersions.submitter, submitterDisplayName, submitterEmail and submitterPersonNumber.

Scoped aliases: "SOV submitter", "SOV requester", "submitter username", "submitter person number". Example: "when the SOV submitter's username is fscr_sov_requester", or "when the SOV submitter is Alex Example" followed by identity clarification if needed.

Lookup method: retrieve the submitted version's requester identity and validate it through an authorized user/person lookup or export. For this reviewed workflow, Username/requester derives from LastUpdatedBy; display name/email join through the enterprise resource and person number through the effective-dated person. This provenance does not make creator, preparer or manager interchangeable with submitter.

Canonical identity: returned target user identity/person ID where populated. Emit exact Username for submitter; DisplayName for submitterDisplayName; Email for submitterEmail; textual PersonNumber for submitterPersonNumber. A username can exist without the optional person details. If a name cannot resolve uniquely, request username or person number.

## Primary manager

Entity type: User/person in the project's Primary Project Manager role. Applies to Project.primaryProjectManager, primaryProjectManagerDisplayName, primaryProjectManagerEmail and primaryProjectManagerPersonNumber.

Scoped aliases: "primary project manager", "project's primary manager", "primary project manager username". Example: "route to the primary project manager of the SOV project"; a fixed-person condition might say "when the primary project manager's username is fscr_pm".

Lookup method: for a fixed-person condition, use authorized project-team/manager search or export for the resolved project, plus user/person lookup. The reviewed runtime follows TaskStructurePEO.PrimaryResourceId for PJF_STRUCTURES and joins the username through person identity. Preserve that role association; do not use any project-team member or the requester's supervisor.

Canonical identity: primary resource/person plus target username, scoped to the project. Emit Username, DisplayName, Email or textual PersonNumber according to the selected primaryProjectManager field. For dynamic routing, preserve the primaryProjectManager attribute reference; do not freeze a looked-up current username into a policy intended to follow future manager changes. Ask what "manager" means if the primary-project role is not clear.

## Project resource

Entity type: User/person in an eligible Project Resource assignment. Applies to ProjectResources.projectResource, projectResourceDisplayName, projectResourceEmail and projectResourcePersonNumber.

Scoped aliases: "project resource user", "project team member", "person assigned to the SOV project". Example: "where the active project resource username is fscr_reviewer and the same assignment has role FSCR Contract Reviewer".

Lookup method: retrieve authorized project-resource assignments for the resolved project with effective/active dates and person/user values. Use ProjectResourcesVO-equivalent eligibility and same-row correlation from the reviewed source. A unique person may still have multiple assignments; retain ProjResourceId/assignment identity in evidence and clarify any policy requiring one assignee when multiple eligible rows remain.

Canonical identity: assignment/resource identity plus person/user identity in the project. Emit exact Username for projectResource, DisplayName for projectResourceDisplayName, Email for projectResourceEmail or textual PersonNumber for projectResourcePersonNumber. No SRC projectResourceId condition may be invented. Never substitute a missing user detail from the primary manager or submitter.

## Controlled values and non-NER fields

For SOV status use the SOV status domain (StatusType SOV); for project status use the project's status domain; for contract STS_CODE and customer-defined USER_STATUS_CODE use their separate current code-label pairs. Contract Type uses the named-entity profile above. Contract system-status source uses OKC_STATUS. Resolve the exact selected label or code; do not infer a code from the word "Active", and do not equate system and user status.

For Currency Code validate the exact target currency code using an authorized currency lookup/export. A valid currency name is projected to the selected code field, not an instruction to convert amounts. Amounts are typed BigDecimal thresholds with their own scope/currency; version numbers are Long ordinals; descriptions remain free text. Version ID selects an explicit transaction/version fixture and must not be replaced with version number.

No DFF/KFF condition is exposed by the reviewed SOV workflow. Do not create a named-entity profile for an unavailable flexfield or silently map a policy's custom label to Description.

## NER verification cases

| Case | Expected result |
| --- | --- |
| Project number with a leading zero | Preserve the textual reference; return the matching field projection and BU scope. |
| Duplicate project/customer/person name | Request identifying scope; do not return the first candidate. |
| Project name resolves but the policy selected Project ID | Retain the entity identity and emit the canonical numeric ID only after confirming the selected field. |
| Project manager expressed as a runtime role | Keep the dynamic attribute reference; do not turn it into a fixed person's username. |
| Valid username with missing email/person number | Preserve the username and missing optional fields; block only a rule that requires unavailable values. |
| Role and person occur on different resource rows | Do not combine them into a matching assignment. |
| Status Active with no object/domain | Ask SOV, project or contract and resolve the selected domain. |
| Contract type name in two reference-data sets | Ask for the applicable SET_ID/BU context; project the selected name or exact GUID-generated code, not a guessed category. |
| Monetary amount or version ordinal | Parse the typed value; do not call a master-data entity resolver. |
| Missing authorized lookup facility | Request the scoped product result/export and mark the affected lookup Blocked. |
| Customer lookup disagrees with SOV runtime customer name | Report the population/party ambiguity; do not silently change the fact value. |

Record candidate count, selected canonical identity, projected value/type, evidence and actual outcome for execution. Classification completeness is a documentation check; these cases still require a live FSCR/target-environment run.
