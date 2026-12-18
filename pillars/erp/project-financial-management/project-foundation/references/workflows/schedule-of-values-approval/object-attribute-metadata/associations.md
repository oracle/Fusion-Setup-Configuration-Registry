# Schedule of Values Approval object relationships

The configured stage is `PrjPjfScheduleOfValuesApprovalStage`, with collection `SovVersions`. Preprocessing locates the version using the transaction ID as `SovVersionId`. The following aliases, parent relationships, repetition flags and collection keys are verified in FactSD.xml. See [source evidence](../source-mapping.md) and [workflow semantics](../policy-interpretation.md).

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Schedule of Values | SovVersions | Root | N | sovVersionId |
| Contract | Contract | Schedule of Values | N | contractId, majorVersion |
| Project | Project | Schedule of Values | N | projectId |
| Project Resources | ProjectResources | Schedule of Values | Y | projectResourceId |

## Fact identity and runtime keys

Registered fact names are workflow-prefixed: `PrjPjfScheduleOfValuesApproval.SovVersions`, `PrjPjfScheduleOfValuesApproval.Contract`, `PrjPjfScheduleOfValuesApproval.Project` and `PrjPjfScheduleOfValuesApproval.ProjectResources`. Keep these distinct from display aliases, collection names and object codes.

| Collection | AM usage / VO | VO row key |
| --- | --- | --- |
| SovVersions | SovVersions1 / SovVersionsVO | SovVersionId |
| Contract | Contract1 / ContractVO | Id, MajorVersion |
| Project | Project1 / ProjectVO | ProjectId |
| ProjectResources | ProjectResources1 / ProjectResourcesVO | ProjResourceId |

The seeded collection key `projectResourceId` and VO row key `ProjResourceId` are different representations. Preserve both; neither `projectResourceId` nor `majorVersion` is a mapped condition attribute in the reviewed ObjectSD/configuration. Do not rename technical keys to make them look like condition attributes.

The SOV view obtains its project through ProjectId. Its calculated ContractId resolves active current-version project-contract links only when one distinct contract is found. Project Resources is repeating and date-filtered; match role and resource predicates against the same assignment row.

## FARE association configuration

The current ApprovalRoutingConfig.xml uses workflow `FinFunSharedCommonWorkflowComposite#PrjPjfScheduleOfValuesApproval`, stage PrjPjfScheduleOfValuesApprovalStage, SRC rule/config providers and root collection **ScheduleofValues**. This FARE collection name differs from the SRC stage/FactSD collection **SovVersions**. Preserve both layer-specific names; do not silently rename one to the other.

| FARE collection | Parent collection | Parent VO attribute | Child VO attribute | Repeating |
| --- | --- | --- | --- | --- |
| ScheduleofValues | Root | TransactionId equivalent | SovVersionId | N |
| Project | ScheduleofValues | ProjectId | ProjectId | N |
| ProjectResources | ScheduleofValues | ProjectId | ProjectId | Y |
| Contract | ScheduleofValues | ContractId | Id | N |

The FARE keys are SovVersionId, ProjectId, ProjResourceId and Id/MajorVersion respectively. Empty JoinConditions in the product config and the absence of AM view links do not remove these separately configured FARE associations. Validate the collection names and bindings together in the target deployment.

`Task.creator` is additionally present in TemplateNameMapping, without a Task VO usage or a Task fact in the reviewed PJF FactSD. Verify framework/target-template availability separately. Internal SOV line, task-association, contract-line and billing-summary accessors are calculation dependencies, not additional mapped product facts.
