# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| REST mapping-set identity | ApplicationId, Name, and MappingSetCode supplied or derived from Name | Block | Supply application name or short name and Mapping Set name; when code is omitted, uppercase the name and replace each space with an underscore, then resolve the application and check collisions | REST create | find_mapping_set |
| Registered mapping-set object | Exact registered discriminator accountingSetupMappingSets and its readable live metadata | Block | Resolve the registered object before preparing a Data Loader source; the Data Loader owns payload, artifact, and submission validation | REST-based Data Loader preparation | find_mapping_set_data_loader_object |
| Explicit output design | OutputType and exact account-combination, segment, or value-set target; for Account Combination or Segment, StripeId equals the resolved chart-of-accounts ID | Block | Supply the output type and its business key; resolve the COA ID and use it for StripeId | Create or change output or values | resolve_account_combination_ccid |
| Input sources | One through ten ordered source definitions with technical values from the authoritative Setup Sources REST lookup; use SourceTypeCode S only when that field is absent from the REST response | Block | Supply source application plus source code or name; resolve the source through Setup Sources REST and stop if a required source field other than SourceTypeCode cannot be mapped | Operational mapping set | resolve_mapping_set_input_source |
| Mapping rows | Positional input tuple and compatible output | Block | Resolve concrete inputs by source domain and resolve the output independently. | Mapping row | resolve_account_combination_ccid |
| Registered import structure | Current registration and generated template for the requested components | Block | Validate each archive against the registered hierarchy, required rows, supported actions, and keys | REST Data Loader preparation | find_mapping_set_data_loader_object |
| Within-archive linkage | Registered parent references resolve to the corresponding parent rows or exact existing identities | Block | Use file-scoped linkage only where the template supports it | Parent and child share an archive | |
| Persisted Mapping Set reference | Exact Mapping Set key required by the child registration | Block | Resolve by exact ApplicationId and MappingSetCode | A registered reference requires a persisted Mapping Set key | find_mapping_set |
| Persisted Flavor reference | Saved MappingSetId, MappingSetFlavorId, MappingSetCode, and StripeId for each Value row | Block | Resolve the saved Flavor and populate the second archive with its verified keys. | Standalone Value POST under the current registration | resolve_mapping_set_flavor_id |
| Saved Flavor fallback output | Explicit default output and exact saved Flavor or its verified output scope | Block | Resolve the intended Flavor before validating the output value. | Set or change the default on an existing Flavor | resolve_mapping_set_flavor_id |
| Update identity | ApplicationId plus mapping-set code or name, and explicit CREATE, UPDATE, or VALIDATE intent | Block | Resolve the existing mapping set before selecting the operation | Update or duplicate review | find_mapping_set |
| Test cleanup identity | Exact ApplicationId, MappingSetCode, saved MappingSetId, and current-run creation receipt with cleanup ownership | Block | Verify the exact saved parent and the registered root DELETE key. A test name or prefix alone cannot establish ownership. | Explicit test cleanup DELETE | find_mapping_set |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Application or mapping-set lookup returns zero or many results | Blocked | Supply a precise application or mapping-set business key | find_subledger_application |
| Target COA, segment, or value set is missing, disabled, ineffective, ambiguous, or incompatible | Blocked | Correct the target and rerun readiness | find_chart_of_accounts |
| Source is absent, ambiguous, or lacks a required Mapping Sets input field other than SourceTypeCode in the application-scoped REST response | Blocked | Correct the source application or source business key; do not select a similar row or infer a technical value | resolve_mapping_set_input_source |
| Existing mapping set has the requested code or name in the same application and context | Direction required | Explicitly select UPDATE or resolve the duplicate | find_mapping_set |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| MS-001 identity | Require ApplicationId, MappingSetCode, and Name | REST create | find_subledger_application |
| MS-002 limits | Reject MappingSetCode over 30, Name over 80, or Description over 240 characters | Create or update | |
| MS-003 and MS-004 uniqueness | Reject duplicate code or name within ApplicationId and AmbContextCode | Create or duplicate review | find_mapping_set |
| MS-005 output intent | Require explicit output type and target when creating or changing output. Use the verified saved output scope for a default-only PATCH. | Create, output change, or default-only PATCH | |
| MS-006 through MS-008 inputs | Require one through ten inputs, contiguous unique sequence, and unique source signature | Operational mapping set | resolve_mapping_set_input_source |
| MS-009 and MS-012 source domain | Verify the exact source and its declared backing. Omit SourceOriginCode when absent and optional. Apply SourceTypeCode defaulting as specified. | Input source | resolve_mapping_set_input_source |
| MS-010 input constants | Match positions to the ordered sources through NumberInputs. Require a concrete, nonblank first input. Reject values in undeclared positions. | Mapping row | |
| MS-013 and MS-014 output | Require output field and value compatible with account-combination, segment, or value-set target; for Account Combination resolve exactly one eligible CCID from the complete COA segment tuple | Mapping row | resolve_account_combination_ccid |
| Account Combination fallback | Resolve the eligible account in the Flavor's COA and use its CCID as DefaultCcid. | Explicit Account Combination default | resolve_account_combination_ccid |
| Segment fallback | Resolve the Flavor's output segment and validate the member in its assigned value set. Set DefaultConstant to the canonical segment value. | Explicit Segment default | resolve_segment_value_set |
| Value Set fallback | Validate the member in the Flavor's exact output value set. Set DefaultConstant to the canonical value. | Explicit Value Set default | find_value_set |
| MS-015 dates and enabled | Validate supplied dates and the YES_NO enabled value. Accept omitted dates for the create defaults. Serialize XlaAcctgMappingSetValue dates as YYYY-MM-DD. Preserve stored dates on PATCH when omitted. | Mapping row | |
| MS-016 and MS-017 row conflict | Reject exact duplicates and enabled effective overlapping wildcard matches | Mapping row | |
| MS-018 and MS-019 flavor | Require valid parent, unique flavor identity, and consuming-rule compatibility. For Account Combination or Segment, StripeId must equal the resolved chart-of-accounts ID. | Flavor or account-rule assignment | resolve_account_combination_ccid |
| MS-020 coverage | Require approved no-match strategy and rationale only for broad wildcards, defaults, priority rules, or broad effective-dated coverage; direct literal-to-output mappings are exempt | Design sign-off | |
| MS-021 ordinary input | For sources without domain backing, preserve literal text and leading zeros. Check numeric or date syntax only for declared N or D using the verified target format. | Concrete ordinary input | resolve_mapping_set_input_source |
| Value-set input | Check the concrete value against the exact eligible set member. Include independent context for dependent sets. | Value-set-backed input | find_value_set |
| Lookup input | Validate the concrete value and use its canonical lookup code. | Lookup-backed input | resolve_mapping_input_lookup_code |
| Segment input | Require the transaction COA and exact segment context. Verify each concrete member in its assigned value set. | Segment-backed input | resolve_segment_value_set |
| TransactionCOAId | Supply the verified transaction COA number on new XlaAcctgMappingSetValue rows with CCID-backed segment inputs. Require the registered Value field. Preserve the saved transaction COA on unrelated updates. | Mapping Value row | resolve_segment_value_set |
| MS-022 import safety | Include only registered attributes and supported action markers. Use confirmed persisted identities or registration-supported file-scoped linkage. | Any import artifact | |
| MS-023 operation safety | Distinguish CREATE, UPDATE, test cleanup DELETE, and VALIDATE. Stop before retrying a failed mutation. | Any mutation | |
| Condition constants | Reject double quote, comma, ampersand, pipe, parentheses, or apostrophe | Conditions-region constant | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MS.VALIDATE | step | 1 | validate_input | valid->MS.REFERENCES | none | stop | Always |
