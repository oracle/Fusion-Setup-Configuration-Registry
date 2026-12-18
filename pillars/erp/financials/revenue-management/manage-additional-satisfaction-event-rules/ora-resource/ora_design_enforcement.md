# Additional Satisfaction Event Rule Enforcement

Task: Manage Additional Satisfaction Event Rules (ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES).

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Preserve intended rule scope | Evaluate the resulting root plus condition query, not only supplied changes |
| 2 | Enforce source-backed business constraints | Positive unique priority, intended additional event, meaningful conditions and conditional expiration |
| 3 | Protect evidence and identity boundaries | Block unsupported key/audit edits and unqualified condition compiler behavior before preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Error |  | Name, event, Priority, EnabledFlag or intended conditions absent | Ask for business values; do not infer applicability | No silent fix |
| Multiple matching rules | Error |  | ContingencyName is ambiguous or Priority collides with another rule | Resolve exact identity or business priority | No silent renumbering |
| Automatic fulfillment | Error |  | Basis selected with missing/nonpositive ExpirationDays | Obtain positive days after basis; SRC-ASE-UI-AM / SRC-ASE-EO | Only explicit correction |
| In-use rule | Error |  | Request rewrites observed InUseFlag, renames identity, or changes protected condition behavior without field-specific support | Preserve observed state and resolve the exact supported change; do not bypass UI restrictions through import | No |
| Condition query | Error |  | Arbitrary SQL or unqualified compiler, wrong rule-query id mapping, missing WHERE conditions, oversized SELECT | Use reviewed restricted condition generation and exact task graph; SRC-ASE-AMIMPL / SRC-ASE-UI-AM / SRC-ASE-QB-EO | No unreviewed rewrite |
| Seeded context dependencies | Error |  | Request independently edits source-owned context metadata without evidence | Retain exact dependency definitions; stop unsupported independent changes | No |
| Unresolved DFF/choice behavior | Error |  | Current operation requires missing configuration or resolver evidence | Report evidence_unresolved; any application-validation uncertainty acceptance follows the active governed contract and never bypasses identity or proven-invalid checks | No silent override |
| Retirement | Error |  | Requested end-date or physical CSV deletion has no task import contract | Clarify a supported EnabledFlag change as a separate operation; do not equate disabling with deleting | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASE_ENFORCE | step | 50 | design_enforcement | pass->ASE_HANDOFF;missing->ASE_RETURN_ISSUES;invalid->ASE_RETURN_ISSUES | ASE_CHOICES | stop | Selected task; evaluate only the documented applicability conditions |

## Selected rule checks

Validate required expiration days on every selected rule with a supported basis. With exact usage Y allow only Description, EnabledFlag and Priority changes. A configured-segment override cannot exempt another changed field. Preserve existing values in replayed parent rows.

## Root and query import envelope

Every query create must pair with exactly one newly created rule using its unique source ID in QueryName. Every query update must include the owning rule root update envelope, retain the existing identity, and prove InUseFlag=N or a present blank. The reviewed native view-only guard protects Y; a present blank is preserved without inventing an N default. Missing or unexpected usage values remain blocked. A query-only package is skipped by the task import hook. Preserve all seeded contexts and existing condition text outside an explicitly requested bounded condition change. The root commit precedes Query Builder import; report partial success and inspect the exact outcome before any recovery. SRC-ASE-AMIMPL / SRC-ASE-QB-AMIMPL.

## Required existing CSV ancestors

When a query is present, replay exactly the one current task Context and QueryGroup ancestor row from the verified baseline, clearing only declared audit fields. These are unchanged package dependencies, never create operations or permission to edit seeded metadata. The independent validator rejects missing, extra or changed dependency rows. The server CSV converter resolves child parent IDs from supplied parent-row keys and reports missing parents; it does not synthesize the context from prefixed query columns. SRC-FSM-CSV-XML817-830.
