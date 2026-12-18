# Assistance Listing Number Design Rules

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Exact-key reconciliation | Recognize a verified absent or existing Number and evaluate any explicit create-only or update-only restriction |
| 2 | Saved-value preservation | Compare the proposed package with the requested resulting parent and translation values |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Native listing reconciliation | Required | find_aln_exact_number | Identity is unresolved, or the exact match conflicts with an explicitly requested create-only or update-only restriction | Use native FSM reconciliation for ordinary configuration, including identical values. Keep any explicit restriction in the workflow request | User resolves only the explicit business conflict |
| New listing | Required | find_aln_exact_number | The request permits creation for a verified absent Number, but the requested Program Title is missing | Ask for the title used in the supported create package | User supplies the title |
| Existing listing update | Required | find_aln_exact_number | The full package would change an unrequested field, Number, date, or language value | Preserve verified existing values. Use the explicit Published Date clear contract where requested | Correct the source and revalidate |
| Native translation on Create | Blocking | resolve_create_languages | A verified new parent's native translation shape or required source selection is unqualified | Check the final archive against the qualified Create plan | No |
| Native translation on Update | Blocking | find_aln_exact_number | A key, translated name, Language or SourceLang changes, a saved row or native mapping is invalid, the payload conflicts with a known operation effect, or the final archive differs from the requested plan | Apply the Native Translation Handling contract to the exact saved rows and the final archive before approval | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_aln_exact_number | Before reconciling or comparing a requested change | Complete exact-key outcome, saved parent fields and language/source linkage | ora_reference_lookups.md |
| resolve_create_languages | Create when qualifying generated translations or resolving a native source code | Retained target catalog and source selection when applicable | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ALN.DESIGN | decision | 50 | design_enforcement | valid->ALN.HANDOFF;issues->ALN.ISSUES | ALN.PRESENCE | stop | Enforce exact-key restrictions and compare the requested plan and full archive with the saved baseline. |
