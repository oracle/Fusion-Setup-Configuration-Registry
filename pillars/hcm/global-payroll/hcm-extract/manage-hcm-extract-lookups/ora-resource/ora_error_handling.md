# Manage HCM Extract Lookups Error Handling

## Minimum Release Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return HCM_EXT_LOOKUPS.RELEASE_BLOCKED. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HCM_EXT_LOOKUPS.RELEASE_ELIGIBLE | terminal | 3 | terminal | none | HCM_EXT_LOOKUPS.CHECK_RELEASE | stop | Only minimum-release eligibility passed; return to existing task metadata routing and complete all normal workflow prerequisites and approvals; this is not task execution or mutation authorization |
| HCM_EXT_LOOKUPS.RELEASE_BLOCKED | terminal | 10 | terminal | none | none | stop | Release eligibility failed; disclose unavailable with detected and required versions for a lower release, or blocked with the actual failure class for missing, invalid, or failed verification; no task-specific operation is authorized |
