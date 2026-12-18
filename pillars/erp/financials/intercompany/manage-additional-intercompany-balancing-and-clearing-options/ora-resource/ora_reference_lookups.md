# Manage Additional Intercompany Balancing and Clearing Options: reference lookups

All live reads use the enclosing routed workflow and existing core/shared clients. Paths are read contracts, not authorization. Target configuration is runtime evidence, never tracked fixture data.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_balancing_package | Preparation or import | Selected native package and enclosing task code | Local archive; shared.setup-export.task-level-export for fresh target export | XML task identity, release and status; native CSV member and headers | Exact task code FUN_MANAGE_LEDGER_BALANCING_OPTIONS and member FUN_BALANCING_INTRACOMPANY_RULE.csv; shared completed-export checks | Native package contract and schema evidence | Block; never repair identity by renaming a foreign package |
| resolve_balancing_baseline | Duplicate detection and date overlap check | Selected target and business scope | shared.setup-export.task-level-export with this task | Complete candidate rows, alternative keys and effective dates | Identify exact repeats, same-key conflicts and overlapping new intervals | Target baseline and conflict evidence | Block conflicting matches, ambiguous keys, overlapping new intervals and incomplete scope |
| resolve_balancing_references | Friendly input or missing portable identity | COA/ledger/LE names, journal/type selection and account segments | core.fusion-api.rest-api-client: GET /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV; ledgersLOV; legalEntitiesLOV; accountCombinationsLOV; valueSets; valueSets/{valueSets_Id}/child/values. Follow the [clearing lookup steps](../references/execution-guide.md#ledger-accounts-and-clearing-value) for the populated chart export, both account cells and conditional clearing value. Portable journal/type keys and segment layout use target-native exported metadata through shared.setup-export.task-level-export | COA Name, StructureInstanceCode, StructureInstanceNumber; ledger Name, LedgerId, ChartOfAccountsId, LedgerCategoryCode; LE Name, LegalEntityIdentifier, LegalEntityId; portable source/category/type keys and native segment slot mapping | Paginate complete results; exact unique match in target scope; ledger ChartOfAccountsId matches COA StructureInstanceNumber, not StructureInstanceId; all selectors agree. Verify LE membership with documented LedgerFinder. Portable key and segment mapping must be actually present in target evidence | Verified native names/portable identifiers and codes; both account mappings and the clearing value set use the selected ledger COA | Block missing/ambiguous evidence; offer native keys/account representation. No guessed REST endpoint, identifier, COA delimiter or contiguous segment mapping |

A journal REST internal name is not proof of the CSV JeSourceKey/JeCategoryKey. If target export metadata does not expose the needed portable mapping or segment layout, report that specific preparation blocker. Do not substitute an internal ID, discover by trial import, or assert the resolver executed merely because this table exists. The workflow supports native inputs when the friendly mapping lacks evidence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICBO.RESOLVE_REFERENCES | step | 10 | reference_lookup | resolved->ICBO.DERIVE_DEFAULTS;blocked->ICBO.ERROR | ICBO.VALIDATE_INPUT | stop | Every create request; applicable evidence must pass |
