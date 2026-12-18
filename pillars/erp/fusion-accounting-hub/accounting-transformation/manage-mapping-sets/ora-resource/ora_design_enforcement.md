# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | State result | Declare account combination, segment, or value-set output and exact target. |
| 2 | Resolve dependencies | Resolve application, existing identity, target, and all input-source domains. |
| 3 | Plan uploads from registration | For a new Mapping Set with values under the current Value-to-Flavor registration, default to two archives. Put the header, inputs, and flavors in the first archive. A create with zero values needs only the first archive. |
| 4 | Bind parent identities | After the first load succeeds, resolve every saved Flavor and use its verified keys to build the second archive with the Value rows. |
| 5 | Validate mapping behavior | Enforce input order, trailing wildcard rule, duplicate prevention, output compatibility, and effectiveness. |
| 6 | Confirm coverage | When wildcard, default, priority, or broad effective-dated coverage is used, approve no-match handling and retain test evidence. Direct literal-to-output mappings are exempt. |
| 7 | Bind approval to the artifact | Apply core Data Loader approval policy before each submission. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Account-combination mapping set is assigned | Error | find_chart_of_accounts | Rule type or COA association is incompatible | Align rule and COA | Yes |
| Account Combination or Segment flavor is prepared | Error | resolve_account_combination_ccid | StripeId differs from the resolved chart-of-accounts ID | Use the resolved chart-of-accounts ID as StripeId | Yes |
| Segment mapping set is assigned | Error | resolve_segment_value_set | Rule, label, or COA is incompatible | Align segment label and COA | Yes |
| Value-set mapping set is assigned | Error | find_value_set | Mapping set and consuming-rule value-set use are incompatible | Use compatible value set or segment | Yes |
| Input source is a character source without LookupType, ValueSetCode, or flexfield backing | Error | resolve_mapping_set_input_source | A mapping-row literal is sent for lookup or value-set validation | Treat the supplied value as a literal; validate only source identity, input position, and output compatibility | Yes |
| New or changed segment-backed input design | Blocking | resolve_mapping_set_input_source | More than one segment-backed source is selected, or the segment-backed source is outside input 1 | Use the sole segment-backed source at input 1. Other eligible sources may follow. Align every mapping value with that order. | Yes |
| Inputs use wildcard | Error | | Position 1 is wildcard, or a concrete value or blank follows a wildcard. | Translate explicit all-values intent to * only in declared positions 2–10. Require a contiguous wildcard suffix. Ask for a concrete first value if all values was requested there. Skip member checks for permitted wildcards. | Yes |
| Enabled effective rows overlap | Error | | More than one row can match the same input combination | Remove ambiguity or obtain approved precedence design | Yes |
| Mapping value effective dates | Error | | EffectiveStartDate is later than EffectiveEndDate after applying any defaults. | Correct the requested effective date range. | Yes |
| No-match path exists | Warning or Error | | Wildcard, default, priority, or broad effective-dated coverage is used and no mapping, default, approved priority behavior, exception, or upstream prevention is documented | Obtain owner decision and test evidence | Yes |
| Broad wildcard, default, or effective-dated change | Warning | | Rationale and reviewer approval are absent | Record rationale and approval | Yes |
| REST Data Loader upload plan | Error | | Under the current registration, a Value POST is grouped with creation of its Flavor or its saved parent key is unverified. | Save the Flavor first, then prepare the standalone Value POST. For other registrations, follow the verified hierarchy and parent-key contract. | Yes |
| Registered hierarchy | Error | | A required parent row is missing or a row uses an unregistered action | Apply the registered actions. In the current Value archive, carry the existing Mapping Set and Flavor as PATCH rows and create the new Value rows with POST. | Yes |
| Persisted Mapping Set reference | Error | find_mapping_set | The required Mapping Set key cannot be verified | Resolve the exact registered parent identity. | Yes |
| Persisted Flavor reference | Error | resolve_mapping_set_flavor_id | The required Flavor key cannot be verified | Resolve the exact registered Flavor identity. | Yes |
| Add or change input or Flavor definitions | Blocking | find_mapping_set_saved_values | A saved Value exists in the affected Flavor scope. | Block shared input additions or changes and structural changes to populated Flavors. Allow a distinct new Flavor after verifying absence and the registered create action. Default-only changes and unchanged parent carriers are outside this guard. | No |
| Set or change fallback output | Blocking | find_mapping_set_data_loader_object | Target Flavor, output member, registered action, or no-match policy is unresolved. | Set the validated default on Flavor create or PATCH the exact existing Flavor. Use only the applicable default field and required keys or carriers. A fallback needs no Value row or input tuple. After success, verify the saved default and preserve existing mapping rows. | No |
| Upload approval | Error | | The current archive lacks approval under core Data Loader policy | Apply the core Data Loader approval workflow to the current immutable archive. | Yes |
| Module-final test cleanup | Error | find_mapping_set_data_loader_object | Current-run ownership, root DELETE registration, or safe scope cannot be verified. | Submit DELETE only for the exact current-run accountingSetupMappingSets root rows through an approved Data Loader session. Keep child rows out of the cleanup artifact and honor any reference protection. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_mapping_set_data_loader_object | Before test cleanup or before setting a Flavor fallback | Registered root DELETE keys or registered Flavor action, default field, and keys, as applicable | ora_reference_lookups.md |
| find_chart_of_accounts | Account-combination output or assignment | Enabled resolved COA identity | ora_reference_lookups.md |
| resolve_account_combination_ccid | Account Combination flavor is prepared | Eligible CCID and its returned COA ID for StripeId | ora_reference_lookups.md |
| resolve_mapping_set_input_source | Input source is a character source without LookupType, ValueSetCode, or flexfield backing | Exact source identity and whether the literal-input exemption applies | ora_reference_lookups.md |
| find_mapping_set | A registered child reference requires a persisted Mapping Set key | Verified MappingSetId and business identity | ora_reference_lookups.md |
| resolve_mapping_set_flavor_id | Before building the second archive under the current registration | Saved MappingSetId, MappingSetFlavorId, MappingSetCode, and StripeId for each Flavor | ora_reference_lookups.md |
| find_mapping_set_saved_values | Before adding or changing input or Flavor definitions | Complete saved-value evidence for the affected scope | ora_reference_lookups.md |
| resolve_segment_value_set | Segment input, output, or assignment | Exact COA-scoped segment and value set, including transaction COA for segment inputs | ora_reference_lookups.md |
| find_value_set | Value-set output, input, or assignment | Exact value-set identity and effective values | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MS.DESIGN | decision | 50 | design_enforcement | passed->MS.READINESS;blocked->MS.HANDLE_ERROR | MS.DEFAULTS | stop | Before the immutable REST Data Loader artifact is accepted |
