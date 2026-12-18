# Collections Profile Design Gates

Authority: unchanged Core Profile Options and the task SKILL.md workflow. These task rules constrain the consumer; they do not add product behavior or bypass Core approval. Authorization privilege: FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV, as declared in unchanged Core. Known unresolved authorization denial blocks another attempt; absence of standalone privilege evidence does not.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error |  | Wrong task, unqualified profile or definition/level mutation | Resolve the requested code through Core and confirm IEX ownership/task membership; no fixed profile list | No silent substitution |
| Configured change | Error | read_collections_profile_assignment | Stale/incomplete/ambiguous state or conflicting identities | Fresh exact state; one prepared value change | Read only |
| Configured change | Error |  | Missing/invalid supplied value, violated established business restriction, disabled/restricted level or unresolved Core capability handoff | Preserve actual evidence; defer profile-specific value validation to Fusion; stop on these unresolved prerequisites | No Core modifications |
| Before live operation | Error |  | No confirmed business design or no approval for exact immutable Core preview | Show environment, actor, scope, previous/proposed value, method/body and cleanup | Only fresh confirmation/approval |
| After write | Error |  | Required per-profile stored readback, preservation, effective/precedence or applicable consuming activity demonstration unresolved | Report each requirement independently; never claim live PASS from initiation | Fresh supported reads; no replay |
| Cleanup | Error |  | Unsupported restoration/unset route or no separate cleanup approval | Capture previous state and qualify supported cleanup before testing | No arbitrary delete |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| read_collections_profile_assignment | Before a configured change | Fresh complete exact scope and current value | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICP.DESIGN | decision | 5 | design_enforcement | pass->ICP.HANDOFF;fail->ICP.ERROR | ICP.DEFAULTS | stop | Before Core handoff; write-specific gates apply only to value changes |
