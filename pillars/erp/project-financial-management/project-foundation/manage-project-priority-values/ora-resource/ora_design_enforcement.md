# Project Priority Values Design Rules

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fixed scope | Resolve the Manage Project Priority Values task, fixed parent and one explicit operation |
| 2 | Current-state checks | Identify exact matches, conflicts and protected values |
| 3 | Approval and preservation | Bind explicit approval to exact changes and verify the saved state |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Lookup type text | Blocker | resolve_project_priority_lookup | Other lookup type or fields beyond Meaning and Description | Keep Module, REST Access Secured and configuration level protected | No |
| Code create or update | Blocker | read_project_priority_codes | False absence, conflicting state, unsupported rename or delete, or a change outside the approved scope | Use exact code comparison, retain no-ops and require explicit update intent for existing changes | No |
| DFF context and target | Blocker | read_project_priority_codes | Existing code with whitespace requires DFF changes, missing saved context evidence, nonblank context switch or mismatched child | Preserve exact existing codes. Require explicit saved null to select an enabled context | No |
| Bulk write | Blocker | read_project_priority_codes | Fresh state or planned changes no longer match the approved batch | Approve once, recheck before each write and independently verify each save | No |
| Staged DFF continuation | Blocker | read_project_priority_codes | Original approval fingerprint or complete independent base verification is unavailable | Verify every approved base before preparing any child PATCH and retain exact approved DFF intent | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_project_priority_lookup | Any operation | Exact lookup identity and protected controls | ora_reference_lookups.md |
| read_project_priority_codes | Code operations | Complete state, matching identity and preservation evidence | ora_reference_lookups.md |
| read_project_priority_dff_metadata | Any absent code or explicit DFF intent | Writable deployed metadata and enabled context | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.NATIVE_CHECK | step | 27 | design_enforcement | allowed->PJFPR.NATIVE_PREVIEW;issues->PJFPR.BLOCKED | PJFPR.NATIVE_INPUT | stop | Evaluate the immutable native package, business mapping and unchanged values against the native contract |
| PJFPR.DESIGN | step | 60 | design_enforcement | allowed->PJFPR.PREVIEW;already_configured->PJFPR.NO_CHANGE;issues->PJFPR.BLOCKED | PJFPR.DEPENDENCIES | stop | Validate scope and preservation. Classify exact matches and require the approved staged preview and base evidence before proposing DFF continuation |
