# Statement cycle dependency readiness

## Dependency Rules

| Dependency | Applies When | Status | Resolver | If Missing | User Guidance |
|---|---|---|---|---|---|
| Target cycle, intervals and dates | Existing calendar or proposed change | Required | | Block the affected plan | Obtain current same-task export and identify its scope |
| Valid target business unit | Calendar dates supplied | Required | | Flag unverified unit | Use approved target business-unit evidence in the project |
| Complete entity and field lifecycle contract | Import requested | Required | | Block submission | Confirm import-hook behavior, field ownership, defaults and effects on existing dates |

An empty template describes package structure. It supplies no evidence of
current membership, unique identity, availability of a proposed unit or
calendar state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STCY.CHECK_DEPENDENCIES | decision | 20 | resolve_dependency | available->STCY.REVIEW_CHANGE;missing->STCY.HANDLE_ERROR | STCY.CHECK_INPUT | stop | Check all evidence needed for the requested planning or validation operation |
