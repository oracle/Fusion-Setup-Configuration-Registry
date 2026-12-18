# Project Numbering Defaults and Preservation

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Existing field | Exact saved baseline value | User omits that field during update and no explicit Method transition requires a dependent reset; copy it into the complete native row | No; preserve explicit supplied presence and value | find_numbering_details |
| Parent Configure By | Exact saved parent value; original parent CSV heading with no data row | No explicit parent change, or requested basis already matches; includes mixed or inactive row dimensions | Never derive or switch the parent from an override's configure_by | find_numbering_configuration |
| Explicit parent change | Map the confirmed supported target to SourceCode on the exact existing TableName parent key | Actual change_configure_by passes the design confirmation gate | No inferred target, replacement parent or default/detail rewrite | find_numbering_configuration |
| Default Method omitted | Exact saved default Method | update_default omits method | Preserve it; editing Type, Prefix or Next Number alone never switches Method | find_numbering_details |
| Default changes to Manual | Empty Prefix and Next Number; explicitly requested Numeric or Alphanumeric Type | update_default changes Automatic to Manual | Apply the required empty final fields even when omitted; an explicitly supplied nonempty Prefix/Next is invalid, not discarded. Missing Type requires the customer's choice | find_numbering_details |
| Default changes to Automatic | Empty Type; explicitly requested Next Number; supplied Prefix or the saved empty Prefix | update_default changes Manual to Automatic | Clear the no-longer-applicable Type; an explicitly supplied nonempty Type is invalid. Do not infer a counter or prefix from another row | find_numbering_details |
| Default same-method edit | Exact saved values for every omitted managed field | update_default keeps its saved Method | Preserve omitted values and apply valid supplied Type/Prefix/Next changes. A supplied empty Automatic Prefix clears it; omission preserves it | find_numbering_details |
| Override changes to Manual | Empty Prefix and Next Number; explicitly requested Numeric or Alphanumeric Type | update_override changes Automatic to Manual in any supported dimension | Apply required empty final fields even when omitted; require the customer's Type. Explicit nonempty Prefix/Next values are invalid, not discarded | find_numbering_details |
| Override changes to Automatic | Empty Type; explicitly requested Next Number; supplied Prefix or the saved empty Prefix | update_override changes Manual to Automatic in any supported dimension | Clear the no-longer-applicable Type; require the customer's Next Number. Explicit nonempty Type is invalid; do not invent a counter or copy another row's Prefix | find_numbering_details |
| Configure By code | None to ORA_PJF_NONE; Project Unit to ORA_PJF_PROJ_UNIT; Business Unit to ORA_PJF_BU_UNIT; Project Type to ORA_PJF_PROJ_TYPE | Explicit business dimension is supplied | Representation only; an override maps to its own detail SourceCode, not a parent update; blank/null is never defaulted to None | |
| Method code | Manual to MANUAL; Automatic to AUTOMATIC | Explicit business Method is supplied | Representation only | |
| Number Type code | Numeric to NUMERIC; Alphanumeric to ALPHANUMERIC | Explicit manual Type is supplied | Representation only; no Type for Automatic | |
| Explicit empty Prefix | Empty PrefixValue cell | Automatic default or Project Unit, Business Unit or Project Type override explicitly clears Prefix | Never infer a clear from user omission; null and other encodings stay unresolved | |
| New override | No inferred Method, manual Type or Next Number | Creating a determinant override | Obtain conditionally required business choices | |
| Initial page default | UI initialization sets None when enhanced numbering is enabled or obsolete and parent Configure By is null or empty; creates missing default as Manual/Alphanumeric | Task UI entry only | Preserve nonempty saved values; this is not an FSM creation default | |
| Hidden Starting Number | Follows changed Next Number before detail persistence | Product persistence of a changed Next Number | System maintained; not a business input or extra CSV field | |

Initial default creation can commit on page entry separately from subsequent
pending edits. This is distinct from updating an existing default. Native
serialization of the resulting default row belongs to the reference resource;
the UI's resets alone do not establish arbitrary import or override behavior.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJN.DEFAULTS | step | 40 | apply_default | applied->PJN.DESIGN;issues->PJN.ISSUES | PJN.DEPENDENCIES | stop | Apply documented business-to-code mappings and omitted-value preservation only after complete baseline resolution |
