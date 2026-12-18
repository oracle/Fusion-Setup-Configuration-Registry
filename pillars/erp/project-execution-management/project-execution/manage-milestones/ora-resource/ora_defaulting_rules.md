# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| lookup_type | PJT_REQMT_MILESTONE | Omitted on any request | No. A conflicting supplied value is invalid. | |
| code → child LookupCode | Use the exact supplied code as the row identity. | Code create or update | No. An update keeps the saved key. | |
| meaning → Code Meaning (child Meaning) | A missing create value produces an empty cell so FSM can return the required-field diagnostic. On update, omission copies the saved Code Meaning. | Code create or update | Yes. FSM validates supplied Code Meaning. | |
| description → child Description | Omission leaves an empty cell on create and copies the saved Description on update. JSON null or an empty string requests a clear. Write an empty cell and require a present JSON null on readback. The string "null" is literal text. | Code create or update | Yes. An update may use clear_description=true instead of supplying description. The alias can accompany other field edits. | |
| enabled → child EnabledFlag | Y when omitted on create. Copy the saved flag when omitted on update. | Code create or update | Yes. Boolean true and false map to Y and N. Y and N are the native text values. | |
| start_date and end_date → child StartDateActive and EndDateActive | Omission leaves the cell empty on create and copies the saved value on update. JSON null or an empty string requests a clear. | Code create or update | Yes. Use YYYY-MM-DD in requests. The native CSV writes dates as YYYY/MM/DD. FSM validates supplied dates. | |
| display_sequence → child DisplaySequence | Omission leaves the cell empty on create and copies the saved value on update. JSON null or an empty string requests a clear. Zero is a value. | Code create or update | Yes. Supply a whole-number sequence for a populated cell. | |
| tag → child Tag | Omission leaves the cell empty on create and copies the saved value on update. JSON null or an empty string requests a clear. | Code create or update | Yes. Supply the intended text. | |
| meaning and description → parent Meaning and Description | Omission keeps the saved parent value. Meaning requires nonblank text when supplied. JSON null or an empty string for Description proposes a clear if deployed metadata permits it. | update_lookup_type preview | Yes. Use the parent preview fields. Native code packages carry saved parent values. | |
| Audit and template columns | Preserve the verified native headers. The parent carries the available saved lookup values, with absent optional fields written as blank cells. The code CSV carries blank audit cells. | Native archive | No. These columns are excluded from request fields. | |
| dff → deployed DFF segments | Omission preserves the saved value. JSON null clears a writable optional segment or context during an update. Resolve field names, context, writable shape and effective lengths through [Reference Lookups](ora_reference_lookups.md). | DFF planning and separately approved item update | Yes. Keep DFF intent in the DFF item workflow. Lookup_DFF is a deployed label for lookupDff when advertised by Fusion. Context Segment maps to __FLEX_Context. Resolve context-specific labels such as TestCtxSeg1 from the selected context. Tag is the native tag field. | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJT.MILESTONE.APPLY_DEFAULTS | step | 30 | apply_default | next->PJT.MILESTONE.RESOLVE_PARENT | PJT.MILESTONE.VALIDATE_REQUEST | stop | Apply the fixed lookup scope and explicit create flag. Preserve omitted edit values when the saved row is resolved. |
