# Grants Reference Type Design Rules

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Ordinary configuration | Blocking | find_grants_reference_type_by_exact_name | The task cannot reliably classify the supplied exact Name | Derive a native create from verified absence, a change from differing supported values, or an already matching result from equal saved values | No |
| Explicit create-only or update-only restriction | Blocking | find_grants_reference_type_by_exact_name | Create-only matches a saved definition, or update-only finds a confirmed absence | Resolve the restriction with the requester. For update-only, stop before asking for any creation-only data | No |
| Existing Name update | Blocking | find_grants_reference_type_by_exact_name | Requested From Date differs from the saved date, or the request changes fields outside Description and To Date | Preserve the saved Name and From Date | No |
| Description operation | Blocking | find_grants_reference_type_by_exact_name | A nonblank Description is requested on create, a Description clear is requested on update, or the request changes a translated Name, Language or SourceLang | Use an explicit nonblank Description for the requested saved parent or language row under the verified native member and parent mapping. Return GRT.UNSUPPORTED_CHANGE for unsupported Description or translation operations | No |
| Description update preservation | Blocking | find_grants_reference_type_by_exact_name | A supplied row changes unrequested translated text or source links, or the plan conflicts with a known operation effect | Stop under GRT.PACKAGE_MISMATCH for unplanned changes. Verify preservation on fresh readback | No |
| Resulting effective dates | Blocking | find_grants_reference_type_by_exact_name | Resulting To Date precedes the resulting From Date | Use a To Date on or after From Date or request an explicit clear. Equal dates are valid | No |
| Package and intent agree | Blocking | verify_grants_reference_native_package | The native rows, headers or values differ from the plan, including any unplanned translation row | Return GRT.PACKAGE_MISMATCH before immutable archive approval | No |
| Native translation on Create | Blocking | resolve_create_languages | A verified new parent's native translation shape or required source selection is unqualified | Check the final archive against the qualified Create plan | No |
| Native translation on Update | Blocking | find_grants_reference_type_by_exact_name | A key, translated name, Language or SourceLang changes, a saved row or native mapping is invalid, the payload conflicts with a known operation effect, or the final archive differs from the requested plan | Apply the Native Translation Handling contract to the exact saved rows and the final archive before approval | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_create_languages | Create when qualifying generated translations or resolving a native source code | Retained target catalog and source selection when applicable | ora_reference_lookups.md |
| find_grants_reference_type_by_exact_name | Configuration reconciliation | Completed baseline identity, saved parent fields and linked translation rows from GRT.BASELINE | ora_reference_lookups.md |
| verify_grants_reference_native_package | Before using a native baseline or checking a prepared package | Owner-verified task, environment, scope and member contract from GRT.BASELINE | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRT.DESIGN | decision | 40 | design_enforcement | valid->GRT.VALUES;issues->GRT.ISSUES | GRT.DEPENDENCIES | stop | Apply explicit existence restrictions before create-only field requiredness. Check Description scope and the native translation contract. Hold unsupported changes and unresolved identity. For inspection, retain verified observations |
