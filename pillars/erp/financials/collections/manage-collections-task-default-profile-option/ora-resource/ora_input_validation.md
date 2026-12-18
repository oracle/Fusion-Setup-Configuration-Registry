# Collections Profile Input Validation

Authority: unchanged Core Profile Options and the task SKILL.md workflow. These task rules constrain the consumer; they do not add product behavior or bypass Core approval. Definition and effective-session reads need no configured scope. Reject duplicate/conflicting bulk identities before a preview; this wrapper executes one configured value at a time.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and environment | Exact task code, selected environment and explicit project | Stop before lookup | Resolve through the implementation router | Every request |  |
| Profile and intent | Exact requested Collections profile code; definition/configured/effective read or set/create/update | Clarify exact profile and intent | Do not infer eligibility from IEX prefix | Every request |  |
| Configured scope | SITE/SITE, PRODUCT/IEX or one exact USER username | Clarify scope | Do not use an ambiguous display name | Configured read or value change |  |
| Intended value | Explicit string ProfileOptionValue; preserve any established business restriction | Stop if missing or structurally invalid | Preserve the supplied string for Core/Fusion validation; no mandatory finite domain or inferred numeric range/default | Value change |  |
| Field boundary | Only task/profile/operation/level/scope/value business inputs | Reject extra fields | Definition, SQL, level flags, audit and ownership fields remain read-only | Value change |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICP.INPUT | step | 1 | validate_input | valid->ICP.LOOKUPS;invalid->ICP.ERROR | none | stop | An exact profile request is selected |
