# Input Validation

Select `create` or `update` from user intent. Unknown or ambiguous intent
returns invalid with a precise clarification.

Exception membership is optional when creating a report definition. Report name
and LDG are sufficient business inputs for an empty report. Do not ask for an
exception merely because none was supplied. Skip exception identity, duplicate
membership and child-binding checks when the list is omitted or empty. For FSM,
prepare the parent only; keep any template-required child CSV header-only and
do not invent a placeholder child row. An update that omits membership leaves
existing membership unchanged; do not interpret omission as a request to clear it.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Report identity | BalExcepReportName | Stop with a field-specific missing-value result | Supply a nonblank report name | Create, update, export, or import preparation | |
| Legislative context | LegislativeDataGroupId, or an LDG display name | Stop with a field-specific missing-value result | Supply an ID or resolve an exact display-name match | All report-definition work | resolve_ldg_by_exact_name |
| Optional included exceptions | Zero or more UI display names | Continue report creation with no memberships; do not request an exception or block preparation | When entries are supplied, evaluate each exact name for FSM against the selected LDG and legislation context; do not require user-supplied IDs | Only when included exceptions are supplied | evaluate_balance_exception_for_fsm |
| Optional definition restrictions | ConsolidationSetId and/or PayrollId only when a restriction is intended | Do not require either restriction; when omitted in an FSM CSV, encode identifier columns as `#null` | Supply an ID or resolve an exact name only when a restriction is intended | Create, update, export, or import preparation | |
| FSM import artifact | Task-specific template/export ZIP, immutable import ZIP, and SHA-256 hash | Block import preparation or submission | Obtain a current template export for PAY_MANAGE_BALANCE_EXCEPTION_REPORTS and inspect its schema | FSM import | verify_report_task_template_export |
| FSM child relationship | `PAY_EXCEPTION_REPORT_SUFFIX.ViewInstanceName` and `GroupingKey` | Stop before import when the child uses a parent view instance or parent grouping key | Use `BalanceExceptionReportEntryMigration`; form `GroupingKey` as `BaseBalExceptionName,LegislativeDataGroupName,BalExcepReportName` | FSM import with one or more included exceptions | verify_report_task_template_export |
| Optional FSM foreign keys | `PAY_EXCEPTION_REPORT_GROUP.ConsolidationSetId` and `PayrollId` | Do not require either foreign key. Stop only when an unrestricted report leaves its omitted identifier as an empty CSV field | Keep display-name columns blank and encode each omitted identifier as `#null`, matching a current task data export | FSM import with no Payroll or Consolidation Group restriction | verify_report_task_template_export |
| Included-exception identity | An exact UI-supplied `BaseBalExceptionName` | Stop before import if the workflow cannot evaluate a usable FSM binding in the report LDG and legislation context | Evaluate the name as LDG-owned or compatible seeded/shared, and retain the evaluator's FSM child binding while using the canonical name-based child CSV row | FSM import with one or more included exceptions | evaluate_balance_exception_for_fsm |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| An LDG name is supplied | Exactly one match is required | Retain LegislativeDataGroupId and LegislationCode;otherwise stop | resolve_ldg_by_exact_name |
| A Payroll or Consolidation Group restriction is supplied | The reference must resolve in the selected LDG | Stop on no match, many matches, or incompatible context | |
| A Balance Exception is supplied | Every entry must evaluate to an LDG-owned or compatible seeded/shared FSM binding, and duplicates are rejected | Stop on no match, many matches, incompatible legislation, or duplicate selection | evaluate_balance_exception_for_fsm |
| FSM import is requested | Current task template and target-pod evidence must be available | Stop until the task-specific template/export evidence is captured | verify_report_task_template_export |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exception Report Name is nonblank | Reject missing, non-text, empty or whitespace-only names. Apply the name-length gate below before the operation/identity gate. | Create, update or import preparation | |
| Report display and base names are at most 80 characters | Reject overlength BalExcepReportName and supplied/defaulted BaseBalExcepReportName; report actual length and maximum without truncation | Create, update or import preparation | |
| Category is a valid lookup code | Store the code rather than the display meaning;stop if the authoritative code cannot be confirmed. | Category is supplied | resolve_report_category |
| Child relationship is preserved | Keep each included exception associated with its parent report and BalExceptionId;do not merge entries across reports. | Import or maintenance preparation | |
| FSM child view and key are exact | Require `BalanceExceptionReportEntryMigration` for the child. Its grouping key begins with the included exception name, followed by LDG and report name; do not reuse the parent `BalanceExceptionReportMigration` view or `BalExcepReportName,LDG` key. | FSM import preparation | |
| Optional unrestricted foreign keys use the FSM null sentinel | Payroll and Consolidation Group remain optional. When neither restriction is requested, leave `PayrollName` and `ConsolidationSetName` empty, but set `PayrollId` and `ConsolidationSetId` to `#null`. Empty identifier fields can be treated as unresolved foreign keys. | FSM import preparation | |
| Included exception evaluates for the FSM report context | Evaluate the user-provided UI name as LDG-owned or compatible seeded/shared before preparation. Do not reject a seeded exception solely because an LDG-owned FSM export omits it, or use an existing report as its lookup source. The canonical CSV row retains `BaseBalExceptionName`; apply the evaluator's `BalExceptionId` binding only when the target importer requires it. | FSM import preparation | evaluate_balance_exception_for_fsm |
| Read-only display values are not identifiers | Do not substitute names, audit values, comparison values, or variance values for IDs or codes. | Read, export, import, or maintenance preparation | |

## Report Name-Length Gate

The report UI captured in BalExceptionReport_Search_CRUD.har has
`oj-input-text id="ber-details-reportName"` with `length.max="80"`.
Enforce this report-specific limit locally; do not depend on the browser control
or on eventual import acceptance. The source HAR is development evidence, not
a runtime dependency or a file to request from users.

- Validate the exact supplied `BalExcepReportName` and any explicit
  `BaseBalExcepReportName`. When the base name is defaulted from the display
  name, it must pass the same gate. Do not trim, normalize, truncate or silently
  rename to make a value pass. Count Unicode code points consistently (Python
  `len(name)` or JavaScript `Array.from(name).length`); this is the skill counting
  convention, not a claim about unverified backend byte/UTF-16 semantics.
- Perform the gate at `BEXR.VALIDATE-REQUEST`, after the existing release gate
  and before report identity export, creation-only reference lookups, FSM source
  or ZIP preparation, validation-success preview, upload approval or submission.
  Invalid names return `invalid` and follow `RETURN-ISSUES` immediately.
- For supplied native FSM sources, use the Data Loader session's captured
  records/native sources, never reread session files. Validate every parent
  `PAY_EXCEPTION_REPORT_GROUP` display/base report name and populated child
  `PAY_EXCEPTION_REPORT_GROUP.BaseBalExcepReportName`,
  `PAY_EXCEPTION_REPORT_GROUP.BalExcepReportName` and `BalExcepReportName`
  reference. Require those references to match the validated parent. Identify
  the member, row and field on failure. Do not apply the report-name limit to
  an entire composite `GroupingKey` or to unrelated exception/LDG names.
- Preserve valid input choices while asking for the corrected name. Follow-up
  changes to exception membership do not resolve an invalid retained report
  name. Generic upload approval cannot override the gate. A corrected name
  requires fresh identity checks and a fresh load session/approval when a
  pending session already exists.
- Return actionable guidance: `Balance Exception Report Name contains 87
  characters. The maximum is 80. Please provide a name of 80 characters or
  fewer.` Substitute the measured length and identify the base-name field when
  that is the invalid value. Do not label a package validated while this fails.
- This is a create/update/import gate. Keep exact names unchanged for read-only
  existence searches; do not apply a creation-length restriction to a search.

Validation scenarios: 79 and 80 characters pass this length gate; 81 and the
reported 87-character name fail. Blank/non-text values fail. Cover an overlength
explicit base name, defaulted base name, mismatched/overlength child references,
spaces, Unicode and a membership-only follow-up retaining an invalid name.
Passing length does not establish identity uniqueness or other prerequisites.

## Operation and Report Identity Gate

Treat the full supplied LDG name as an indivisible exact identity. Retain the
original name alongside its resolved ID and legislation; reject ambiguous,
missing or conflicting matches without substituting another LDG. Do not infer
LDG availability or access from an application UI scope selector. A user change
of LDG invalidates previous identity/reference evidence and pending approval.

FSM can successfully reapply or update an existing report.
Classify the user's intent as create or update before package preparation;
do not interpret upload approval as permission to change an existing report.

After release eligibility and structural input validation, evaluate
`BEXR.CHECK-REPORT-IDENTITY` before further creation preparation:

- Bind evidence to the exact target pod and selected LDG. Check the exact
  `BalExcepReportName` and effective `BaseBalExcepReportName` (defaulting to
  the display name only when no base name was supplied) against existing reports.
  Confirm the returned report identity and LDG; a partial name match alone is
  insufficient. Do not assume case or whitespace normalization rules.
- Use the current report-task setup-data export identity lookup described in
  `ora_reference_lookups.md`, or a documented or target-verified read-only report lookup through the shared
  REST client. Verify its fields, LDG scoping, identity matching, and complete
  paging. If verification is unavailable or fails, return `blocked`; do not
  invent a route, treat a failed lookup as absence, or substitute the
  included-exception resolver. Template headers do not prove absence. Keep
  technical diagnostics internal; tell the user only: `I could not verify whether
  Balance Exception Report <name> already exists in <LDG>, so creation was not
  attempted.` Do not cite historical bugs as evidence of current existence.
- For create: one existing identity match returns `exists` and stops with
  only `Balance Exception Report <name> already exists in <LDG>, so I am not
  creating another report with the same name.` Do not include bug references,
  internal validation details, or an approval question. Do not silently update,
  rename, or resubmit it. No match
  permits `create_absent` only after complete successful paging for both identity
  checks. Multiple or conflicting matches return `blocked`.
- For explicit update: require one unambiguous existing report and return
  `update_exists`. Show the proposed changes before the normal Data Loader
  approval. A missing target returns `blocked`; do not silently create it.
- For supplied native FSM sources, apply the same operation and identity checks
  to captured parent records before approval. Reject duplicate parent identities
  within the batch; child exception membership is a separate validation.
- If the target, name, operation, or selected LDG changes, invalidate the evidence
  and revalidate. An expired session requires fresh validation and approval under
  the Data Loader contract. A successful load alone must not be described as
  creation of a new report.

Check existing-name create, absent-name create, the same name in another LDG,
display/base-name conflicts, duplicate parent rows, explicit update, missing
update target, lookup failure, ambiguous results, and incomplete paging.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEXR.VALIDATE-REQUEST | step | 3 | validate_input | valid->BEXR.CHECK-REPORT-IDENTITY;invalid->RETURN-ISSUES | BEXR.CHECK_RELEASE | stop | A Balance Exception Reports create or update request is received |
| BEXR.CHECK-REPORT-IDENTITY | decision | 4 | validate_input | create_absent->BEXR.CHECK-DEPENDENCIES;update_exists->BEXR.CHECK-DEPENDENCIES;not_required->BEXR.CHECK-DEPENDENCIES;exists->RETURN-ISSUES;blocked->RETURN-ISSUES | BEXR.VALIDATE-REQUEST | stop | Create or update preparation requires verified report identity evidence; other read-only operations pass through as not_required |
