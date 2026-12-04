# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation exactly submit or resume | Reject missing/other operation | Provide one supported operation | Always |  |
| Target | One explicit TargetEnvironment matching the active project | Hold preparation | Resolve target identity from the selected workflow | Always | verify_process_context |
| Existing request | Positive requestId and expected job for resume; no new request for an existing ID | Hold resume | Use the captured request receipt | Resume |  |
| Expenditure organization selection | OrganizationName, or OrganizationId; both are required after resolution. Supplied name must be nonblank and at most 240 characters; supplied ID must be a positive integer of at most 18 digits. | Ask for an organization name or ID when neither is supplied; reject explicit blank/null or invalid supplied values | Resolve the omitted identity through the active PA_EXPENDITURE_ORG REST lookup. If both are supplied they must match. | Submit | resolve_expenditure_organization |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Scope and identity | Require exact task code PJF_SUBMIT_PROCESS_TO_BUILD_NEW_ORGANIZATION_BURDEN_MULTIPLIERS and one target. Submit obtains organization identity at BNM.REFERENCES; resume uses the bound accepted receipt. | Always | verify_process_context |
| Field shape | Accept only declared fields. Reject fractions, zero/negative IDs, noncanonical unresolved identifiers, null required values and unsupported request selectors. This task has no subprocess selector. | Submit |  |
| Parameter contract | Use only the fixed job, application, product and declared ordered string arguments. Do not accept conflicting job overrides. | Submit |  |
| Request reuse | If a request ID is supplied, select resume and do not construct another submit call. | Resume |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BNM.INPUT | step | 1 | validate_input | passed->BNM.DEFAULTS;failure->BNM.ISSUES | none | stop | Validate submit or resume input; collect only submit-specific fields for submit |
