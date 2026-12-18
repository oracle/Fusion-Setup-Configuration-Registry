# Collections Profile Dependencies

Authority: unchanged Core Profile Options and the task SKILL.md workflow. These task rules constrain the consumer; they do not add product behavior or bypass Core approval. Write authorization is enforced by Fusion on the approved request. Successful reads do not prove it; no separate role-export/admin attestation is required and no test write probes privilege.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ICP.DEF | Eligible definition | Yes | All requests | Verify | Unchanged Core service | read_collections_profile_definition | Requested-code identity, IEX ownership and selected task membership | Stop on unavailable or mismatched definition | Exact definition |
| ICP.STATE | Fresh exact configured state | Conditional | Value change | Verify | Successful complete Core scoped read | read_collections_profile_assignment | Safe operation selection and preservation | Refresh after uncertainty; do not infer absence | Current state and selected operation |
| ICP.USER | User create identity | Conditional | Selected User create | Verify | Core user resolver | resolve_collections_profile_user | Creation uses GUID rather than display name | Resolve a unique user | Exact UserName and GUID |
| ICP.VALUE | Supplied value and optional business restriction | Conditional | Value change | Verify | Explicit requested string; reviewed evidence only for any additional business restriction |  | Fusion owns profile-specific accepted-value validation; no prior-success prerequisite | Preserve the explicit value; stop only for missing/invalid input or a violated established restriction | Intended value and applicable restriction |
| ICP.CORE | Core handoff compatibility | Conditional | Value change | Verify | Current Core metadata and explicit-token client |  | Observed expansion differs from documented parent aliases | Core must accept actual capability provenance; stop on mismatch | Independent Core eligibility disposition |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICP.DEPENDENCIES | step | 3 | resolve_dependency | satisfied->ICP.DEFAULTS;blocked->ICP.ERROR | ICP.LOOKUPS | stop | Applicable evidence is complete; skipped conditional dependencies are recorded |
