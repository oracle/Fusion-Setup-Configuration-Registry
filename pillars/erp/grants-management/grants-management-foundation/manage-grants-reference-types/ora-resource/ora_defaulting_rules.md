# Grants Reference Type Resulting Values

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Name | Original exact requested Name or exact saved Name on update | Every resulting row | No | find_grants_reference_type_by_exact_name |
| From Date on create | Explicit requested calendar date | Verified absent Name with creation allowed | No | |
| From Date on update | Saved value | Existing definition | No | find_grants_reference_type_by_exact_name |
| Parent Description on create or omission | Empty on create. Carry the saved value when Description is omitted on update | Parent CSV materialization | No | find_grants_reference_type_by_exact_name |
| Explicit Description update | Overlay the changed Description only on the requested rows with verified native headers and parent links. An identical value on the selected row is no change | Existing definition with a supported explicit Description | No | find_grants_reference_type_by_exact_name |
| To Date on create | Open when omitted | Verified absent Name with creation allowed | No | |
| To Date on update | Saved To Date when omitted. Requested date or empty when explicitly supplied for a set or clear | Existing definition | No | find_grants_reference_type_by_exact_name |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRT.VALUES | decision | 50 | apply_default | complete->GRT.RESULT;issues->GRT.ISSUES | GRT.DESIGN | stop | Carry saved values and preserve explicit field presence. Derive the requested Description and preserve unrequested saved translation values. Compare resulting dates including the preserved From Date. Report missing create fields and reversed date ranges |
