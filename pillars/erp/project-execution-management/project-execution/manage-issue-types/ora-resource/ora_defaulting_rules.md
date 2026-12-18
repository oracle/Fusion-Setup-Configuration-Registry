# Defaulting and Preservation

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| From Date | Ask the user for the date when missing and suggest today's date in the user's timezone when known. Use it only after the user confirms. | Proposed create | No | |
| Description and To Date | Omitted values stay absent from local validation. Serialize them as empty cells for a new type. | Proposed create | No | |
| Saved values | Carry forward the exact existing Name, Enterprise and all omitted fields. Use an empty Description or To Date for an explicit clear. Preserve the saved translation row for a date-only update. For a Description change, use the source-language export and write the requested value in both the base and source-language rows. | Proposed update | No | |
| Enterprise and display language | Resolve from the completed target baseline for package preparation. No derived values are produced during local proposal validation. | Proposed create | No | |
| Initial display translation | Write the new parent's exact Name and Description in one translation row. Set both Language and SourceLang to the verified display-language code from the completed baseline export. | New create ZIP preparation | No | |
| Disabled | The native CSV has no Disabled column. | Any create | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJE.IT.CHECK_OMISSIONS | step | 40 | apply_default | preserved->PJE.IT.RETURN_VALIDATION | PJE.IT.CHECK_INPUT | stop | Confirm that preparation follows the omission and initial-language rules. Validation of a finalized ZIP does not rewrite it. |
