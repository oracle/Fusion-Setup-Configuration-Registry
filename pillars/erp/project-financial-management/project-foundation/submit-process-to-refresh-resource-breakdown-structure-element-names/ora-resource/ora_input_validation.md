# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation exactly submit or resume | Reject missing/other operation | Provide one supported operation | Always |  |
| Target | One explicit TargetEnvironment matching the active project | Hold preparation | Resolve target identity from the selected workflow | Always | verify_process_context |
| Existing request | Positive requestId and expected job for resume; no new request for an existing ID | Hold resume | Use the captured request receipt | Resume |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Scope and identity | Require exact task code PJF_SUBMIT_PROCESS_TO_REFRESH_RESOURCE_ELEMENTS and one target. The process has no business selectors. | Always | verify_process_context |
| Field shape | Accept only declared fields. Reject fractions, zero/negative IDs, noncanonical unresolved identifiers, null required values and unsupported request selectors. This task has no subprocess selector. | Submit |  |
| Parameter contract | Use only the fixed job, application and product. Omit requestParameters entirely and reject business selectors or conflicting job overrides. | Submit |  |
| Request reuse | If a request ID is supplied, select resume and do not construct another submit call. | Resume |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RBN.INPUT | step | 1 | validate_input | passed->RBN.DEFAULTS;failure->RBN.ISSUES | none | stop | Validate submit or resume input; collect only submit-specific fields for submit |
