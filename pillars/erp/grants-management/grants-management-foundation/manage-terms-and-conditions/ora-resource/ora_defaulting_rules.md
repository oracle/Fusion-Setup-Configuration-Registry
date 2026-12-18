# Terms and Conditions Resulting Values

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| From Date on creation | Use the explicitly supplied valid date | New term | No | |
| From Date on match | Carry forward the saved value when omitted. Use an explicitly supplied nonblank From Date for a date-only update when the resulting range is valid | Exact matched term | No | mtc_saved_rows |
| Description on creation | Use supplied text or an empty optional value when omitted | New category or term | No | |
| Omitted fields on matched rows | Saved value from complete native baseline | Full matched category or term row | No | mtc_saved_rows |
| Description on match | Overlay supplied text or an explicit clear on the requested rows using the verified native member and parent mapping. Carry the saved value when omitted | Exact matched category or term | No | mtc_saved_rows |
| To Date | Preserve saved value when omitted. Use supplied date or an explicit clear | Matched term | No | mtc_saved_rows |
| Initial language rows | Use the qualified header-only create strategy or a qualified source row for each new parent. Read back language, source link and text | New category or term creation | No | resolve_create_languages |

Record the supplied date for each new term in the plan before archive
preparation. Compare the complete resulting dates, including carried-forward
values. Keep keys and saved linkage unchanged. Native FSM owns identical replay.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTC.VALUES | decision | 50 | apply_default | complete->MTC.RESULT;issues->MTC.ISSUES | MTC.DESIGN | stop | Require a supplied From Date for new terms. Overlay requested Description text or explicit clear and preserve omitted values. Validate final dates and compare the complete rows and preserved translations with the plan |
