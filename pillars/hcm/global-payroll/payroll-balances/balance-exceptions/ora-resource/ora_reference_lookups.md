# Balance Exceptions reference lookups

All lookups require the active task workflow, project/run book, configured target,
and shared OAuth REST client. This resource contains the lookup provider,
finder, matching, and response-mapping contracts extracted during development.
Development reports and temporary files are not runtime dependencies. The
existence check uses the Redwood contract below. Fresh reads on 23 October 2026
verified the public `/hcmRestApi/resources/11.13.18.05/payrollGenericLOV` route
for comparison, balance, dimension, variance type, operator, and severity on
the configured HCM_FSCR_BRONZE_2701B pod. Group, formula, and target-balance
providers were not verified by those reads. Fresh target responses must
establish current values. Creation/FSM import remains with core.data-loader.

## Lookup Context Is Not Import Scope

The LDG GET and dependent LOV/existence finders legitimately retain both the
LDG and LegislationCode. These are read-context values, not a ready-to-serialize
FSM row. For the selected LDG-specific create, carry the LDG into the parent CSV
and leave its LegislationCode cell blank. Enforce the owning
[FSM import scope gate](ora_input_validation.md#fsm-import-scope-gate) against
the prepared source and the Data Loader session's captured parent rows before
approval. Do not remove legislation from the documented lookup parameters to
work around an import-only constraint.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| check_balance_exception_exists | Check-only request or duplicate check before create | Exact BalExceptionName; verified LegislativeDataGroupId and LegislationCode | Shared REST client GET /hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery using the existence contract below | BalExceptionId; BalExceptionName; LegislativeDataGroupId; DefinedBalanceId; BalanceName; DimensionName; BalanceGroupId; BalanceGroupName; ComparisonType; ComparisonValue; VarianceType; VarianceOperator; VarianceValue; SeverityLevel | Exact case-sensitive name in the verified LDG across complete pages; positive BalExceptionId | existence_status; existing exception ID and returned configuration | Zero means not_found only after complete successful paging; multiple or incompatible matches mean blocked |
| resolve_ldg_by_exact_name | LegislativeDataGroupId is absent and an LDG name is supplied | Exact LegislativeDataGroupName | GET /hcmRestApi/resources/11.13.18.05/legislativeDataGroupsLOV; onlyData=true, limit=500, orderBy=Name | LegislativeDataGroupId, Name, LegislationCode | Exact case-sensitive Name; require one result and complete paging | LegislativeDataGroupId, LegislativeDataGroupName, LegislationCode | Stop on zero or multiple exact matches, missing ID or legislation, or incomplete paging |
| resolve_comparison_type_code | ComparisonType is supplied as a label or a code needs validation | Supplied comparison type and resolved LDG context | GET /hcmRestApi/resources/11.13.18.05/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_ComparisonTypeVVO | ResultValue2, Meaning | Exact Meaning or ResultValue2 in the drawer-specific options; initial HcmLookupValuePVO has a broader set and is not the selectable-value authority | ComparisonType code and meaning | Stop on zero or multiple matches; do not use a code found only in the broad initial lookup |
| resolve_balance_type_id | BalanceName is supplied without BalanceTypeId | LegislativeDataGroupId, LegislationCode, ComparisonType, exact BalanceName | GET /hcmRestApi/resources/11.13.18.05/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_DefinedBalancesValidBalanceVVO; AdditionalViewCriteria=findbyLdgAndLc; ParameterKeys=pLegislativeDataGroupId&#124;&#124;pLegislationCode&#124;&#124;pComparisonType; DisplayAttributes=BalanceName&#124;&#124;BalanceTypeId&#124;&#124;LegislationCode&#124;&#124;LegislativeDataGroupId | ResultValue1=BalanceName, ResultValue2=BalanceTypeId, ResultValue3=LegislationCode, ResultValue4=LegislativeDataGroupId | Bind the selected context; use SearchTerms with FilterAttributes=ResultValue1 when needed; require one exact case-sensitive name and positive ID across complete pages | BalanceTypeId, BalanceName | Stop on zero or multiple exact matches, missing ID, conflicting nonblank context, or incomplete paging |
| resolve_defined_balance_id | A balance name and dimension are supplied without DefinedBalanceId | Resolved BalanceTypeId, LegislativeDataGroupId, LegislationCode, ComparisonType, exact DimensionName | GET /hcmRestApi/resources/11.13.18.05/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_DefineBalancesValidDimensionVVO; AdditionalViewCriteria=findByBalanceTypeIdAndLdg; ParameterKeys=pLegislativeDataGroupId&#124;&#124;pLegislationCode&#124;&#124;pComparisonType&#124;&#124;pBalanceTypeId; DisplayAttributes=DefinedBalanceId&#124;&#124;DimensionName&#124;&#124;LegislativeDataGroupId&#124;&#124;BalanceDimensionId&#124;&#124;BalanceTypeId&#124;&#124;BalanceName&#124;&#124;PeriodType | ResultValue1=DefinedBalanceId, ResultValue2=DimensionName, ResultValue3=LegislativeDataGroupId, ResultValue5=BalanceTypeId | After resolve_balance_type_id, require one exact case-sensitive dimension, compatible selected balance and context, and positive ID | DefinedBalanceId, DimensionName | Stop on zero or multiple exact matches, incompatible dimension, missing ID, or incomplete paging |
| resolve_balance_group_id | A balance group name is supplied without BalanceGroupId | LegislativeDataGroupId, LegislationCode, ComparisonType, exact BalanceGroupName | GET /hcmRestApi/rest/{runtime-context}/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_BalanceGroupVVO; AdditionalViewCriteria=findbyLdgandLc; ParameterKeys=pLegislativeDataGroupId&#124;&#124;pLegislationCode&#124;&#124;pComparisonType; DisplayAttributes=BalanceGroupName&#124;&#124;BalanceGroupId&#124;&#124;LegislationCode&#124;&#124;LegislativeDataGroupId | ResultValue1=BalanceGroupName, ResultValue2=BalanceGroupId, ResultValue3=LegislationCode, ResultValue4=LegislativeDataGroupId | Require one exact case-sensitive group name, positive ID, and no conflicting nonblank context; blank context fields can occur in the captured rows | BalanceGroupId, BalanceGroupName | Stop on zero or multiple exact matches, missing ID, conflicting context, or incomplete paging |
| resolve_variance_type_code | VarianceType is supplied or needs validation | ComparisonType and optional BalanceGroupId, supplied variance type | GET /hcmRestApi/resources/11.13.18.05/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_HcmPayBalExceptionLookupVO; ParameterKeys=LookupTypeBindVar&#124;&#124;pComparisonType&#124;&#124;pBalanceGroupId; ParameterValues=PAY_BAL_EXCP_VARIANCE_TYPE&#124;&#124;<comparison code>&#124;&#124;<group ID or empty>; DisplayAttributes=LookupCode&#124;&#124;Meaning | ResultValue1=LookupCode, Meaning | Exact code or meaning in the dependency-aware result; choices vary by comparison and group | VarianceType code and meaning | Stop on zero or multiple matches; do not use the broader initial lookup as the final authority |
| resolve_variance_operator_code | VarianceOperator is supplied or needs validation | ComparisonType and supplied operator | GET /hcmRestApi/resources/11.13.18.05/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_VarianceOperatorVVO; ParameterKeys=LookupTypeBindVar&#124;&#124;pComparisonType; ParameterValues=PAY_BAL_EXCP_VAR_OPERATOR_TYPE&#124;&#124;<comparison code>; DisplayAttributes=LookupCode&#124;&#124;Meaning | ResultValue1=LookupCode, Meaning | Exact code or meaning in the comparison-specific result | VarianceOperator code and meaning | Stop on zero or multiple matches |
| resolve_severity_level_code | SeverityLevel is supplied or needs validation | Supplied level | GET /hcmRestApi/resources/11.13.18.05/payrollGenericLOV; findByWord; PayRestName=HcmLookupValuePVO; AdditionalViewCriteria=findByLookupType; ParameterKeys=LookupTypeBindVar; ParameterValues=ORA_PAY_BAL_EXCP_SEV_LEVEL; DisplayAttributes=LookupCode&#124;&#124;Meaning | ResultValue1=LookupCode, Meaning | Exact code or meaning; capture showed levels 1 through 5 | SeverityLevel code | Stop on zero or multiple matches |
| resolve_formula_id | VarianceType is F and FormulaId is absent or needs validation | LegislativeDataGroupId, LegislationCode, exact FormulaName | GET /hcmRestApi/rest/{runtime-context}/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_FormulaDPVO; AdditionalViewCriteria=findByLegislativeDataGroupIdAndLegislationCode; ParameterKeys=pLegislativeDataGroupId&#124;&#124;pLegislationCode; DisplayAttributes=FormulaName&#124;&#124;FormulaId; SearchTerms=Balance Exception; FilterAttributes=FormulaTypeName | ResultValue1=FormulaName, ResultValue2=FormulaId | Require one exact name and positive formula ID in the bound context; the HAR captured options but no formula selection | FormulaId, FormulaName | Stop on zero or multiple matches, missing ID, or incomplete paging |
| resolve_target_balance_type_id | VarianceType is B and target balance is supplied | LegislativeDataGroupId, LegislationCode, ComparisonType, source DefinedBalanceId, exact TargetBalanceName | Configured only: GET /hcmRestApi/rest/{runtime-context}/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_TargetBalanceVVO; AdditionalViewCriteria=findByLcAndLdg; ParameterKeys=pLegislativeDataGroupId&#124;&#124;pLegislationCode&#124;&#124;pComparisonType&#124;&#124;pDefinedBalanceId; DisplayAttributes=BalanceName&#124;&#124;BalanceTypeId&#124;&#124;LegislationCode&#124;&#124;LegislativeDataGroupId | Configured ResultValue1=BalanceName, ResultValue2=BalanceTypeId; live response not captured | Configured contract only: stop until a workflow-approved live response confirms provider, fields, context, and one exact case-sensitive name with a positive ID | TargetBalanceTypeId, TargetBalanceName | Stop until the configured-only contract is verified; then stop on zero or multiple matches |
| resolve_target_defined_balance_id | VarianceType is B and target dimension is supplied | LegislativeDataGroupId, LegislationCode, ComparisonType, TargetBalanceTypeId, source DefinedBalanceId, exact TargetDimensionName | Configured only: GET /hcmRestApi/rest/{runtime-context}/payrollGenericLOV; findByWord; PayRestName=BalanceExceptionUI_TargetDimensionVVO; AdditionalViewCriteria=findByBalanceTypeId&#124;&#124;findByUsageLcAndLdg; ParameterKeys=pLegislativeDataGroupId&#124;&#124;pLegislationCode&#124;&#124;pComparisonType&#124;&#124;pBalanceTypeId&#124;&#124;pDefinedBalanceId; DisplayAttributes=DefinedBalanceId&#124;&#124;DimensionName&#124;&#124;LegislativeDataGroupId&#124;&#124;BalanceDimensionId&#124;&#124;BalanceTypeId&#124;&#124;BalanceName&#124;&#124;PeriodType | Configured ResultValue1=DefinedBalanceId, ResultValue2=DimensionName; live response not captured | Configured contract only: stop until a workflow-approved live response confirms provider, fields, context, and one exact case-sensitive dimension with a positive ID | TargetDefinedBalanceId, TargetDimensionName | Stop until the configured-only contract is verified; then stop on zero or multiple matches |
| verify_balance_exception_fsm_template | An FSM export or import is requested | Task code PAY_MANAGE_BALANCE_EXCEPTIONS, target environment identity | /fscmRestApi/resources/11.13.18.05/setupTaskCSVTemplateExports | Process ID, status, FileContent, ProcessLog, ZIP filename, ZIP hash, CSV headers | Confirm the task is available and the returned template is current for the intended pod and release | Template process evidence, ZIP filename, ZIP hash, CSV headers and required layout facts | Stop as catalog mismatch, auth/authz, transport/environment, or process failure; do not infer missing ZIP columns or actions |
| verify_balance_exception_report_membership | Reporting is requested after setup verification | BalExceptionId, report identity, LDG | Workflow-approved read-only UI or FSM verification capture | Report identity, contained exception IDs, status | Exactly one report record and confirmed membership of the exception | Report identity, BalExceptionId, verification status | Stop and ask for a precise report identity or correct the report configuration |

## New-Exception Lookup Workflow

This is the declared route for BE.RESOLVE_REFERENCES. Use the shipped shared
client, not a missing pillar-local adapter. Read
core/fusion-api/rest-api-client/references/fusion-rest-api.md before invoking
core/fusion-api/rest-api-client/scripts/fusion_rest_client.py. Send
REST-Framework-Version=9 on every GET and let that client obtain/refresh tokens.

1. Validate the active project/run book and configured environment identity.
   Use the finder parameters and field mappings embedded in this resource.
   Do not locate, parse, or require a temporary report or HAR at runtime.
2. Use the public resource paths declared in the Live Lookups table for the
   verified providers. Bind them to the configured HTTPS origin; reject
   wrong-host or ambiguous routes before authentication or an external call.
   Any remaining `{runtime-context}` notation describes an unverified internal
   route shape, not an executable URL or a value to infer. Stop on such an
   unverified provider rather than requesting a report or runtime context.
3. Through the shared client, GET the public
   `/hcmRestApi/resources/11.13.18.05/legislativeDataGroupsLOV`
   with limit=500, onlyData=true, orderBy=Name and complete offset paging.
   Require exactly one exact requested LDG name and a positive ID/legislation,
   consistent with any previously verified target context. A fresh successful
   LDG GET validates the LDG context for this run only. On rejection, stop as an
   integration/environment blocker; do not ask for another HAR or probe paths.
4. Call the declared payrollGenericLOV route using the following task-local finder
   contracts. Each request uses limit=500, onlyData=true, complete offset paging,
   and one quoted finder argument through --query so URL encoding occurs once.
   The Live Lookups table owns the full criteria, keys, fields and matching rules.
5. Resolve in order: comparison type; selected balance type; compatible defined
   balance/dimension (or group); dependency-aware variance type; operator;
   severity; any conditional formula/target references. Reject zero/multiple
   matches, incompatible nonblank context, unrecognized schema or incomplete
   paging. No balances or dimensions are created by this lookup workflow.

| Resolver | Report Calls | Finder ParameterValues Binding | orderBy | Special Mapping |
|---|---|---|---|---|
| resolve_comparison_type_code | 125, 153 | No extra parameters; finder is findByWord;PayRestName=BalanceExceptionUI_ComparisonTypeVVO | Meaning | Code is ResultValue2; label is top-level Meaning, despite ResultKey2 being Meaning in this provider |
| resolve_balance_type_id | 129, 131; call 128 had no response | Verified LDG ID, legislation, comparison code in the Live Lookups key order | ResultValue1 | SearchTerms is the exact requested balance name; FilterAttributes=ResultValue1; match returned BalanceName exactly |
| resolve_defined_balance_id | 132 | Verified LDG ID, legislation, comparison code, resolved BalanceTypeId in key order | ResultValue2 | Match DimensionName exactly; retain DefinedBalanceId and cross-check BalanceTypeId/BalanceName |
| resolve_balance_group_id | 134, 159 | Verified LDG ID, legislation, comparison code in key order | ResultValue1 | Blank returned context can represent shared applicability; conflicting nonblank context is rejected |
| resolve_variance_type_code | 126, 154, 161 | PAY_BAL_EXCP_VARIANCE_TYPE, comparison code, selected group ID or empty final value | Meaning | Preserve trailing empty group binding for a defined-balance source |
| resolve_variance_operator_code | 127, 136, 155 | PAY_BAL_EXCP_VAR_OPERATOR_TYPE, comparison code | Meaning | Exact returned label or code; Equal resolves to = only when live response confirms it |
| resolve_severity_level_code | 108 | ORA_PAY_BAL_EXCP_SEV_LEVEL | Meaning | Request fields=ResultValue1,Meaning; code is ResultValue1; numeric/string level input is compared as text |
| resolve_formula_id | 121, 147, 150, 169 | Verified LDG ID and legislation | No captured orderBy | Conditional formula variance only; SearchTerms=Balance Exception and FilterAttributes=FormulaTypeName |

For display labels only, normalize case and repeated whitespace before requiring
one match (Current Month matches captured Current month). Balance, dimension,
group, formula and exception names remain exact and case-sensitive. Codes are
case-sensitive. Preserve both the supplied label and returned label/code.
Map generic ResultKeyN/ResultValueN pairs by key, except the comparison provider's
explicit mapping above. When fields projection omits keys (severity), use the
documented projected slot. Never overwrite a display Meaning with a code merely
because a generic key also says Meaning.

Use complete paging: advance offset by actual returned row count, reject a
repeated or empty page with hasMore, and stop on an unprovable final page. Read
IDs only from fresh unique results, never from HAR response bodies. Store only
selected IDs/codes, labels, lookup provider, configured
environment, timestamp, and paging completion under the project artifacts.
Do not store development report contents, runtime routes, tokens, headers, or unrelated
configuration. Auth failures may refresh once through the shared client; do
not retry other failures or silently substitute another endpoint.

## Balance Exception Existence Contract

Source: developer-supplied endpoint and finder in the skill-update request.
This is an existing-record query, not a selectable-value provider or a mutation
route. Use `core.fusion-api.rest-api-client` and its
`references/fusion-rest-api.md` instructions. Before authentication, verify the
configured `environment` and `restBaseUrl` against the active project/run book,
the exact requested name, LDG identity, and read privilege context.

If only an LDG name is supplied, this workflow selects a read-only shared-client
GET to `/hcmRestApi/resources/11.13.18.05/legislativeDataGroupsLOV` with
`onlyData=true`, `limit=500`, and `orderBy=Name`. Follow all pages using `offset`
and require exactly one case-sensitive `Name` match with a positive
`LegislativeDataGroupId` and nonblank `LegislationCode`. Retain that verified
context; never infer an LDG ID from an example or another pod.

Send this request through the shared client:

```text
GET {configured restBaseUrl}/hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery
Header: REST-Framework-Version=9
finder: findByWord;PayRestName=BalanceExceptionUI_BalanceExceptionVO,DisplayAttributes=BalExceptionId||BalExceptionName||LegislativeDataGroupId||DefinedBalanceId||BalanceName||DimensionName||BalanceGroupId||BalanceGroupName||ComparisonType||ComparisonValue||VarianceType||VarianceOperator||VarianceValue||SeverityLevel,AdditionalViewCriteria=searchCriteria,ParameterKeys=pLegislativeDataGroupId||pLegislationCode,ParameterValues={verified LDG ID}||{verified legislation code},SearchTerms={exact exception name},FilterAttributes=BalExceptionName
limit: 500
onlyData: true
orderBy: Meaning
```

Build `finder` as one query-parameter value. Pass it using the shared client's
`--query` option so URL encoding is handled once, and quote the entire argument
to preserve spaces, semicolons, and `||`. Bind the example's
`ParameterValues` and `SearchTerms` to the current request; do not hardcode
`300100025776039`, `US`, or `GPAY BEX Gross Earn Bal GTE 1000` as defaults.
Reject a name that cannot be represented safely in the finder grammar rather
than sending an altered search. Preserve `orderBy=Meaning` as supplied; if the
pod rejects this contract, report the API failure without silently replacing it.

Evaluate returned rows locally using exact, case-sensitive `BalExceptionName`
and matching `LegislativeDataGroupId`. SearchTerms may return partial matches;
these are not proof of existence. Interpret `ResultKeyN`/`ResultValueN` by their
declared keys if the response uses generic rows. Missing identity fields,
conflicting LDG context, malformed responses, or incomplete paging are blockers,
not absence. Shared or seeded rows without a target LDG require separately
verified applicability; do not count them as an LDG-owned match.

Follow `hasMore` with `offset` until all pages are received, preserving the
finder, limit, onlyData, and orderBy. Advance by the actual returned row count;
stop on an empty page with hasMore, a repeated page, or an unprovable end of
paging. Only a complete successful result can establish uniqueness or absence.

| Result | What Happens |
|---|---|
| One exact LDG match with positive BalExceptionId | Return exists and its returned configuration; for a create request, report that it already exists and stop without update or import |
| No exact LDG match after complete successful paging | Return not_found for check-only; for create, continue to new-exception reference validation and FSM preparation |
| Multiple exact matches or uncertain identity/applicability | Return blocked as catalog_or_metadata_mismatch; do not select a candidate |
| HTTP/authentication/transport or response-contract failure | Return blocked with the corresponding failure class; never report not_found |

Persist only redacted selected fields, environment, timestamp, result, paging
completion, and recommended action under the active project's artifacts and run
record. Exclude tokens, authorization headers, raw responses, and sensitive
configuration. Refresh a rejected cached token once through core authentication
for this GET; do not add other automatic retries. A routine read-only existence
check does not need a separate business approval or a user-provided HAR.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A lookup returns a denormalized display name with the selected identifier | Reuse it for display rather than making another lookup |
| A lookup returns zero or more than one candidate | Stop with a field-specific error and preserve no guessed identifier |
| Target-pod evidence conflicts with repository-derived internal UI evidence | Stop and record a catalog mismatch; use the confirmed target-pod/FSM evidence only |
| A public Balance Exceptions LOV endpoint is requested | Use the verified public route and exact provider contracts above. Fresh reads on 23 October 2026 returned Current period (PC), the exact Gross Pay balance and requested dimension, Amount (A), Greater than or equal (>=), and severity 1 with complete paging. This supersedes the earlier recorded zero-match result; do not generalize it to untested providers or mutation routes. |
| Defined balance or group ID is absent but a name is supplied | Resolve the selected LDG and comparison type first, then use the BalanceExceptionUI balance/dimension or group LOV contract. Never substitute a name, #null, or an ID from another pod. |
| New-exception source IDs are required | Use the shared client and New-Exception Lookup Workflow; no pillar-local adapter or new HAR is required. Validate the declared route with a fresh exact LDG lookup. |
| A generic LOV row is returned | Map ResultKeyN to ResultValueN by field name and cross-check DisplayAttributes, except the documented comparison-provider ResultValue2 code and top-level Meaning label mapping. |
| A response is limited or hasMore is true | Fetch all pages before asserting uniqueness; use the supported text filter to narrow large balance lists. A 500-row response is not proof that the list is complete. |
| A configured-only target lookup is needed | Verify the live response and contract in the active workflow; the HAR did not exercise these providers. Do not mark a balance-variance reference ready from configuration alone. |

## Captured route and evidence boundary

The internal `/hcmRestApi/rest/{runtime-context}/payrollGenericLOV` route is session-specific and is not required for the verified public providers above. Earlier zero-match evidence for the public comparison lookup was superseded by fresh successful exact-contract reads on 23 October 2026. The New-Exception Lookup Workflow uses public paths only for verified providers; group, formula, and target providers remain unverified. The Balance Exceptions list is a separate
`/hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery` route with
`PayRestName=BalanceExceptionUI_BalanceExceptionVO`; it returns selected-record
display fields and is not the source of selectable balance or group LOV IDs.

The creation lookup evidence does not select a REST creation route. Persist only selected
IDs/codes, display labels, context, environment, and timestamp in approved
project evidence; exclude raw responses and tokens. Refresh a rejected cached
token once through core.auth and retry read-only GET only when the active
workflow authorizes that lookup.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BE.CHECK_EXISTENCE | step | 25 | reference_lookup | exists->BE.EXISTS;not_found->BE.NOT_FOUND;not_found_create->BE.RESOLVE_REFERENCES;blocked->BE.RETURN_ISSUES | BE.CHECK_DEPENDENCIES | stop | Check-only or create duplicate check; use check_balance_exception_exists |
| BE.RESOLVE_REFERENCES | step | 30 | reference_lookup | resolved->BE.APPLY_DEFAULTS;unresolved->BE.RETURN_ISSUES | BE.CHECK_EXISTENCE | stop | A new exception requires selectable balance, dimension, and code resolution |
