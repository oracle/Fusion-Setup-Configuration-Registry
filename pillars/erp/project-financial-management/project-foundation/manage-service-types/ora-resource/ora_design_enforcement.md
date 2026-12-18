# Service Types Design Rules

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fixed scope | Resolve the Manage Service Types task, fixed parent and one explicit operation |
| 2 | Current-state checks | Identify exact matches, conflicts and protected values |
| 3 | Approval and preservation | Bind explicit approval to exact changes and verify the saved state |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Lookup type text | Blocker | resolve_service_type_lookup | Other lookup type or fields beyond Meaning and Description | Keep Module, REST Access Secured and configuration level protected | No |
| Code create or update | Blocker | read_service_type_codes | False absence, conflicting state, unsupported rename or delete, or a change outside the approved scope | Use exact code comparison, retain no-ops and require explicit update intent for existing changes | No |
| DFF context and target | Blocker | read_service_type_codes | Existing code with whitespace requires DFF changes, missing saved context evidence, nonblank context switch or mismatched child | Preserve exact existing codes. Require explicit saved null to select an enabled context | No |
| Bulk write | Blocker | read_service_type_codes | Fresh state or planned changes no longer match the approved batch | Approve once, recheck before each write and independently verify each save | No |
| Staged DFF continuation | Blocker | read_service_type_codes | Original approval fingerprint or complete independent base verification is unavailable | Verify every approved base before preparing any child PATCH and retain exact approved DFF intent | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_service_type_lookup | Any operation | Exact lookup identity and protected controls | ora_reference_lookups.md |
| read_service_type_codes | Code operations | Complete state, matching identity and preservation evidence | ora_reference_lookups.md |
| read_service_type_dff_metadata | Any absent code or explicit DFF intent | Writable deployed metadata and enabled context | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.NATIVE_CHECK | step | 27 | design_enforcement | allowed->PJFST.NATIVE_PREVIEW;issues->PJFST.BLOCKED | PJFST.NATIVE_INPUT | stop | Evaluate the immutable native package, business mapping and unchanged values against the native contract |
| PJFST.DESIGN | step | 60 | design_enforcement | allowed->PJFST.PREVIEW;already_configured->PJFST.NO_CHANGE;issues->PJFST.BLOCKED | PJFST.DEPENDENCIES | stop | Validate scope and preservation. Classify exact matches and require the approved staged preview and base evidence before proposing DFF continuation |
