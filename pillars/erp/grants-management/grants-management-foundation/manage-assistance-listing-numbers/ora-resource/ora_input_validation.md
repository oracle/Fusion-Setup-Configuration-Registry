# Assistance Listing Number Input Validation

## Input Groups

| Input Group | Required | What Is Required | If Missing | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested scope | Yes | Exact listing Numbers, intended parent fields, optional create source language and any explicit clear or operation restriction | Ask for the missing business choice and hold the affected package | Configuration | |
| Business inputs | Yes | Exact Number per listing and the intended title, optional field presence, and any language or operation restriction. Keep original row references | Ask for the missing business choice and hold the affected package | Business-input preparation | |
| Native source | Yes | Full-header FSM CSV ZIP and native metadata for this task, supplied or assembled by the invoking workflow | Prepare the source from the change plan or request the correct native package | Native-source validation and final preview | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Number | Require nonblank text up to 30 characters. Preserve punctuation, leading zeros and all characters in Cfda. Hold a blank or ambiguous identity and identify the original row | Each listing row | |
| Full native package | Check both CSV members and ASM_SETUP_CSV_METADATA.xml against the same-task native package contract. Require the exact headers and row widths | Before preview | verify_aln_native_package |
| Populated dates | Require an unambiguous valid calendar date. Serialize date-only values in YYYY/MM/DD and require that format in the native source | Each supplied populated date | |
| Invalid field presence | Hold a blank Program Title on create, an ambiguous blank on update, or an explicit clear other than the qualified Published Date clear. Preserve omissions on update | Business-input preparation and native-source validation | |
| Translation keys and fields | Require the exact parent reference, Language and SourceLang. Use one exact parent link per row. For a new listing, follow the qualified Create strategy. For an existing listing, allow an explicitly requested Program Title change via the verified native member and parent mapping and preserve Cfda, Language and SourceLang | Each translation row | |
| Repeated identities | Hold the whole batch for repeated exact listing Numbers in business input or repeated native parent and translation keys. Report every original row and the exact key. For conflicting requested values, identify the differing fields and ask which values to keep. A corrected native archive needs fresh validation | Business-input preparation and native-source validation | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ALN.INPUT | decision | 10 | validate_input | valid->ALN.CONTEXT;issues->ALN.ISSUES | none | stop | Validate business inputs before preparation. Check the full package shape and native keys once an archive exists. Collect independent findings and defer baseline-dependent checks. |
