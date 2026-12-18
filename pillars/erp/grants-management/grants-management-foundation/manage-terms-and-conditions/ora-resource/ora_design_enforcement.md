# Terms and Conditions Design Rules

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New category and term | Blocking | mtc_saved_rows | Exact absence of the intended new identities cannot be confirmed, or the proposed creation is outside the verified category-and-term package | Use validated category and term data together. Resolve uncertainty before preparation | No |
| Explicit create-only or update-only | Blocking | mtc_saved_rows | Create-only finds a match or update-only finds confirmed absence | Return the conflicting identity and restriction for resolution | No |
| Existing term match | Blocking | mtc_saved_rows | The request changes a name, proposes an unqualified date or other field change, or creates an invalid resulting date range | Preserve all omitted values and apply only the qualified change to the exact matched key | No |
| Matched From Date update | Blocking | mtc_saved_rows | The term identity is unverified, the supplied From Date is blank, or the resulting range is invalid | Use the requested From Date on the full matched term row. Preserve its Description and any omitted To Date for a date-only change | No |
| Ordinary Description-only request | Blocking | mtc_saved_rows | A matched payload differs from the requested values or changes a field outside the plan | Start from the exact saved row. Overlay only the requested Description or explicit clear | No |
| Full-header native package | Blocking | mtc_native_package | The package differs from the plan, omits any required member or header, or includes an unplanned language row | Retain full headers. Include only rows required by the native translation plan | No |
| Native translation on Create | Blocking | resolve_create_languages | A verified new parent's native translation shape or required source selection is unqualified | Check the final archive against the qualified Create plan | No |
| Native translation on Update | Blocking | mtc_saved_rows | A key, translated name, Language or SourceLang changes, a saved row or native mapping is invalid, the payload conflicts with a known operation effect, or the final archive differs from the requested plan | Apply the Native Translation Handling contract to the exact saved rows and the final archive before approval | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_create_languages | Create when qualifying generated translations or resolving a native source code | Retained target catalog and source selection when applicable | ora_reference_lookups.md |
| mtc_saved_rows | Before classifying setup identities or checking linkage | Completed baseline, exact keys, saved term and language values | ora_reference_lookups.md |
| mtc_native_package | Before exact-archive approval | Verified template, immutable package and task plan | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTC.DESIGN | decision | 40 | design_enforcement | valid->MTC.VALUES;issues->MTC.ISSUES | MTC.DEPENDENCIES | stop | Compare the complete resulting parent with the exact saved definition and retain omitted values. Enforce the native translation contract. Hold invalid mappings, key changes and conflicts with the requested plan |
