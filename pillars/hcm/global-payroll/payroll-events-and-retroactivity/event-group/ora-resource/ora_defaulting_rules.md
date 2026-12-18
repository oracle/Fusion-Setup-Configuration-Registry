# Event Group Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EventGroupCode | Copy the exact supplied EventGroupName | Create or amend intent only, and EventGroupCode is omitted; never for deletion | No; preserve an explicitly supplied code | |

The resulting code must still pass target-release attribute validation. This default does not establish permitted length or characters.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVENT_GROUP.DEFAULT_CODE | step | 4 | apply_default | applied->EVENT_GROUP.RESOLVE_REFERENCES;preserved->EVENT_GROUP.RESOLVE_REFERENCES;blocked->EVENT_GROUP.RETURN_ISSUES | EVENT_GROUP.VALIDATE_INPUT | stop | For create/amend, copy EventGroupName only when EventGroupCode was omitted. For any deletion preserve supplied identity without defaulting; return preserved and resolve the existing record before accepting a key. |

## Source

- User clarification on 2026-10-01: EventGroupCode is optional and may default to the name.
