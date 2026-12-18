# Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| resolve_reference_data_set | Reviewing a code row with a reference set | Existing target-environment evidence with SetCode | Verify one exact set code. During FSM import, SetIdLookupVO binds the code and resolves target SetId from FND_SETID_SETS_VL. | Preserve SetCode in the CSV identity. SetId is an import-resolved value. | A missing set produces an FSM row warning and skips the row. Hold ambiguous matches before packaging. |

## Lookup Execution Rules

| Situation | What Happens |
| --- | --- |
| Reference group or application taxonomy | UI supplies candidate context through selection lists. Import field resolution and failure behavior are TBD. |
| Configuration level or REST access | Review the field-specific code and operation evidence. Public lookup values do not establish the GL task's write or reference contract. |
| Language or flexfield context | Confirm target-language and activated-segment conditions before relying on a target match. |
