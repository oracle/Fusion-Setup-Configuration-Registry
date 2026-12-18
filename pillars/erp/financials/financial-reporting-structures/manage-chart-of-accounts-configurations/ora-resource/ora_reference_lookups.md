# Segment value security reference lookups

Authority: the developer named the target FSM policies/assignments CSVs and
supplied static maps as local sources. Live contracts are supported by the
[source evidence](../references/source-evidence.md). REST lookups use GET through core.fusion-api.rest-api-client. Optional
CoA/hierarchy checks consume verified metadata supplied by the selected runbook;
this task graph has no database executor.
Lookup steps do not grant access.

Authoring source: FSCR-Segment-Value-Security-Assignment.xlsx,
Lookups and evidence, rows 7–24; Static mappings, rows 6–19 and 29–33;
Inputs and CSV, rows 23 and 25. Only the policy and assignment FSM CSVs are
local CSV authorities for assignment intake. No supplied database export is used.
New policy creation additionally requires verified metadata evidence where applicable.
Assignment and policy creation have separate nodes. Policy creation consumes
the new value-set, value, operator, context and hierarchy contracts below.
Neither lookup path provisions a user or role.

The developer's subsequent assignment-scope instruction supersedes the workbook's
policy-derived role and membership checks: resolve the supplied role through
rolesLOV only. Policy existence and dates are checked separately. Do not compare
the resolved role with policy CSV role values or query user-role membership.

## Task Nodes

Each node executes only its named resolver. If that resolver's Runs When is
false, record not_applicable and follow the declared transition without a GET or SELECT.
That completed applicability check satisfies the next node's prerequisite.
No other resolver in this file is implicitly executed by loading the file.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Rule Selection |
|---|---|---|---|---|---|---|---|---|
| SVSA.POLICY | step | 20 | reference_lookup | passed->SVSA.STATIC;failed->SVSA.ERROR | SVSA.INPUT | stop | Each row; only resolve_assignment_policy | resolve_assignment_policy |
| SVSA.STATIC | step | 30 | reference_lookup | passed->SVSA.DEFAULTS;failed->SVSA.ERROR | SVSA.POLICY | stop | Each row; only resolve_assignment_codes | resolve_assignment_codes |
| SVSA.ROLE | step | 50 | reference_lookup | passed->SVSA.USER;failed->SVSA.ERROR | SVSA.DEFAULTS | stop | Each row; only resolve_svs_role | resolve_svs_role |
| SVSA.USER | step | 60 | reference_lookup | passed->SVSA.BU;failed->SVSA.ERROR | SVSA.ROLE | stop | Each row; only resolve_assignment_user | resolve_assignment_user |
| SVSA.BU | step | 80 | reference_lookup | passed->SVSA.DAS;not_applicable->SVSA.DAS;failed->SVSA.ERROR | SVSA.USER | stop | Each row; evaluate resolve_business_unit applicability | resolve_business_unit |
| SVSA.DAS | step | 90 | reference_lookup | passed->SVSA.BOOK;not_applicable->SVSA.BOOK;failed->SVSA.ERROR | SVSA.BU | stop | Each row; evaluate resolve_data_access_set applicability | resolve_data_access_set |
| SVSA.BOOK | step | 100 | reference_lookup | passed->SVSA.INTERCO;not_applicable->SVSA.INTERCO;failed->SVSA.ERROR | SVSA.DAS | stop | Each row; evaluate resolve_asset_book applicability | resolve_asset_book |
| SVSA.INTERCO | step | 110 | reference_lookup | passed->SVSA.EXISTING;not_applicable->SVSA.EXISTING;failed->SVSA.ERROR | SVSA.BOOK | stop | Each row; evaluate resolve_intercompany_organization applicability | resolve_intercompany_organization |
| SVSA.EXISTING | step | 120 | reference_lookup | passed->SVSA.DESIGN;failed->SVSA.ERROR | SVSA.INTERCO | stop | Each row; only find_existing_assignment | find_existing_assignment |
| SVSP.OPERATOR | step | 210 | reference_lookup | passed->SVSP.CONTEXT;failed->SVSA.ERROR | SVSP.INPUT | stop | Policy creation; only resolve_policy_operator | resolve_policy_operator |
| SVSP.VALUESET | step | 230 | reference_lookup | passed->SVSP.ROLE;failed->SVSA.ERROR | SVSP.CONTEXT | stop | Policy creation; only resolve_policy_value_set | resolve_policy_value_set |
| SVSP.ROLE | step | 240 | reference_lookup | passed->SVSP.VALUE;failed->SVSA.ERROR | SVSP.VALUESET | stop | Policy creation; only resolve_svs_role | resolve_svs_role |
| SVSP.VALUE | step | 250 | reference_lookup | passed->SVSP.TREE;not_applicable->SVSP.TREE;failed->SVSA.ERROR | SVSP.ROLE | stop | Policy creation; evaluate resolve_policy_operand applicability | resolve_policy_operand |
| SVSP.EXISTING | step | 270 | reference_lookup | passed->SVSP.DEFAULTS;failed->SVSA.ERROR | SVSP.TREE | stop | Policy creation; only find_existing_policy_definition | find_existing_policy_definition |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_assignment_policy | Every row after input validation | Fresh target ORA_SEG_VAL_SECURITY_POLICIES.csv; requested ValueSetCode and PolicyName | Exact value-set/policy match. Exclude ConditionFilterEnabledFlag=Y. Group matching condition rows; require consistent policy dates. Blank StatusCode or GrantGuid does not block assignment import; retain observed grant state separately. An explicit StatusCode=ERROR remains a processing-error blocker. Preserve case and Unicode from source. Role values are not selection criteria, outputs or ambiguity checks for this resolver. | PolicyName, ValueSetCode, PolicyStartDate, PolicyEndDate | Zero: missing policy in this value set. Explicit ERROR: report policy processing failure for diagnosis; do not reimport the policy. Blank grant/status alone: continue assignment validation without waiting for synchronization. Conflicting dates: unresolved policy effectivity. Multiple rows are allowed when these required facts agree. Do not create or alter a policy. |
| resolve_assignment_codes | Every row | The three static tables in this file and the requested business function, security context and access level | Accept exact display values or listed codes after surrounding whitespace removal. Conflicting aliases fail. Explicit All security context values remains that display text. | QualifierCode, SecurityContext, AccessCode; explicit all-values SecContextValue | Reject unknown or ambiguous values. No fuzzy match or implicit All default. |
| find_existing_assignment | After canonical values and defaults are available | Fresh target ORA_SEG_VAL_SECURITY_ASSIGNMENT.csv plus other normalized request rows | Compare UserName, PolicyName, ValueSetCode, RoleCommonName, SecurityContext, SecContextValue, AccessCode and normalized StartDate. Compare QualifierCode and EndDate as non-key state. Return candidate overlapping rows for the same user/policy and intersecting context to design enforcement. | assignment_state = new, exact_existing or conflict; collision evidence and overlap candidates | A valid target header-only CSV has zero existing rows. No key match: new. One identical state: exact_existing. Conflicting non-key values or duplicate baseline keys: conflict. Same requested row repeated: one logical request, report duplicates. Missing/unreadable baseline is not an empty result. No overwrite. |
| resolve_policy_operator | Policy creation after input shape checks | The Operator Map below, taken from the supplied Rules worksheet LOV | Exact display label or listed code after trimming surrounding whitespace; reject conflicting aliases. Then check Policy operand shape in ora_input_validation.md for that resolved operator | ConditionOperatorCode | Unknown or conflicting operator blocks; do not infer an operator from populated operands |
| find_existing_policy_definition | All proposed condition rows for one new policy have canonical identities | Fresh target ORA_SEG_VAL_SECURITY_POLICIES.csv and all proposed condition rows | Group by exact ValueSetCode + PolicyName. Compare the complete set of condition tuples and common role, description, start/end dates. Use case-folded policy-name comparison only to detect case-only collisions, never to rename a target row. ConditionFilterEnabledFlag=Y rows are outside the base contract. | policy_state=new, exact_existing or conflict; observed grant/status state | No group: new. Collapse identical requested condition tuples to one logical row and report the duplicates. Complete identical group: exact_existing. A subset, extra condition, different role/date/description, case-only collision or filter-enabled group: conflict. Never append conditions to an existing policy or overwrite it in this create-only action |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_svs_role | Every row with RoleName or explicit RoleCommonName input | Immutable supplied RoleName and/or RoleCommonName; never the policy CSV role | GET /hcmRestApi/resources/11.13.18.05/rolesLOV; q=RoleName='<RoleName>' when supplied, otherwise q=RoleCode='<RoleCommonName>' | RoleId,RoleName,RoleCode,ActiveFlag | Retain exact supplied RoleName matches in the selected locale with ActiveFlag=true and a nonempty RoleCode. For code-only input, require exact RoleCode. When both inputs are supplied, require both on the same REST record. Deduplicate identical identities and require one distinct active role after filtering. | RoleCommonName=returned RoleCode; canonical RoleName; RoleId in memory for identity deduplication | No active exact match: unresolved/inactive role. Multiple active identities: require an explicit RoleCommonName to disambiguate. Supplied name/code mismatch: block. Do not use the policy role to choose, overwrite or reject a REST-valid role. An unavailable special role has no fallback. |
| resolve_assignment_user | Assignment role resolved | Requested UserName | GET /hcmRestApi/resources/11.13.18.05/userAccounts; q=Username='<UserName>' | Username,GUID,UserId,SuspendedFlag | One exact Username with SuspendedFlag=false | Canonical UserName | No visible account: missing or inaccessible user. Multiple identities or suspended user: block. |
| resolve_business_unit | SecurityContext=ORA_BU_ID and value is not All security context values | SecContextValue | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV; q=BusinessUnitName='<SecContextValue>' | BusinessUnitId,BusinessUnitName,ActiveFlag | One distinct exact-name BusinessUnitId with ActiveFlag=true | SecContextValue=BusinessUnitName; resolved_context=true | Missing, inactive or multiple distinct objects: block. |
| resolve_data_access_set | SecurityContext=ORA_ACCESS_SET_ID and value is not All security context values | SecContextValue | GET /fscmRestApi/resources/11.13.18.05/dataAccessSetsLOV; q=Name='<SecContextValue>' | AccessSetId,Name,ChartOfAccountsId | One distinct exact-name AccessSetId | SecContextValue=Name; resolved_context=true | No visible match or multiple distinct IDs: block. An object match does not prove user data access. |
| resolve_asset_book | SecurityContext=ORA_BOOK_CONTROL_ID and value is not All security context values | SecContextValue and requested StartDate | GET /fscmRestApi/resources/11.13.18.05/fixedAssetBooksLOV; q=BookTypeCode='<SecContextValue>' | BookTypeCode,DateIneffective | One exact BookTypeCode; DateIneffective is empty or later than assignment StartDate | SecContextValue=BookTypeCode; resolved_context=true | Missing, ineffective or ambiguous: block. The ledger Name is not the book key. |
| resolve_intercompany_organization | SecurityContext=ORA_INTERCO_ORG_ID and value is not All security context values | SecContextValue | GET /fscmRestApi/resources/11.13.18.05/intercompanyOrganizationsLOV; q=IntercoOrgName='<SecContextValue>' | IntercoOrgId,IntercoOrgName,EnabledFlag | One distinct exact-name IntercoOrgId with EnabledFlag=true | SecContextValue=IntercoOrgName; resolved_context=true | Missing, disabled or multiple distinct IDs: block. |
| resolve_policy_value_set | Every policy creation after optional CoA context resolution | Requested or context-resolved ValueSetCode | GET /fscmRestApi/resources/11.13.18.05/valueSets; q=ValueSetCode='<ValueSetCode>' | ValueSetCode,ValidationType,ValueDataType,SecurityEnabledFlag,MaximumLength | Exactly one exact code; supported base contract is INDEP, VARCHAR2 and SecurityEnabledFlag=Y | Canonical ValueSetCode, value format and maximum length; returned item key in memory for child requests | Missing, nonsecured or unsupported type: block. Do not enable security or create a value set. Do not request ValueSetId: the tested target rejects that projection although 26D public docs list it |
| resolve_policy_operand | EQUALTO, NOTEQUALTO, IS_DESCENDENT_OF or IS_LAST_DESCENDENT_OF only | Canonical ValueSetCode and ConditionFromValue | GET /fscmRestApi/resources/11.13.18.05/valueSets/{valueSetKey}/child/values; q=Value='<ConditionFromValue>'; obtain key from the selected value-set item, encode once as a path segment | Value,EnabledFlag,StartDateActive,EndDateActive,SummaryFlag | One exact value with EnabledFlag=Y; retain effectivity and summary facts for design checks | Canonical ConditionFromValue, value dates and SummaryFlag | Missing, disabled or ambiguous: block. ALL has no operand lookup. BETWEEN, CONTAINS, STARTSWITH and ENDSWITH intentionally do not require existing exact endpoint values; they can cover values created later |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Live request | Use the shared client, selected environment and managed authentication. URL-encode parameter values and escape quoted values according to the REST filter grammar. Send REST-Framework-Version: 9, onlyData=true and limit=100. Do not persist bearer tokens or full response bodies. |
| More than one page | Follow hasMore using offset and the returned page size; keep filters and fields unchanged. Deduplicate by identity before deciding uniqueness. |
| Response lacks required fields or endpoint is unavailable | Report contract/access failure. Do not silently choose a different endpoint or turn the failure into a zero-match result. |
| All security context values | Do not call any object LOV. Preserve the explicit display meaning for the FSM adapter and leave resolved_context not applicable. |
| Static fields | Map locally. Do not query FND_LOOKUPS. |
| Same-named roles | Ignore inactive matches, then require one exact active identity. If more than one active role remains, request its code rather than choosing the first result or using a policy CSV role to select it. |
| Assignment role validation scope | Only the supplied role's existence, active status and unambiguous name/code mapping are checked. Do not add policy-role equality, one-role-per-policy or user-role membership gates. This is the requested assignment validation scope, not a guarantee that Fusion will accept every proposed combination. |
| Sample evidence | Do not use example policy names, users, context names, dates or environment values from the workbook as runtime defaults. Resolve the current row in the selected target. |
| Lookup verification coverage | Role-by-name, role-by-code, user and data-access-set query shapes were live-tested during workbook research. Policy value-set and exact/summary value query shapes were also live-tested. Other assignment context query shapes are documentation-backed. Treat an inaccessible or changed target API as a contract/access failure, not a successful validation. |

## Business Function Map

| Display value | QualifierCode |
|---|---|
| All business functions | ALL_BUSINESS_FUNCTIONS |
| Payables | AP |
| Receivables | AR |
| Assets | FA |
| Provider Intercompany | FUNICP |
| Receiver Intercompany | FUNICR |
| General Ledger | GL |

## Security Context Map

| Display value | SecurityContext |
|---|---|
| All security contexts | ALL_SECURITY_CONTEXTS |
| Business unit | ORA_BU_ID |
| Data access set | ORA_ACCESS_SET_ID |
| Asset book | ORA_BOOK_CONTROL_ID |
| Intercompany organization | ORA_INTERCO_ORG_ID |

## Access Level Map

| Display value | AccessCode |
|---|---|
| Read only | READONLY |
| Read and write | READWRITE |

## Operator Map

| Display value | ConditionOperatorCode |
|---|---|
| All values | ALL |
| Between | BETWEEN |
| Contains | CONTAINS |
| Ends with | ENDSWITH |
| Equal to | EQUALTO |
| Is descendant of | IS_DESCENDENT_OF |
| Is last descendant of | IS_LAST_DESCENDENT_OF |
| Not equal to | NOTEQUALTO |
| Starts with | STARTSWITH |

## Lookup Operations

These two conditional resolvers validate supplied metadata evidence locally.
They do not execute SQL or send a REST request.
The runbook must supply fresh evidence produced by a separately selected,
authorized SELECT-only database route bound to the same Fusion environment.
The current core action catalog provides REST and local execution only; this
skill does not install or assume a database executor. No configured upstream
route/evidence means a missing dependency. The tested SQL statements and evidence
shape are in [the metadata contract](../references/policy-metadata-lookups.md).
Nonhierarchical requests with explicit ValueSetCode and no CoA/Segment context
do not require this evidence. Never execute SQL from a local dependency node.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_policy_coa_context | CoA or Segment context supplied, or ValueSetCode omitted | ChartOfAccounts or StructureInstanceCode; SegmentName or SegmentCode; optional ValueSetCode | Local validation of supplied Q1 evidence from policy-metadata-lookups.md; no external call | StructureInstanceCode,ChartOfAccounts,SegmentCode,SegmentName,ValueSetCode | Require both CoA and Segment identifiers and one distinct exact combination for GL application 101 / GL#. Supplied value-set code must agree. Distinguish code inputs from display-name inputs; do not fuzzy-match. | ValueSetCode when missing; verified selection context | Missing identifier, verified evidence or unique match blocks. With explicit ValueSetCode and neither context field, return not_applicable without querying |
| resolve_policy_hierarchy | IS_DESCENDENT_OF or IS_LAST_DESCENDENT_OF | Canonical ValueSetCode, ConditionTreeCode, TreeVersionName, ConditionFromValue | Local validation of supplied Q2/Q3 evidence from policy-metadata-lookups.md; no external call | TreeStructureCode,TreeCode,TreeVersionName,Status,EffectiveStartDate,EffectiveEndDate; exact parent-node existence | One distinct GL_ACCT_FLEX tree/version associated with the exact value set and one matching parent value in that version. Keep internal version ID only in memory for Q3. | Canonical ConditionTreeCode and TreeVersionName; hierarchy status/effectivity and parent evidence | Missing or ambiguous tree/version/parent, missing verified evidence or wrong environment: block. Other operators return not_applicable without querying. Never fall back to the default hierarchy or newest version silently |

The current target's public REST catalog and documentation research did not
establish a complete CoA/segment-to-value-set or account-tree/version/parent
lookup. SQL contracts were SELECT-tested in the authorized research. This is a
conditional upstream dependency, not a claim of an all-REST hierarchy flow
or an implemented database executor in this task.
Tree flattening and end-user enforcement are separate readiness observations;
matching a tree does not prove those operational outcomes.
