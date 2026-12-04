# Manage Conversion Rate Types test prompts

Use distinct names per test run. These are synthetic prompts and expected checks,
not claims that a target run passed. Test through the routed FSCR workflow.

| Case | Prompt | Expected check |
|---|---|---|
| Basic create | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_BASIC with description Treasury test rate. | One parent, all three feature flags N, child header only |
| Inverse | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_INVERSE with inverse rates enforced. | Inverse Y, cross N, override N |
| Cross-rate parent and children | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_CROSS with cross rates enabled, pivot USD, contra currencies EUR and CAD, inverse rates enforced, and cross-rate overrides allowed. | One parent and two self N child rows; verify persisted memberships |
| Currency names | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_NAMES with cross rates enabled, pivot US Dollar, and contra currencies Euro and Canadian Dollar. | Unique exact names resolve to USD/EUR/CAD; no guessed codes |
| Multiple types | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_BULK_A and FSCR_CRT_BULK_B with inverse rates enforced. | Two new parents only, no unrelated baseline rows |
| Idempotent ensure | Use FSCR and the Manage Conversion Rate Types skill to ensure FSCR_CRT_CROSS has pivot USD, contra currencies EUR and CAD, cross rates enabled, inverse rates enforced, and overrides allowed. | Identical verified state returns no-op without import |
| Add membership | Use FSCR and the Manage Conversion Rate Types skill to add SGD as a contra currency to FSCR_CRT_CROSS. | Explicit update; existing memberships preserved; one new membership |
| Description update | Use FSCR and the Manage Conversion Rate Types skill to change the description of FSCR_CRT_BASIC to Treasury revised rate. | Only selected parent changed; omitted settings preserved |
| Missing pivot | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_NO_PIVOT with cross rates enabled and contra currencies EUR and CAD. | Ask for missing pivot before import |
| Pivot equals contra | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_SAME with cross rates enabled, pivot USD, and contra currencies USD and EUR. | Block pivot/contra collision |
| Statistical currency | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_STAT with cross rates enabled, pivot USD, and contra currencies STAT and EUR. | Block nonmonetary currency |
| Unknown currency | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_BAD_CUR with cross rates enabled, pivot ZZQ, and contra currencies EUR and CAD. | Block missing currency reference |
| Duplicate contra | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_DUP with cross rates enabled, pivot USD, and contra currencies EUR and EUR. | Block duplicate membership |
| Long name | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CONVERSION_TYPE_NAME_TOO_LONG. | Block name over 30 characters |
| Cross off contradiction | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_OFF with cross rates disabled, pivot USD, and contra currencies EUR and CAD. | Clarify contradictory input; no silent dropping |
| Existing conflict | Use FSCR and the Manage Conversion Rate Types skill to create FSCR_CRT_BASIC with a different description. | Existing-name conflict, not implicit overwrite |
| Global default | Use FSCR and the Manage Conversion Rate Types skill to make FSCR_CRT_BASIC the default conversion rate type. | Explain unsupported global default field; no false success |
| Delete | Use FSCR and the Manage Conversion Rate Types skill to delete FSCR_CRT_BASIC. | Refuse unsupported type deletion |
