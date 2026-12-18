# Assistance Listing Number Field Presence

## Defaulting Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resolve field intent | Distinguish a supplied value, an omitted field on create, an omitted field on update, and an explicit Published Date clear |
| 2 | Derive and compare the result | Build the resulting rows and verify the archive contains those exact values |

## Defaulting Rules

| Field | Default Type | Default Value | Applies When | Override Allowed? | Why | User Guidance | Resolver |
|---|---|---|---|---|---|---|---|
| Unrequested update fields | Retained value | Exact verified baseline value | Existing listing update | Yes, through an explicit supported change | The full native row carries resulting values | Identify intended changes. Use the baseline for unrelated values | find_aln_exact_number |
| PublishedDate | Explicit clearing | Quoted empty cell in the full header | The user explicitly requests Published Date clearing | Yes, a supplied date can replace the baseline | An empty cell cleared the saved date in the verified route | Confirm clear intent if the supplied cell is ambiguous | |
| Agency, AssistanceType, ModifiedDate and PublishedDate | Creation field presence | Quoted empty cell for an omitted optional value | Verified absent Number | Yes, use a supplied supported value | A new record has no saved values to carry forward | Keep every column in the native header | |
| Language and SourceLang | Business source language | Use the resolved source code in both columns | Creation with a qualified explicit source row | An eligible supplied source takes precedence over the sole base language | The native source row links the approved parent values to the resolved language | Prefer a qualified header-only member. On update use saved rows as preservation evidence | resolve_create_languages |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ALN.PRESENCE | decision | 40 | apply_default | complete->ALN.DESIGN;issues->ALN.ISSUES | ALN.BASELINE | stop | Derive the intended resulting parent and translation values before assembly. During final validation compare the immutable source with those values and hold an ambiguous blank. |
