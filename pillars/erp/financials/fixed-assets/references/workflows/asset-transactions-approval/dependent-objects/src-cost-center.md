# Cost Center

SRC object code: `CostCenter`. Registered display name: `Cost Center`.

Distinct cost-center values derived from the approval-related assignment expense accounts, together with the department cost-center manager resolved from workforce setup. The cost-center role is identified by the FA_COST_CTR qualifier in the book chart of accounts.

The Policy display name column gives the general usage name qualified by this object. It is distinct from the exact spreadsheet label, registered SRC label/code and database identifiers. Synonyms are scoped to this object. An unqualified term that matches multiple objects or fields requires clarification. Flexfield aliases identify storage slots only; customer business labels require the deployed context mapping.

| Policy display name | Unambiguous synonyms | SRC spreadsheet display name (exact) | Registered SRC attribute display name | SRC attribute code | Type | Description and value handling | Workflows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cost Center: Cost Center | Cost Center for Cost Center | Cost Center | Cost Center | costCenter | String | Cost-center segment value of the assignment expense account, resolved by the FA_COST_CTR chart-of-accounts qualifier. It is a segment value rather than an HR organization identifier. NER candidate: No. | Asset Transactions Approval |
| Cost Center: Cost Center Manager ID | Cost Center Manager ID for Cost Center; cost center manager person ID of Cost Center | Cost Center Manager ID | Cost Center Manager ID | costCenterManagerId | String | Person identifier configured as manager for the department cost-center information. It is an internal person ID, not the manager’s employee number. NER candidate: No. | Asset Transactions Approval |
| Cost Center: Cost Center Manager Name | Cost Center Manager Name for Cost Center; cost center manager display name of Cost Center | Cost Center Manager Name | Cost Center Manager Name | costCenterManagerName | String | List/display name of the configured department cost-center manager. NER candidate: No. | Asset Transactions Approval |
| Cost Center: Cost Center Manager User Name | Cost Center Manager User Name for Cost Center; cost center manager login name of Cost Center | Cost Center Manager User Name | Cost Center Manager User Name | costCenterManagerUserName | String | Application user name of the configured department cost-center manager, used as a routing principal. The query requires a current primary, non-inactive employee or contingent-worker assignment for the manager. NER candidate: No. | Asset Transactions Approval |
| Cost Center: Cost Center Name | Cost Center Name for Cost Center; cost center value description of Cost Center | Cost Center Name | Cost Center Name | costCenterName | String | Description of that cost-center segment value in the book chart of accounts. This is the GL segment-value description, not the department name. NER candidate: No. | Asset Transactions Approval |
