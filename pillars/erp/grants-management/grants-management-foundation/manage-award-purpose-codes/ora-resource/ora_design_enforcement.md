# Award Purpose Codes Design Rules

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fixed scope | Resolve the Grants task, fixed parent and one explicit operation |
| 2 | Current-state checks | Identify exact matches, conflicts and protected values |
| 3 | Approval and preservation | Bind explicit approval to exact changes and verify the saved state |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Lookup type text | Blocker | resolve_award_purpose_code_lookup | Other lookup type or fields beyond Meaning and Description | Keep Module, REST Access Secured and configuration level protected | No |
| Code create or update | Blocker | read_award_purpose_code_codes | False absence, conflicting state, unsupported rename or delete, or a change outside the approved scope | Use exact code comparison, retain no-ops and require explicit update intent for existing changes | No |
| DFF context and target | Blocker | read_award_purpose_code_codes | Existing code with whitespace requires DFF changes, missing saved context evidence, nonblank context switch or mismatched child | Preserve exact existing codes. Require explicit saved null to select an enabled context | No |
| Bulk write | Blocker | read_award_purpose_code_codes | Fresh state or planned changes no longer match the approved batch | Approve once, recheck before each write and independently verify each save | No |
| Staged DFF continuation | Blocker | read_award_purpose_code_codes | Original approval fingerprint or complete independent base verification is unavailable | Verify every approved base before preparing any child PATCH and retain exact approved DFF intent | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_award_purpose_code_lookup | Any operation | Exact lookup identity and protected controls | ora_reference_lookups.md |
| read_award_purpose_code_codes | Code operations | Complete state, matching identity and preservation evidence | ora_reference_lookups.md |
| read_award_purpose_code_dff_metadata | Any absent code or explicit DFF intent | Writable deployed metadata and enabled context | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GMS.AWARD_PURPOSE_CODES.DESIGN | step | 60 | design_enforcement | allowed->GMS.AWARD_PURPOSE_CODES.PREVIEW;already_configured->GMS.AWARD_PURPOSE_CODES.NO_CHANGE;issues->GMS.AWARD_PURPOSE_CODES.BLOCKED | GMS.AWARD_PURPOSE_CODES.DEPENDENCIES | stop | Validate scope and preservation. Classify exact matches and require the approved staged preview and base evidence before proposing DFF continuation |
