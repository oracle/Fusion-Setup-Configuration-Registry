# Collections Profile Defaulting

Authority: unchanged Core Profile Options and the task SKILL.md workflow. These task rules constrain the consumer; they do not add product behavior or bypass Core approval. A profile-specific runtime fallback or domain must not be generalized to another profile or used to rewrite a supplied value. No universal zero, clamp, integer/range or allowed-value rule is inferred. Missing value requires clarification. Omitted fields stay omitted.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ProfileOptionValue | No task-authored business default | All set/create/update requests | No |  |
| Operation | Create or update selected from fresh exact state; equal value is no-op | Unrestricted set intent | No; preserve explicit operation restriction | read_collections_profile_assignment |
| Scope | No inferred level or username; SITE identity only after explicit SITE selection | Configured request | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICP.DEFAULTS | step | 4 | apply_default | applied->ICP.DESIGN;invalid->ICP.ERROR | ICP.DEPENDENCIES | stop | Preserve supplied values; no applicable default is a normal recorded skip |
