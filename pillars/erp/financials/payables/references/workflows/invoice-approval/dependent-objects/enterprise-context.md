# Objects referenced by Invoice Approval

These objects are owned outside the Invoice Approval workflow. Load only those actually named by the policy. Their enterprise identifiers are not new SRC object codes; bind to the workflow attribute that exposes the needed value.

| Referenced object | Description | Attributes needed when referenced | Owning metadata/retrieval |
| --- | --- | --- | --- |
| Business unit | Organizational unit processing the invoice | BU ID/name, active/effective context, primary ledger, legal entity | Organization Structures; declared `finBusinessUnitsLOV` route. |
| Ledger / chart of accounts | Accounting and account-structure context | Ledger ID/name, currency, COA instance, segment qualifiers/value sets | General Ledger and Financial Reporting Structures; [KFF retrieval](../flexfields/kff.md). |
| Legal entity | Legal reporting entity for the invoice context | Legal entity ID/name, ledger association | Legal Structures; organization-structures `legalEntitiesLOV` lookup and ledger finder. |
| Supplier / supplier site | Trading party and purchasing/payment site referred to by the invoice | Supplier ID/number/name/type; site ID/code, BU and active context | Supplier Management; customer values from the owning supported lookup. [Supplier DFF attributes](supplier-flexfields.md), [site DFF attributes](supplier-site-flexfields.md). |
| Account / cost center | Accounting combination or segment referred to by an allocation | COA, combination ID, segment position/qualifier, value set/code/description; manager mapping if requested | Financial Reporting Structures; [KFF retrieval](../flexfields/kff.md). |
| Invoice requester | Requesting person's effective HCM context | Assignment, grade, job/level, position, organization, manager identity/type | HCM; [requester attributes](invoice-requester.md), SRC object `RequesterHCMDetails`. |
| Invoice creator | Creating person's effective HCM context | Assignment, grade, job/level, position, organization, manager identity/type | HCM; [creator attributes](invoice-creator.md), SRC object `SubmitterHCMDetails`. |
| Workflow submitter | Person submitting the approval workflow | User identity and task-creator display name | Workflow / identity; [Task attributes](workflow-submitter.md). |
| Project/task | Project work referred to by an invoice allocation | Project/task IDs and numbers, owning unit, managers and effective context | Project Management; [task](project-task.md), [team member](project-team-member.md), [classification](project-classification.md). |
| Purchase order | Purchasing document, line or schedule matched to the invoice | Header terms, line category/purchase basis, schedule destination/match level and matched amounts | Purchasing; [header](purchase-order-header.md), [line](purchase-order-line.md), [schedule](purchase-order-schedule.md). |
| Approval group / user / hierarchy | Intended routing recipient or source of approvers | Exact group/user identity, effective membership, hierarchy starting person/type/level/stop and fallback when stated | Identity, HCM and workflow owners. A role label or display name alone is not an approver identity. |
| Lookup / value set | Domain giving a stored code its business meaning | Type/set identity, stored code, display meaning, effective/enabled state and dependency context | Owning product or `core/fusion-api/apps-common/lookups/` and `value-sets/` read contracts. |

Use exact identifiers or unique names qualified by the owning context. Distinguish unresolved, ambiguous and unavailable values. A requester is not automatically the creator; a project manager is not automatically the task manager; a cost-center value does not supply a manager. Keep customer-specific mappings with the project interpretation rather than in this reusable dictionary.
