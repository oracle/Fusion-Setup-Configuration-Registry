# Credit case folder template input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Setup identity | Exact existing CfTemplateName | Return missing identity | Ask for the missing business key | Every request |  |
| Requested behavior | Explicit nonblank Description for one named header | Return missing intent | Ask for the change to review and its intended outcome | Every request |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Task-specific inputs | Require exactly one header and a nonblank description of at most 240 characters. Reject unknown targets, unsupported operations and attempts to update keys or shared data. | Design review |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCFT.INPUT | decision | 10 | validate_input | valid->ARCFT.DEPENDENCIES;invalid->ARCFT.ERROR | none | stop | Review identity and requested changes |

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: ORA_AR_CM_CASE_FOLDER_TEMPLATE::Description -->
