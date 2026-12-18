# FSM policy creation contract

## Scope and input

Create a new segment value security policy definition from a message, structured
rows, or the **Rules** worksheet of SegValSecurityTemplate.xlsx. One row is one
condition; all rows for the same ValueSetCode + PolicyName form one policy.
A workbook is optional. The existing assignment action remains separate.
This contract does not edit existing policies, append conditions to them, delete
or end-date them, provision roles/users, or change business-function enforcement.

| Business input | Normalized field | Population |
|---|---|---|
| Value Set, including explicit worksheet header | ValueSetCode | Required unless derived from complete CoA/Segment context; validate through valueSets REST |
| Chart of Accounts / Segment | ChartOfAccounts / SegmentName, or explicit codes | Optional selection context. If supplied, verify the relationship with the declared metadata lookup; never put these in the policy CSV |
| Policy Name | PolicyName | Required; preserve exact supplied case and Unicode; 80 characters maximum |
| Policy Description | PolicyDescription | Optional; 2000 characters maximum |
| Role Name / role code | RoleName / RoleCommonName | Require one active exact REST role identity; output rolesLOV.RoleCode |
| Operator | ConditionOperatorCode | Required; use the nine-value static Operator Map |
| From Value / To Value | ConditionFromValue / ConditionToValue | Operator-dependent; preserve leading zeroes and text |
| Tree Code / Tree Version | ConditionTreeCode / TreeVersionName | Required only for either hierarchy operator; validate exact relationship to value set and parent using verified upstream metadata |
| Policy Start Date | StartDate | Required; today or future in confirmed business timezone |
| Policy End Date | EndDate | Optional; if present, on or after StartDate; omitted means empty |

Changed, Status and Key are spreadsheet controls, not import fields. Mark for
Deletion is outside create-only scope. Do not accept user-specified GrantGuid,
StatusCode, PolicyCode, internal IDs or audit identities as business inputs.

## CSV mapping

Use exactly this target-verified 17-column header in
ORA_SEG_VAL_SECURITY_POLICIES.csv. Keep target encoding and CSV quoting.

| Order | CSV field | Population |
|---|---|---|
| 1 | PolicyName | Validated requested name |
| 2 | ValueSetCode | Canonical REST-verified value-set code |
| 3 | RoleCommonName | REST RoleCode for the supplied role |
| 4 | ConditionOperatorCode | Static operator mapping |
| 5 | ConditionFromValue | Validated requested operand; empty for ALL |
| 6 | ConditionToValue | Validated upper bound for BETWEEN; empty otherwise |
| 7 | ConditionTreeCode | Validated hierarchy code; empty for nonhierarchical operators |
| 8 | TreeVersionName | Validated version name, not its internal ID |
| 9 | AttributeCategory | Empty in base flow |
| 10 | ConditionFilterEnabledFlag | Empty in base flow; filter-enabled definitions unsupported |
| 11 | CreatedBy | Empty; service-managed |
| 12 | EndDate | yyyy/MM/dd or empty |
| 13 | GrantGuid | Empty; never borrow or generate a grant |
| 14 | LastUpdatedBy | Empty; service-managed |
| 15 | PolicyDescription | Validated supplied description or empty |
| 16 | StartDate | yyyy/MM/dd |
| 17 | StatusCode | Empty; Fusion processing owns status |

The adapter resolves ValueSetId and ConditionTreeVersionId and derives PolicyCode.
These are not additional CSV columns. The policy's natural condition key includes
From/Operator/To/Tree/Version + PolicyName/RoleCommonName/ValueSetCode/StartDate/
ConditionFilterEnabledFlag. Policy-level comparison must consider the **whole
condition set** plus description and EndDate, not merely one matching row.

## Conditions and validations

Executable requirements belong to the ora-resource tables. In particular:
EQUALTO and NOTEQUALTO require a real enabled value; hierarchical conditions also
require a real summary parent and the exact tree/version relationship. BETWEEN
bounds and literal text-pattern operands can reference future values; an exact
value lookup must not reject them. ALL has no operands. Multiple conditions
are OR, and ALL/NOTEQUALTO must stand alone. These are FSCR preflight rules;
the CSV service skips several corresponding spreadsheet validations.

One new policy group has consistent role, description and dates. This rule does
not reinstate a policy-role equality or user-role membership gate for assignments.
Case-only collisions and partial/different existing definitions block creation;
an identical complete definition is a no-op, with grant state reported separately.

## Delta-only package

Start with a complete, successful export from the selected target. Require the
exact policy and assignment headers, the two companion configuration CSVs, and
ASM_SETUP_CSV_METADATA.xml. Validate task/environment/release and safe ZIP paths;
reject duplicate members, incomplete/error exports and unexpected CSV schemas.

For policy creation, include only requested new condition rows in the policies
CSV. Keep ORA_SEG_VAL_SECURITY_ASSIGNMENT.csv, ORA_GL_CHART_OF_ACCOUNTS_OPTIONS.csv
and ORA_GL_SVSBF_USAGES.csv **header-only**. Preserve their exact headers and
preserve metadata bytes unchanged. Keep existing target data in the immutable
baseline, not in the submitted delta. No unknown data-bearing member may be
silently passed through. Unexpected members require a reviewed schema contract.

For assignment creation the same package discipline applies with only the
assignment CSV populated. Omitting historical rows from these FSM imports does
not request deletion. Keep immutable baseline fingerprints, proposed row keys
and the exact ZIP checksum for Data Loader preview, Task Hook and verification.
Block invalid batches; never silently submit a valid subset. Revalidate captured
bytes without editing them. A changed proposal needs a new captured session.

## Execution and verification

Production FSCR execution stays with core.data-loader in FSM mode. Research
imports used shared task-level import directly under explicit user authorization;
that experiment is not a new production bypass around the loader.

After terminal successful import, obtain a complete fresh export. Compare every
requested business field and condition-set cardinality. Verify unchanged baseline
policies and companion configuration separately, allowing only documented audit
or asynchronous grant/status changes. A missing or malformed verification export
is not a successful verification. Preserve the process log and resume readback;
do not submit the import again.

Report these states separately:

| State | Meaning |
|---|---|
| ready_for_import | Validation and package preparation passed; no import claimed |
| import_accepted | Submission accepted; completion not yet known |
| definition_verified | All intended conditions and policy-level fields read back exactly |
| definition_imported_pending_grant_processing | Definition verified with blank status or grant and no explicit processing ERROR; assignment import may continue |
| grant_ready | Definition verified and each applicable condition has SUCCESS with a nonempty grant reference |
| verification_failed | Missing, extra, skipped or mismatched requested definition, or unusable readback |

Do not write SUCCESS to force readiness. Source inspection identifies the
MaintenanceStream SVS_HOUSEKEEPING / CSSVSFunSyncFND background path, which calls
createGrants for pending policies. An earlier new-row CSV policy was observed
later with SUCCESS and a grant, updated by an ESS service account. No ADFdi step
was required to explain that completion. Do not start tenant-wide maintenance
from this skill or promise a schedule; report pending processing and resume
safe verification later. Grant readiness is not proof of end-user enforcement,
role membership, hierarchy flattening or access to transactions.

## Request modes and combined execution

| User mode | Inputs and completion |
|---|---|
| create_policy | Policy inputs only. Verify the definition, report grant state, and finish without an assignment |
| assign_policy | Assignment inputs only. Resolve an existing policy and its dates, then import/verify the assignment; blank grant/status does not block import; never create a missing policy |
| create_and_assign_policy | Both input sets in one request. Run policy creation/verification first, then assignment/verification against fresh policy-definition evidence; do not wait for grant synchronization |

The two graph branches remain separate passes, orchestrated by the runbook.
Normalize clear natural-language intent to one of these modes; the user does not
have to name an operation code or send separate requests for combined mode.
Before the first mutation, check required business inputs for both parts of a
combined request. A new policy's existence can only be checked after its
import; grant state is reported separately. Policy name and value set link the
parts; do not infer an
assignment role/date from the policy definition. A value clearly supplied by the
user for both parts may be carried into each part's immutable input.

Use a policy-only delta package first. After definition verification, prepare a
separate assignment-only delta package from the new baseline. Do not require
SUCCESS or a populated GrantGuid to create the assignment. The controlled
assignment import described in [source evidence](source-evidence.md#assignment-import-with-pending-grant-processing)
succeeded while both fields remained null. An explicit processing ERROR remains
a blocker for diagnosis; that case was not covered by the experiment. An
identical existing policy may satisfy the creation part without another import
when its complete definition matches. A conflicting definition blocks the
combined request; it is not permission to update it.

If an assignment stops for another unresolved validation or execution issue,
preserve the request fingerprint, verified policy outcome, assignment inputs
and safe resume stage. Do not require the user to repeat the assignment request.
On resume, refresh policy existence and date/effectivity evidence through the
owning route against the current business date before the assignment pass.
Do not rerun completed policy creation or wait solely for blank grant/status.
A changed or now-invalid assignment input requires
correction and a new assignment proposal under the existing loader contract.

Report the two outcomes independently. If policy creation succeeded but the
assignment is pending or fails, retain that partial success with its blocker.
Do not roll back or recreate the policy. Combined completion requires both the
policy and assignment to be verified (including valid exact-existing no-ops),
even if grant processing remains pending. This confirms records, not effective
transaction access. Policy-only completion requires no assignment, even when
the policy grant is still pending; disclose that grant state separately.
