# Reference Lookups

All live lookup operations are read-only. The attached source identifies repository-derived UI service evidence but does not authorize its use as a production contract;obtain approved target-pod evidence before relying on an operation.

## Live Lookups

### Report identity from current FSM setup data

For `BEXR.CHECK-REPORT-IDENTITY`, a supported alternative to a report REST
collection is a fresh, completed task-level setup-data export. This workflow
selects `shared.setup-export.task-level-export` with `--data`, task code
`PAY_MANAGE_BALANCE_EXCEPTION_REPORTS`, and the active project. A create or
update request authorizes this necessary identity read; the export process
does not create or update report definitions. Run it only after release
eligibility passes. Do not confuse this source-data export with preparation
of a new import package.

Use the shipped `export_setup_task_csv.py` with the selected task code,
`--project-id <active-project> --data --wait-seconds 120 --poll-interval 10`.
It uses the shared OAuth client and documented `setupTaskCSVExports` process.
Evaluate the downloaded artifact using the procedure below. This export is
for report identity only; resolve included exceptions through their separate
declared resolver, preserving seeded/shared applicability.

### Resource-only identity evaluation

The agent or implementor evaluates the exported evidence directly using the
host's available local archive, XML, CSV and text inspection tools. These
instructions are the complete task-specific evaluation procedure; no installed
checker, task-specific Python script or additional runtime package is required.
Use the existing shared export and core REST workflows to acquire evidence;
local evaluation does not authorize another external route or a mutation.

1. **Bind the evidence.** Record the requested operation, exact environment,
   task code, export ProcessId, timestamp, ZIP reference/hash, exact LDG, display
   name and effective base name. Default the base name to the display name only
   when none was supplied. Verify that the export is fresh, successful,
   unfiltered and from that target. Neither a filename nor a template proves
   this provenance. Missing or conflicting provenance returns `blocked`.
2. **Inspect the complete package.** Confirm the ZIP is intact. Reject unsafe
   paths, symbolic links, duplicate/colliding members and unsafe XML declarations;
   do not extract unsafe entries. Require root-level `ASM_SETUP_CSV_METADATA.xml`
   and `PAY_EXCEPTION_REPORT_GROUP.csv`. Metadata must identify
   `ObjectShortName=PAY_MANAGE_BALANCE_EXCEPTION_REPORTS`, `ObjectType=TASK`,
   `ProcessType=EXPORT` and `ProcessStatus=COMPLETED` or `COMPLETED_WARNINGS`.
   Populated scope filters invalidate an absence claim. Missing/ambiguous
   metadata, failed/unfinished exports or unreadable content return `blocked`.
3. **Evaluate parent rows.** Require `BaseBalExcepReportName`,
   `BalExcepReportName` and `LegislativeDataGroupName` columns and read every
   parent row. Reject duplicate/missing headers, malformed rows and blank
   identity values. Compare exact case-sensitive strings without trimming,
   truncation or normalization. Identify a parent by the pair
   `(BaseBalExcepReportName, LegislativeDataGroupName)`; deduplicate identical
   rows only. Conflicting display names or IDs for one parent, or one ID assigned
   to different parents, return `blocked`. A requested match is a parent whose
   LDG equals the selected LDG and whose display name equals the requested
   display name **or** whose base name equals the effective requested base name.
   Multiple matching parents, including separate display/base matches, return
   `blocked`. Never count `PAY_EXCEPTION_REPORT_SUFFIX` memberships as parents.
4. **Account for warnings.** With `COMPLETED_WARNINGS`, retrieve that same
   process's `ProcessLog` through the shared REST client's documented export
   enclosure path with `Accept: */*`, retaining it under project `exports/`.
   Decode a JSON-string enclosure or literal newline/tab escapes when present.
   Read exactly one `BalanceExceptionReportMigration` parent detail section;
   stop at the next detail object or business object. Recognize these log fields:

   ```text
   Detail Object: BalanceExceptionReportMigration. Status: ...
   A total of <P> rows were processed. <F> rows of them failed and <W> rows completed with warnings.
   Row Identifier: <report-name>,<LDG>. Status: Warning. Message Code: ...
   ```

   The periods separating fields are log punctuation, not part of the names.
   Preserve name characters within those delimiters. An ambiguous identity
   (including embedded commas), missing/repeated parent section or unrecognized
   parent row status returns `blocked`. Child rows and overall object totals
   cannot establish parent coverage. Collect distinct warning parent identities;
   an exact requested report/base-name and LDG identity is positive existence
   evidence even if its CSV row was omitted. Block conflicting CSV/log matches.
5. **Determine completeness and outcome.** Let `C` be the distinct CSV parent
   identities and `L` the distinct parent warning identities. A single positive
   target identity returns `exists` for create or `update_exists` for explicit
   update; this does not require proving absence of unrelated reports. With no
   target match, a clean `COMPLETED` export can establish absence only after
   steps 1–3 pass. A warning export can establish absence only when its parent
   summary is present, `F=0`, `|L|=W` and `|C union L|=P`. Duplicates or overlaps
   must not inflate these counts. Missing or inconsistent counts return
   `blocked`, never absence. Verified absence returns `create_absent` for create;
   an explicit update with an absent target returns `blocked`, never create.
6. **Persist the decision.** Save a sanitized `report_identity_result` under the
   active project's report-task artifact path and reference it in the skill run
   and artifact index. Include `operation`, `outcome`, environment/task identity,
   source ZIP/hash and log references, export ProcessId/status, requested names
   and LDG, distinct CSV/warning/union counts, parent processed/failed/warning
   counts when applicable, target match count, coverage verified/unverified,
   reasoning, failure classification and next action. Retain only the requested
   identity and needed counts, not unrelated setup rows or raw service payloads.
   An existence result does not authorize update/import. Continue only through
   the existing transitions, Data Loader validation and approval gates.

Review the synthetic [identity scenarios](../tests/report-identity-scenarios.md)
when changing this procedure. They cover decisions and evidence requirements
without introducing an executable identity-checker dependency.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_target_environment_release | Before every Balance Exception Reports task operation | Exact target environment and its configured restBaseUrl | GET /api/fusion-common/topologymanager/v1/environmentInfo through core.fusion-api.rest-api-client using fusion_rest_client.py --service fusion-common and core.auth.fusion-oauth-authentication with fusion_common_scope | releaseVersion | Require a successful response from the exact configured target with one current releaseVersion containing five dot-separated numeric components; do not infer eligibility from releaseName, lastShippedReleaseVersion, an environment name, or a repository catalog | Verified current target releaseVersion and target identity | Stop on missing, malformed, ambiguous, or failed retrieval; do not perform task-specific reads, metadata requests, sample generation, export, validation, preparation, preview, or import |
| resolve_ldg_by_exact_name | LDG identity is needed | LegislativeDataGroupId or LDG name | not required for the name-based FSM import: workflow-approved read-only LDG lookup | LegislativeDataGroupId; Name; LegislationCode | ID direct or exactly one name match | LegislativeDataGroupId; LegislativeDataGroupName; LegislationCode | Stop with a field-specific no-match or ambiguity result |
| resolve_consolidation_group_by_ldg | A Consolidation Group restriction is supplied | ConsolidationSetId or name; selected LegislativeDataGroupId | not required for the name-based FSM import: workflow-approved read-only Consolidation Group lookup | ConsolidationSetId; ConsolidationSetName; LegislativeDataGroupId | ID direct or exactly one name match in the LDG | ConsolidationSetId; ConsolidationSetName | Stop with a field-specific no-match, ambiguity, or compatibility result |
| resolve_payroll_by_ldg | Payroll context is supplied or required | PayrollId or name; selected LegislativeDataGroupId | not required for the name-based FSM import: workflow-approved read-only Payroll lookup | PayrollId; PayrollName; LegislativeDataGroupId; effective payroll context | ID direct or exactly one compatible name match | PayrollId; PayrollName | Stop with a field-specific no-match, ambiguity, or compatibility result |
| resolve_report_category | Category is supplied | Category code or display value | Category is not included in this requested import; direct lookup is not required | Lookup code; meaning; active status | Confirmed code or exactly one display-value match | Category; CategoryMeaning | Stop with a field-specific no-match or ambiguity result |
| evaluate_balance_exception_for_fsm | Included exceptions are supplied | UI-supplied exception name; selected LegislativeDataGroupId; LegislationCode | Shared REST client `GET /hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery` using the HAR-captured `BalanceExceptionUI_BalanceExceptionVO` contract below | BalExceptionId; BaseBalExceptionName; BalExceptionName; BalanceName; DimensionName; LegislativeDataGroupId; LegislationCode; seeded/shared applicability | Exactly one exact-name match that is LDG-owned, or seeded/shared and compatible with the target legislation | BalExceptionId; BaseBalExceptionName; resolution provenance; FSM child binding | Stop on no match, ambiguity, incompatible legislation, or duplicate selection |
| verify_report_task_template_export | FSM import is requested | Task code PAY_MANAGE_BALANCE_EXCEPTION_REPORTS; source/target environment | POST /fscmRestApi/resources/11.13.18.05/setupTaskCSVTemplateExports; current response schema not required for the name-based FSM import until captured | Process ID; FileContent; ProcessLog; ZIP filename; SHA-256 hash; CSV headers | Confirm current task-specific successful template export | Template ZIP hash; CSV schema; process status; ProcessLog | Stop if unavailable, failed, ambiguous, or not task-specific |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEXR.LOOKUP_RELEASE | step | 1 | reference_lookup | resolved->BEXR.CHECK_RELEASE;blocked->BEXR.RELEASE_BLOCKED | none | stop | Every task operation; execute only find_target_environment_release, not task-specific balance, metadata, or reference lookups |


| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| resolve_ldg_by_exact_name | LDG ID is absent and an LDG display name is supplied | LegislativeDataGroupId or LDG name | FSM name-based import accepts the LDG name; direct lookup is not required;repository evidence names LDGLOV/getall_legislativeDataGroupsLOV | LegislativeDataGroupId;Name;LegislationCode | ID is accepted directly;otherwise Name must return exactly one match | LegislativeDataGroupId;LegislativeDataGroupName;LegislationCode | Stop with a field-specific no-match or ambiguity result | BEXR.RESOLVE-LDG | step | 6 | reference_lookup | resolved->BEXR.RESOLVE-CONSOLIDATION-GROUP;unresolved->RETURN-ISSUES | BEXR.CHECK-DEPENDENCIES | stop | LDG identity must be established |
| resolve_consolidation_group_by_ldg | A Consolidation Group restriction is supplied | ConsolidationSetId or name;selected LegislativeDataGroupId | FSM name-based import accepts the Consolidation Group name; direct lookup is not required;repository evidence names ConsolidationSet/getAllConsolidationSet | ConsolidationSetId;ConsolidationSetName;LegislativeDataGroupId | ID is accepted directly;otherwise exact name must return one match in the selected LDG | ConsolidationSetId;ConsolidationSetName | Stop with a field-specific no-match, ambiguity, or LDG-compatibility result | BEXR.RESOLVE-CONSOLIDATION-GROUP | step | 7 | reference_lookup | resolved->BEXR.RESOLVE-PAYROLL;unresolved->RETURN-ISSUES | BEXR.RESOLVE-LDG | stop | A definition-level Consolidation Group restriction is requested |
| resolve_payroll_by_ldg | A Payroll restriction is supplied or the report will be run | PayrollId or name;selected LegislativeDataGroupId | FSM name-based import accepts the Payroll name; direct lookup is not required;repository evidence names Payroll/getAllPayroll | PayrollId;PayrollName;LegislativeDataGroupId;effective payroll context | ID is accepted directly;otherwise exact name must return one compatible match in the selected LDG | PayrollId;PayrollName | Stop with a field-specific no-match, ambiguity, or LDG-compatibility result | BEXR.RESOLVE-PAYROLL | step | 8 | reference_lookup | resolved->BEXR.RESOLVE-CATEGORY;unresolved->RETURN-ISSUES | BEXR.RESOLVE-CONSOLIDATION-GROUP | stop | Payroll context is required or supplied |
| resolve_report_category | A Category is supplied | Category code or display value | Category is not included in this requested import; direct lookup is not required;repository evidence names BalanceDefinitionUI_HcmLookupPVO | Lookup code;meaning;active status | Code is accepted only when confirmed;otherwise display value must return exactly one allowed code | Category;CategoryMeaning | Stop with a field-specific no-match or ambiguity result | BEXR.RESOLVE-CATEGORY | step | 9 | reference_lookup | resolved->BEXR.EVALUATE-BALANCE-EXCEPTION;unresolved->RETURN-ISSUES | BEXR.RESOLVE-PAYROLL | stop | Category is supplied |
| evaluate_balance_exception_for_fsm | Included Balance Exceptions are supplied | UI-supplied exception name;selected LegislativeDataGroupId;LegislationCode | Use the shared REST client with the contract below; do not use an existing-report or LDG-owned FSM export | BalExceptionId;BaseBalExceptionName;BalExceptionName;BalanceName;DimensionName;LegislativeDataGroupId;LegislationCode;seed/shared applicability | Exactly one exact-name match that is LDG-owned or seeded/shared and compatible with the target legislation | BalExceptionId;BaseBalExceptionName;resolution provenance;FSM child binding | Stop on no match, ambiguity, incompatible legislation, or duplicate selection | BEXR.EVALUATE-BALANCE-EXCEPTION | step | 10 | reference_lookup | resolved->BEXR.APPLY-BASE-NAME-DEFAULT;not_required->BEXR.VERIFY-FSM-TEMPLATE;unresolved->RETURN-ISSUES | BEXR.RESOLVE-CATEGORY | stop | Evaluate supplied entries only; omitted or empty membership returns not_required without an exception lookup |
| verify_report_task_template_export | FSM import is requested | Task code PAY_MANAGE_BALANCE_EXCEPTION_REPORTS;source/target environment | POST /fscmRestApi/resources/11.13.18.05/setupTaskCSVTemplateExports and documented status retrieval;exact current response schema is not required for the name-based FSM import until template export is captured | Process ID;FileContent;ProcessLog;ZIP filename;SHA-256 hash;CSV headers | Confirm task code, current release, successful process, and task-specific ZIP;reject the adjacent Balance Exceptions task template | Template ZIP hash;CSV schema;process status;ProcessLog | Stop if unavailable, failed, ambiguous, or not task-specific | BEXR.VERIFY-FSM-TEMPLATE | step | 11 | reference_lookup | verified->BEXR.APPLY-BASE-NAME-DEFAULT;not_required->BEXR.APPLY-BASE-NAME-DEFAULT;unresolved->RETURN-ISSUES | BEXR.EVALUATE-BALANCE-EXCEPTION | stop | FSM import is requested |

## Lookup Execution Rules

## Balance Exception Resolver Contract

This resource is the shipped resolver specification. It replaces the former
pillar-local helper script.

When `BEXR.EVALUATE-BALANCE-EXCEPTION` applies, use the workflow-approved
shared REST client with a read-only `GET` and retain the response as redacted
project validation evidence:

```text
Endpoint: /hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery
Header: REST-Framework-Version=9
finder: findByWord;PayRestName=BalanceExceptionUI_BalanceExceptionVO,
  DisplayAttributes=BalExceptionId||DefinedBalanceId||BalExceptionName||ComparisonType||ComparisonValue||BalanceGroupId||BalanceGroupName||BalanceTypeId||BalanceName||DimensionName||VarianceType||FormulaId||VarianceOperator||VarianceValue||SeverityLevel||LegislativeDataGroupId||CreatedBy||CreationDate||LastUpdatedBy||LastUpdateDate,
  AdditionalViewCriteria=searchCriteria,
  ParameterKeys=pLegislativeDataGroupId||pLegislationCode,
  ParameterValues={resolved LDG ID}||{legislation code}
limit: 500
onlyData: true
orderBy: BalExceptionName
```

Evaluate only exact, case-sensitive `BalExceptionName` matches. A match is
eligible when either:

- `LegislativeDataGroupId` equals the resolved target LDG ID (`ldg_owned`); or
- `LegislativeDataGroupId` is empty and `CreatedBy` is
  `SEED_DATA_FROM_APPLICATION` (`seeded_shared`).

Require exactly one eligible match and a nonblank `BalExceptionId`. Record
`BaseBalExceptionName` as the returned `BalExceptionName`, the internal
`BalExceptionId`, the binding type, source LDG ID, balance name, and dimension
as validation provenance. Emit the name as the FSM child natural key and the
resolved ID only in the importer binding field. If an exact case-insensitive
candidate exists but there is no exact-case eligible match, report that as a
case mismatch; otherwise stop for zero or multiple eligible matches. Never ask
the user to provide `BalExceptionId`.

| Situation | What Happens |
|---|---|
| A valid identifier/code is supplied | Retain it and its returned display value;do not perform another lookup solely for display when a denormalized name is already returned. |
| Only a display value is supplied | Require exactly one authoritative match and retain both identifier/code and display value. |
| The selected exception is seeded/shared | Evaluate name and legislation applicability independently of LDG-owned export rows. Retain its seeded/shared provenance and use the evaluator's FSM child binding; never ask the user for `BalExceptionId`. |
| A lookup is undocumented or target-pod evidence is absent | Keep the contract as not required for the name-based FSM import and stop before planning a live operation. Do not use an undocumented UI endpoint as a production API. |
| A reference cannot be resolved for display | Render Unresolved (ID/Code: value);do not invent a display name. |

## Minimum Release Lookup Source

- Developer instruction: all Payroll Balances tasks require 11.13.27.01.0 or later.
- Release-discovery contract: shared/baseline-assessment/topology-manager/environment-info/references/evironment_info.md. Use the declared core REST client directly for this preflight, without invoking the separately release-gated environment-info skill.

For empty report creation, BEXR.EVALUATE-BALANCE-EXCEPTION returns
`not_required` without a live exception lookup and proceeds to
`BEXR.VERIFY-FSM-TEMPLATE`. Keep template, report identity, release and approval
gates active. Do not create a child record for an empty membership list.
