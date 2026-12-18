# Project Note DFF Planning Defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJF_NOTE_DFF.DEFAULTS | step | 40 | apply_default | passed->PJF_NOTE_DFF.DESIGN;failed->PJF_NOTE_DFF.RETURN_ISSUES | PJF_NOTE_DFF.DEPENDENCIES | stop | Selected context/character-segment/label definition operation |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Existing values | Preserve exact omitted values before considering any new-row default; no automatic identity or column change | Update | No |  |
| Name / SegmentCode | Use the resolved supplied counterpart; ask on conflict or ambiguous descriptive suffix. Preserve meaningful names such as Phone Number. | New segment with one value omitted | No |  |
| SegmentIdentifier | Preserve an explicit valid identifier. If absent, propose a lower-camel-case identifier derived from the resolved segment name/code; validate ASCII letter/alphanumeric syntax, length and uniqueness. Do not silently strip punctuation, truncate or repair collisions | New segment API identity | No |  |
| ContextIdentifier | Preserve an explicit valid identifier. If absent, propose a CamelCase identifier derived from the resolved context name/code; validate ASCII letter/alphanumeric syntax, length and case-insensitive uniqueness. Do not copy a spaced display name verbatim or silently repair invalid characters/collisions | New ordinary context API identity | No |  |
| Data type | Use clear description clues, then value-set cues, then registered column family; check date-time before date. Conflicts block; no numeric/date family is established for these registrations | Data type omitted | No |  |
| ColumnName | Highest numeric assigned suffix plus 1 in selected registered family; include disabled and proposed assignments, and globals for a context field. Stop if unregistered, observed occupied, incompatible or beyond capacity; never auto-fill gaps. Check every exported context before proposing a global column; disclose excluded/undeployed coverage | New column omitted | No | find_pjf_note_dff_current_configuration |
| SequenceNumber | Highest valid sequence plus 10 in exact global or ordinary context scope; empty scope uses 10. Include disabled and proposed segments; malformed evidence or collision blocks | New sequence omitted | No | find_pjf_note_dff_current_configuration |
| Prompt / ShortPrompt | Prompt copies resolved Name. Internal ShortPrompt copies Prompt only if absent and is emitted only when declared by native headers; omit ShortPrompt from the user-visible blueprint | New prompt omitted | No |  |
| ValueSetCode / DisplayType | No silent default; resolve an actual existing compatible FORMAT/INDEPENDENT set and explicit supported display, or return pending input | Omitted | No |  |
| Flags and default expressions | For an optional editable text field, propose enabled Y, required N, read-only N, BI N and no default. Honor explicit supported required/read-only choices and a verified CONSTANT. Never overwrite supplied or existing settings | New controlled field | No |  |
| DisplayWidth | Propose the verified positive character maximum of the chosen compatible character value set, within 1 through 999; record as an FSCR design choice. Explicit width wins; native omission is not permitted | New controlled TEXT_BOX with width omitted | No | find_pjf_note_dff_value_set |
| MultirowUniqueKeyFlag | Omit this unsupported field from populated ordinary-segment delta members; do not add a blank column. Preserve unrequested baseline settings through omission. A requested change, incompatible existing nonblank setting or multirow request blocks the dependent operation | Ordinary DFF context-sensitive segment | No |  |
| forceDeployment | String false under the common deployment contract | Omitted deployment option | No |  |
