# Segment value security input validation

The runbook supplies normalized business inputs and an immutable baseline.
This file owns shape checks. Business policy is owned by design enforcement.

Authoring source: FSCR-Segment-Value-Security-Assignment.xlsx,
Inputs and CSV, rows 5–18 and 22–26. The workbook is authoring evidence, not
a runtime dependency. The assignment branch adds an existing policy's user assignment. The policy
branch adds a new policy definition from Rules worksheet inputs. Other
ORA_MANAGE_COA_CONFIG capabilities remain outside scope.
The developer's later clarification makes an explicit role input mandatory;
its name/code is resolved through REST independently of policy CSV role values.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SVSA.INPUT | step | 10 | validate_input | passed->SVSA.POLICY;failed->SVSA.ERROR | SVS.OPERATION | stop | Each requested assignment row |
| SVSA.RESULT | decision | 150 | evaluate_result | new->SVSA.READY;existing->SVSA.NOOP;failed->SVSA.ERROR | SVSA.DEPENDENCIES | stop | All row gates passed |
| SVS.OPERATION | decision | 1 | evaluate_result | assignment->SVSA.INPUT;policy->SVSP.INPUT;failed->SVSA.ERROR | none | stop | Classify the selected pass: assign_policy or create_policy; combined mode is expanded by the runbook |
| SVSP.INPUT | step | 200 | validate_input | passed->SVSP.OPERATOR;failed->SVSA.ERROR | SVS.OPERATION | stop | Policy creation; apply only policy input/output shape rows |
| SVSP.RESULT | decision | 310 | evaluate_result | new->SVSP.READY;existing->SVSP.NOOP;failed->SVSA.ERROR | SVSP.DEPENDENCIES | stop | Policy creation; all conditions in the policy group passed |

SVSA.INPUT owns assignment-applicable rows of Required Groups and Field Validation.
SVSP.INPUT owns policy-applicable input shape rows; neither branch applies the other branch's rules.
SVSP.OPERATOR checks the Policy operand shape row after resolving the static operator.
Prepared-output rows are checked after normalization and again against captured bytes.
SVS.OPERATION owns Requested action and the combined input-completeness gate.
It selects one pass only; it does not execute the second pass itself. SVSP.RESULT owns policy result rows. SVSA.RESULT owns Result
Classification and consumes completed evidence; it does not rerun input intake
or any resolver. Shape checks do not initiate live lookups.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Assignment identity | UserName, PolicyName, ValueSetCode | Return exact missing fields | Obtain from the row/message or explicitly supplied worksheet Value Set context | Assignment rows | |
| Assignment role | RoleName or explicit RoleCommonName | Return missing role input | Obtain the requested role name or code; never default it from the policy CSV | Assignment rows; captured CSV provides RoleCommonName | |
| Assignment applicability | BusinessFunction or QualifierCode; SecurityContext; SecContextValue; AccessLevel or AccessCode | Return missing business values | Require explicit values; do not default All or Read and write | Assignment rows | |
| Assignment dates | StartDate; optional EndDate | Missing StartDate blocks | Parse a genuine date; clarify ambiguous text | Assignment rows | |
| Execution context | Selected environment; project/runbook binding; run date and business timezone; verified target baseline containing the policies and assignment CSVs | Block before external calls | Use the active implementation workflow and its declared export route; a schema example from another environment is not a target baseline | Assignment rows | |
| Captured-load delta | Retained baseline snapshot/fingerprint and proposed row keys | Block the load rule evaluation | Recover preparation context or start a fresh preparation/session; do not reinterpret historical rows as new requests | Data Loader Task Hook | |
| Requested action | operation=create_policy, assign_policy or create_and_assign_policy; internal pass_operation for combined mode | Return missing/unsupported operation or missing pass context | Standalone mode selects its own branch. Combined mode uses the runbook-selected create_policy pass, then assign_policy after policy-definition verification. SVS.OPERATION returns policy or assignment for that pass; it never submits a load. Grant state is reported separately, not required to be ready | All requests at SVS.OPERATION | |
| Combined input completeness | Policy input set plus assignment input set, linked by PolicyName and ValueSetCode | Return all missing business fields before the first mutation | Require both shapes at combined intake. User/context/access inputs belong only to assignment; operator/condition inputs belong only to creation. Share role/date inputs only when explicitly or unambiguously supplied for both actions; otherwise require separately scoped values. Defer the new policy existence check until readback; blank grant/status does not defer the assignment pass | create_and_assign_policy before its first pass | |
| Policy identity | PolicyName; ValueSetCode or complete ChartOfAccounts + Segment context | Return exact missing fields | Inherit explicit Value Set from the Rules header; if only CoA/Segment are supplied use the declared context resolver | Policy creation | |
| Policy role and condition | RoleName or RoleCommonName; Operator or ConditionOperatorCode; operator-dependent fields below | Return missing business fields | Take the values from Rules rows or a message; no role or operator default | Policy creation | |
| Policy dates | PolicyStartDate or StartDate; optional PolicyEndDate or EndDate | Missing start blocks | Require unambiguous dates and a confirmed business timezone | Policy creation | |
| Policy execution context | Selected environment and project/runbook; fresh complete target task export; retained baseline and proposed policy keys | Block before preview | Use the declared export route; validate all five expected members and metadata | Policy creation and loader Task Hook | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Shape and aliases | Require nonempty strings for business identifiers, real dates for dates, and consistent alias values. Preserve Unicode and internal whitespace. Value Set may be inherited from explicit worksheet/request context; a conflicting row value blocks. | Every requested row | |
| Role input shape | Require a nonempty RoleName or RoleCommonName string. Retain both unchanged when supplied. Their REST match and mutual consistency are owned by the role resolver. | Every requested or captured delta row | |
| Accepted input columns | Accept the business labels/normalized fields listed below. Ignore recognized ADFdi control/status/hidden-key columns when extracting business fields, but never copy them to output. Reject an explicit internal-ID override or an unknown business column. Prepared FSM rows use the exact output schema. | Business-intake rows | |
| Assignment header | Require exactly UserName, PolicyName, RoleCommonName, ValueSetCode, QualifierCode, SecurityContext, SecContextValue, AccessCode, StartDate, AttributeCategory, CreatedBy, EndDate, LastUpdatedBy in that order. | Prepared assignment CSV or captured assignment source | |
| Required output carriers | UserName, PolicyName, RoleCommonName, ValueSetCode, QualifierCode, SecurityContext, SecContextValue, AccessCode and StartDate must be populated after resolution. RoleCommonName is required in output but is not mandatory user input. | Normalized assignment delta or captured assignment delta | |
| Optional output carriers | AttributeCategory, CreatedBy, EndDate and LastUpdatedBy may be empty according to the owning default rules. Empty cells must not become the literal strings null or None. | Normalized assignment delta or captured assignment delta | |
| Date representation | Accept genuine spreadsheet dates or unambiguous date text; clarify ambiguous input. Serialize populated StartDate and EndDate as yyyy/MM/dd. Future/effectivity checks belong only to design enforcement. | Requested dates and prepared output | |
| Batch results | Evaluate every row and retain row-level issues. An invalid row blocks the proposed batch; do not silently drop it. | More than one requested row | |
| Baseline preservation | Compare captured unchanged rows with retained baseline evidence. Creation-only dates/audit defaults apply to requested delta rows, not untouched baseline rows. Any changed historical row or unrequested new row blocks the load; a validated delta-only package omits historical rows and preserves their baseline separately. | Data Loader Task Hook | |
| Policy business labels | Accept Policy Name, Policy Description, Role Name, Role code, Operator, From Value, To Value, Tree Code, Tree Version, Policy Start Date, Policy End Date, Value Set, Chart of Accounts and Segment, plus their normalized names in the policy CSV contract. Ignore Changed, Status and hidden Key controls; a populated Mark for Deletion request is unsupported, never silently ignored | Policy creation intake | |
| Policy types and lengths | Require strings; PolicyName <=80, PolicyDescription <=2000, RoleCommonName <=256, ValueSetCode <=60, From/To <=150, TreeCode <=30, TreeVersionName <=80 characters. Preserve Unicode, leading zeroes, case and internal spaces. Reject conflicting row/header aliases and user-supplied generated IDs/audit/grant/status fields | Policy creation | |
| Policy operand shape | ALL: From, To, Tree and Version empty. BETWEEN: From and To required; Tree and Version empty. EQUALTO/NOTEQUALTO/CONTAINS/STARTSWITH/ENDSWITH: From required; other three empty. Both hierarchy operators: From, Tree and Version required; To empty. Reject extra supplied operands instead of discarding them | SVSP.OPERATOR after interpreting the static map | |
| Policy dates and header | Real dates serialized yyyy/MM/dd. Require exact 17-column policy header and metadata described in fsm-policy-contract.md; do not add hidden keys, numeric IDs or computed PolicyCode | Prepared policy delta and captured source | |
| Policy output carriers | PolicyName, ValueSetCode, RoleCommonName, ConditionOperatorCode and StartDate must be populated; optional and operator-specific columns obey their own rules. Empty means empty CSV cell, never null or None text | Policy creation output | |
| Policy batch | Group all conditions for each requested policy. Retain every row issue; any invalid group blocks the proposed batch. Require retained baseline and requested keys when validating captured source; omitted historical rows are not deletions | Policy creation and loader Task Hook | |

## Business Field Names

This is the assignment intake-name contract, not an additional executable rule set.
Policy labels and aliases are defined in the policy CSV contract.
Accept the ADFdi required-field marker and LOV decoration around these labels
when extracting a worksheet. No Excel file is required for a message input.

| Business label | Normalized field | Input requirement |
|---|---|---|
| User Name | UserName | Required |
| Policy Name | PolicyName | Required |
| Value Set | ValueSetCode | Required; explicit request/worksheet context allowed |
| Role Name | RoleName | Required unless an explicit RoleCommonName is supplied |
| Role code | RoleCommonName | Alternative to RoleName; optional disambiguator when both are supplied |
| Business Function | BusinessFunction or QualifierCode | Required |
| Security Context | SecurityContext | Required |
| Security Context Value | SecContextValue | Required |
| Access Level | AccessLevel or AccessCode | Required |
| Start Date | StartDate | Required |
| End Date | EndDate | Optional |

Chart of Accounts and Segment are selection context only, never additional
assignment CSV columns. Schema rows above validate prepared output; they do
not construct a payload or authorize an import.

## Result Classification

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| New validated row | SVSA.RESULT returns new only when assignment_state=new and all earlier gates passed | Assignment branch after dependency checks | |
| Exact existing row | SVSA.RESULT returns existing only when assignment_state=exact_existing and all earlier gates passed | Assignment branch after dependency checks | |
| Incomplete or conflicting row | SVSA.RESULT returns failed; no import delta for this request | Assignment branch; any other state | |
| New policy definition | SVSP.RESULT returns new only for policy_state=new with every condition and all earlier gates passed | Policy creation | |
| Exact existing definition | SVSP.RESULT returns existing only for complete identical policy_state=exact_existing; carry grant state separately and do not reimport | Policy creation | |
| Incomplete policy group | SVSP.RESULT returns failed on any unresolved, inconsistent or conflicting condition | Policy creation | |
