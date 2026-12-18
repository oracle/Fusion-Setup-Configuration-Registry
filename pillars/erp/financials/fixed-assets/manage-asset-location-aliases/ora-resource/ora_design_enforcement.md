# Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Partial LOC# alias | Blocker |  | The proposed workflow requires a complete stored asset combination merely to create an alias | Support the supplied partial pattern without requiring a complete combination; use the value resolver findings for supplied components | No automatic expansion |
| Alias task delta | Blocker |  | The proposal changes KFF structures, System Controls, value-set definitions/members or asset combinations as part of the alias artifact | Keep the alias artifact limited to its own records. Route prerequisite changes separately to their owning skills | No cross-task payload |
| Existing alias target | Blocker |  | The proposal would change an alias without an authorized update classification | Consume Operation Classification from ora_reference_lookups.md | Explicit corrected request only |
| Alias update preservation | Blocker |  | The proposal cannot honor the omitted-value handling result | Consume ora_defaulting_rules.md; resolve unsupported clearing or preservation before accepting the proposed delta | Reviewed correction only |

## Translation Parent Scope

The observed translation parent key contains only the alias Name. Prepare
separate artifacts for different structure instances when names repeat; do not
assume the child file can distinguish those parents by StructureInstanceCode.
This is a package-scope safeguard derived from the observed CSV relationship,
not a claim that alias names must be globally unique in Fusion.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LAA.ENFORCE_DESIGN | decision | 70 | design_enforcement | passed->LAA.CHECK_ARTIFACT;blocked->LAA.HANDLE_ISSUES | LAA.APPLY_DEFAULTS | stop | Apply Design Rules and return the accepted design to the parent artifact workflow. |
