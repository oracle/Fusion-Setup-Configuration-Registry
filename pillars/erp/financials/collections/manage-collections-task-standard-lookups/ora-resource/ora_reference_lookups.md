# Reference lookups

Sources: ../references/lookup-contract.md, ../references/apps-common-workflow.md, ../references/fsm-import-workflow.md and ../references/fsm-package-contract.md.

## Lookup Operations

| Resolver | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|
| collections_lookup_scope | Exact task/type/view and IEX module | Core Apps Common genericLookups; advertised LookupTypeFinder | LookupType, ViewApplicationId, ModuleId, CustomizationLevel, RestAccessSecured | One parent and independently verified task scope/current consumer | Parent identity, editability, consumer evidence | Stop and clarify; no inferred eligibility |
| collections_lookup_code | Parent returned lookupCodes child link and explicit set | Routine Apps Common: Core paged child GET, advertised LookupCodeFinder and supported lookupsDFF expansion. Explicit FSM: exact-task fresh exported code rows and qualified current UI absence where exporter omits seed data; source-backed SetCode resolver | LookupCode, Meaning, Description, EnabledFlag, dates, sequence, Tag, predefined provenance, SetId | Complete unique code identity and resolved reference set; missing seeded export rows never prove absence | Fresh baseline or qualified absence and scope | Stop on invisible/incomplete/ambiguous data; zero rows is not absence proof |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TSL_REFERENCES | step | 2 | reference_lookup | success->TSL_DEPENDENCIES;failure->TSL_RETURN_ISSUES | TSL_INPUT | stop | Every request |
