# Mapping Rule Reference Lookups

All network requests use the selected core REST client. The task workflow's
reference-refresh step selects scripts/refresh_references.py; Task Hook evaluates
the captured snapshot locally and never refreshes, exports or submits recursively.
Run scripts/preflight_candidate.py on the exact candidate ZIP, baseline and
snapshot during Task Hook preapproval validation. For forward Create and Update,
pass `--blueprint` and `--require-governed-forward`. This enforces lookup checks
for developer-supplied packages as well as workbook-derived packages. The core
retains and binds that result to its immutable artifact; after approval, follow
the core integrity-only submission check rather than refreshing or revalidating.

## Live Lookups

Use the scoped resolver for governed Create and forward Update. A dated code
that needs unverified database date context is excluded from source choices.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_mapping_source_type | Generate workbook and preflight | One exact chosen LookupType | GET genericLookups with LookupTypeFinder | ViewApplicationId, LookupType, Meaning, ModuleId, REST visibility | Resolve the exact type in both supported view contexts and require one Expenses owner | Selected source type and meaning | Stop on unavailable or ambiguous scope |
| resolve_mapping_source_code | Generate dependent dropdowns and preflight | Exact selected LookupType and LookupCode | GET lookupCodes with lookupsDFF expansion, genericLookupsLOV with LookupTypeAllRowsFinder | ViewApplicationId, LookupType, SetId, LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Verify set identity and complete membership in both reads. Admit unique enabled codes with open date bounds | Source code and meaning | Stop on incomplete coverage or a requested code with unverified date eligibility |
| resolve_mapping_card_type | Check every mapped target and every transmitted default | LookupType EXM_CARD_EXPENSE_TYPE and exact code | GET genericLookups, lookupCodes and genericLookupsLOV | LookupCode, identity, EnabledFlag, effective dates, active and all-rows membership | Use enabled rows for mappings and the active finder membership for defaults, including unchanged defaults | DefaultLookupCode or ToLookupCode | Stop when coverage or eligibility cannot be verified |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_mapping_baseline | Before operation classification | Fresh completed exact-task FSM export for selected environment | Match header by source type and name; detect case-insensitive name collisions. Match child by parent coordinates and source code; verify redundant child identity agrees | Existing state and Create/Edit classification | Stop ambiguity or malformed baseline; never use incomplete export to prove absence |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Snapshot | Require complete collection, exact environment, exact baseline hash, offset-aware capture time no older than 24 hours, valid effective dates and unique codes. Refresh again before preparing a candidate from a returned workbook |
| Dynamic options | Generate choices from the current environment on every template request. Include the verified source type and its dependent mapping code list. Display meanings on the reference tabs and accept exact codes in input cells |
| Import authority | The source-type EO list validates EXM_LOOKUP_TYPES. Source-code validation checks enabled/effective EXM_LOOKUP_VALUES. Card-type validators reference EXM_CARD_EXPENSE_TYPE. The importer resolves application short names and internal IDs; no direct service write is exposed |
| Availability failure | Record auth/authz, transport/environment or response-contract failure separately. Do not label unavailable as no match, substitute stale options, or retry a write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMR.LOOKUPS | step | 20 | reference_lookup | resolved->CMR.DEPENDENCIES;issues->CMR.ISSUES | CMR.INPUT | stop | Evaluate complete captured lookup evidence before preview |
