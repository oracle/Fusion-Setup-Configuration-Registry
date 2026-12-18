# Learning Paths Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| learningItemType | ORA_SPECIALIZATION | Create omits type | No; preserve a supported explicit value | |
| learningItemPublisher | ORA_LEARNING_DEPT | Create omits Publisher, or invalid explicit selection falls back with a warning | Preserve valid choices after live code/meaning resolution; warn only for an invalid explicit selection and continue creation with default | resolve_learning_path_publisher |
| learningItemStatus | ORA_DRAFT | Draft-first creation is requested | No; send ORA_DRAFT explicitly and validate it instead of accepting the target ORA_ACTIVE default | resolve_learning_path_lifecycle_values |
| learningItemVisibility | PUBLIC | Create omits visibility and the user approves Public visibility | No; never widen visibility silently | |
| Activation behavior | Separate operation | Every create or update | No | |
| activitySectionStatus | ORA_ACTIVE | New specialization section; confirm current ORA_WLF_LI_STATUS membership and enabled/date validity | Do not copy the parent Draft status; do not overwrite existing-section lifecycle choices | resolve_learning_path_section_status |
| Dependency graph | No implicit edges | No predecessor edges are supplied | No; never invent prerequisite ordering | |
| learningItemNumber, activitySectionNumber, activityNumber | Server generated; omit caller values through the confirmed loader contract and collect returned identities | New path, section and activity-association creation described by the developer on 2026-10-07 | No; do not manufacture numbers or request them as mandatory intake. Existing-item elearn references remain explicit; validate generated-key linkage separately | resolve_learning_path_loader_registration |
| Batch failure scope | Block only the affected row or grouped path | Some rows are invalid | No; preserve valid independent rows for preview | |

## Task Nodes

The reviewed server create rule defaults omitted status to `ORA_ACTIVE`.
Always serialize `ORA_DRAFT` for Draft intent. Lookup success does not establish
create-role authorization: the source validator restricts provider users to
Active, while its non-provider branch accepts Active or Draft. Retain the
privilege gate; never substitute Active for a requested Draft. See
[source evidence](../references/source-review.md).

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LPT.APPLY_DEFAULTS | decision | 4 | apply_default | applied->LPT.ENFORCE_DESIGN;preserved->LPT.ENFORCE_DESIGN;blocked->LPT.HANDLE_ERROR | LPT.RESOLVE_REFERENCE | stop | Validated rows omit only a documented safe default |

### Section status resolver

`resolve_learning_path_section_status` follows the declared current lookup and
metadata checks in [the section status mapping](../references/section-status-source.md).
It supplies `ORA_ACTIVE` only for new sections and preserves existing states.
