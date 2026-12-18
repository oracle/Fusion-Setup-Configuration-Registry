# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Application | Resolve the owning subledger application to authoritative ApplicationId. |
| 2 | Existing identity | Query the mapping set by ApplicationId plus name or code before update or duplicate-sensitive create. |
| 3 | Output target | Resolve the applicable COA, segment, or value set. |
| 4 | Input sources | Resolve each ordered source through the application-scoped Setup Sources REST resource. |
| 5 | Verify parent archive | Wait for the header, inputs, and flavors load to succeed before preparing the mapping values archive. |
| 6 | Persisted Flavor keys | Resolve the saved Mapping Set and each required Flavor before preparing a standalone Value POST. |
| 7 | Coverage and compatibility | Verify compatible consuming account rule. Require a no-match policy only for wildcard, default, priority, or broad effective-dated coverage. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| subledger_application | Owning subledger application | Yes | Create or update | Lookup | Live Fusion | find_subledger_application | ApplicationId determines ownership | Provide application name or short name | ApplicationId, ApplicationName, ApplicationShortName |
| mapping_set_identity | Existing mapping set | Yes | Update, create duplicate check, or test cleanup DELETE | Lookup | Live Fusion | find_mapping_set | Resolve the exact application-scoped identity | For cleanup verify the saved ID and current-run receipt. | MappingSetId, MappingSetCode, Name, ApplicationId |
| mapping_sets_data_loader_object | Registered Mapping Sets Data Loader object | Yes | Before REST-based Data Loader artifact preparation | Verify | Live Fusion dataLoaderBusinessObjects registry | find_mapping_set_data_loader_object | accountingSetupMappingSets is the exact registered REST-capable Data Loader discriminator for Subledger Accounting Mapping Sets | Use the exact discriminator; do not substitute a display name or a direct REST payload | BusinessObjectId, BusObjTopDiscriminator, UIName, ProductAreaCode, live metadata evidence |
| output_target | COA, segment, or value set | Yes | Before rows or rule assignment | Verify | Live Fusion and approved metadata/export | find_chart_of_accounts | Output must be valid in its exact domain; select the segment or value-set resolver by output type | Provide output type and exact target key | COA and, when applicable, segment or ValueSet identity |
| account_combination_output | Account combination output value | Yes | Creating or changing an Account Combination value or validating its Flavor | Verify | Live Fusion accountCombinationsLOV | resolve_account_combination_ccid | An Account Combination mapping row needs an exact eligible CCID, not a display value alone | Provide the concatenated combination and intended accounting date | ValueCodeCombinationId, returned tuple, and eligibility evidence |
| input_source_validation | Mapping-set input source | Yes | Source validation | Verify | Live Fusion Setup Sources REST resource | resolve_mapping_set_input_source | Source must belong to the requested application and provide every required technical field in the Mapping Sets input schema; only a missing SourceTypeCode defaults to S and optional SourceOriginCode is omitted | Provide source application plus source code or name; add source type only when necessary to make the candidate exact | Source application, code, name, type from REST or default S, optional origin when returned, lookup type, value set, segment, table, and column details |
| segment_input_context | Segment input transaction context | Conditional | A mapping value uses a segment-backed source | Verify | Live Fusion COA and value-set metadata | resolve_segment_value_set | Segment members are scoped to the transaction chart. The Value registration supports TransactionCOAId for inputs that store a code combination ID. | Provide the transaction COA and the intended segment when the source label is generic. | Verified segment, assigned value set, member, and transaction COA number when applicable |
| persisted_mapping_set_identity | Persisted Mapping Set identity | Yes | A registered child reference requires a persisted Mapping Set key | Lookup | Live Fusion accountingSetupMappingSets | find_mapping_set | Child must reference the exact parent required by the registration | Verify the parent and reconcile its creation if it was loaded separately | Fusion-generated MappingSetId, MappingSetCode, ApplicationId |
| persisted_flavor_identity | Persisted Flavor identity | Yes | Standalone Value POST or default-only PATCH | Lookup | Returned Mapping Set child link in live Fusion | resolve_mapping_set_flavor_id | Value POST and default PATCH require the exact saved Flavor. | Verify the parent load succeeded and resolve the affected Flavor keys. | MappingSetId, MappingSetFlavorId, MappingSetCode, StripeId |
| affected_saved_values | Saved mapping values | Yes | Add or change shared inputs or Flavor definitions on a saved Mapping Set | Verify | Saved Flavor and Value collections | find_mapping_set_saved_values | Saved values lock their input and Flavor definitions. | Verify the affected scope before preview. | Verified presence or complete absence |
| no_match_policy | Mapping-set coverage strategy | Conditional | Wildcard, default, priority, or broad effective-dated coverage | Verify | Accounting policy owner | | Broad coverage needs deliberate unmatched-input behavior; a direct literal-to-output mapping does not | Approve mapping, default, priority, exception, or upstream prevention strategy when broad coverage is used | Approved policy and test evidence when applicable |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required identity or design evidence is exact and valid | Yes for read-only lookup; no mutation is authorized here |
| Blocked | A required identity, source domain, policy, or import contract is missing | No |
| Direction required | Existing mapping set is found and operation is not explicitly UPDATE | No |
| Ambiguous | Lookup returns multiple candidates | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MS.DEPENDENCIES | decision | 30 | resolve_dependency | ready->MS.DEFAULTS;blocked->MS.HANDLE_ERROR | MS.REFERENCES | stop | After REST reference resolution and before defaulting |
