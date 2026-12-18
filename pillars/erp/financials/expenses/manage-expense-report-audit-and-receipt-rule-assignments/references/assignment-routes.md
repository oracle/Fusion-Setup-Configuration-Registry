# Assignment family routes

The exact task retains its deployed code and display name. Its UI groups four
families. Receipt and notification share `RECEIPT`; there is no independent
notification assignment in the reviewed UI model. The task's native CSV package
contains receipt objects only. Route other families to their owning task;
never inject their files into the receipt task archive.

| UI group | Entity type | Owning task code | Assignment object | Parent XML |
|---|---|---|---|---|
| Expense Report Audit Selection Rule | AUDIT_RULE | EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULES | ORA_EXM_AUDIT_RULE_ASSIGN | EXM_AUDIT_RULE.xml |
| Expense Template and Type Selection Rule | EXPENSE_TYPE | EXM_MANAGE_AUDIT_RULES_BY_TEMPLATES_AND_TYPES | ORA_EXM_EXPENSE_TYPE_AUDIT_RULE_SET_ASSIGN | EXM_TEMPLATE_TYPE_AUDIT_RULE.xml |
| Audit List Rule | AUDIT_LIST | EXM_MANAGE_EXPENSE_AUDIT_LIST_RULES | ORA_EXM_AUDIT_LIST_RULE_ASSIGN | EXM_AUDIT_LIST_RULE.xml |
| Receipt and Notification Rule | RECEIPT | EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENTS | ORA_EXM_RCPT_MANAGEMENT_RULE_ASSIGN | EXM_RCPT_MANAGEMENT_RULE.xml |

These associations and XML paths are source qualified. Completed owning-task
templates and baselines also establish their native archive structures in
`assignment-family-contracts.json`; they do not prove successful import.
Before package authoring, obtain each
owning task's exact current template and baseline through
`shared.setup-export.task-level-export`, with its immediate approval gate.
All three additional tasks have CSV support Y in the repository release catalog.
Audit selection also has an ORA-prefixed source association; it is a distinct
task, not a runtime alias or permission to substitute a task code.

The first three seed child keys use parent `Name`, `BuName`, and
`EffectiveStartDate`. Receipt uses parent `RuleName` instead of `Name`.
All use the shared entity identity OrgId, RuleSetType, EffectiveStartDate.
Template/type rule roots additionally declare BuName in their seed key. Preserve
their rule-definition children, roots, and BU relationships; assignment scope
does not authorize template/type definition changes. Validate actual headers,
XML paths and key mapping from each downloaded template before serialization.

Audit-selection and template/type packages both carry the two assignment CSVs.
Do not batch independently prepared full packages from one starting baseline:
the later package can restore the earlier family's old values. After a change
to either family, obtain and reconcile a fresh owning-task baseline before
preparing the other package. The route planner reports overlapping assignment
members without expanding the requested mutation scope.

## Read-only history qualification workflow

This is an explicitly selected UI assessment route, not a direct PVO/API call or
an alternate import route. Use it only for exact requested Business Units in
the selected environment. The source path is qualified; deployed observation
and complete enumeration are required before it can supply a history receipt.

1. Confirm the selected environment's HTTPS origin and signed-in identity. Open
   a separate Fusion tab through the normal application navigation. Leave any
   unrelated or unfinished edit untouched. Stop for sign-in when required.
2. In Setup and Maintenance, open this exact FSM task. Locate the exact current
   request BU. The summary table displays currently effective rules only: it
   is not history and its blank columns do not prove absence of assignments.
3. Follow that BU's link to its assignment detail page. Confirm the BU in the
   detail heading and capture all four family headings. Do not add rows, change
   dropdowns/dates, save, or invoke a mutation during this read.
4. Enumerate every row of each family, including ended and future rows. Capture
   rule name, start and end dates, actual UI date format, row count and pagination
   evidence. The binding range is 11, not an upper bound on history. Scroll or
   page to the verified end of every table. A partial DOM or screenshot is not
   complete-history evidence. Distinguish "no data" from access denied/loading.
5. Persist redacted UI observations, environment/identity, capture time, exact BU,
   family inventory, all observed records, and enumeration evidence in the
   project. Reconcile current/future rows against their fresh owning-task export.
   Explain every difference before overlap clearance. Do not fabricate hidden
   IDs or assert unrestricted tenant visibility.
6. Exit with Cancel after the read; never save to leave the page. If any filter,
   inaccessible row, unexplained mismatch, pending edit, or incomplete pagination
   remains, report history as unverified and stop the dependent package preview.

The source detail VOs join assignment, parent and BU by type without a fixed
end-date predicate. Their optional CurrentAssignmentCriteria is not selected by
the reviewed AM usages, detail page bindings or initialization method. BU view
links join OrgId only. This establishes a candidate full-history UI contract for
the selected BU, not deleted/orphaned data visibility or deployed equivalence.
The summary BU view is MOAC secured with
`EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULE_DATA`; access to another BU must not be
inferred from a basic active-BU LOV result.

## Evidence anchors

Indexed source: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. Exact URLs, extracted source
and reviewed lines remain in the project source register, not customer files.

- SetupTaskBusinessObjectSD.xml: 2329–2348, 2549–2578, 2609–2623.
- SetupBusinessObjectSD.xml: assignment blocks 32703–32934, 33691–33806;
  template/type root 33807–33893.
- BURuleAssignmentsVO.xml: 23–40 (MOAC and current-only summary), 163–182.
- RuleAssignment.jsff and RuleAssignmentPageDef.xml: four detail tables,
  empty search criteria and range size 11.
- AuditRuleAssignmentAM.xml: 22–65 (usages and BU links);
  AuditRuleAssignmentAMImpl.java: 50–69 (initialization).
- AuditRuleAssignmentVO.xml, AuditListAssignmentVO.xml,
  ExpTypeRuleAssignmentVO.xml, RcptNotifRuleAssignmentVO.xml and their four
  BURuleAssign view links: type-specific base queries and BU-only linkage.

Governed Data Loader still owns immutable preview, approval, submission and job
monitoring after all preparation gates. This history-read route authorizes no
import, direct service mutation, or UI save.

## Task launch access

The reviewed Payables jazn-data.xml permission set
`EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENT_PRIV` (Manage Expense Audit and Receipt
Rule Assignment) grants `view` on ManageRuleAssignmentTF. It is distinct from
both audit-selection-rule maintenance and receipt-service maintenance. A disabled
task link in a signed-in UI blocks this history read before BU selection; it is
not evidence of an empty BU or absent history. Persist the disabled-link state,
then route access investigation to the Security Console workflow. Never grant
this privilege automatically: it enables assignment maintenance, not just reads.

Report unavailable access as an environment prerequisite for the customer's
security administrator. Role provisioning, privilege changes and security
synchronization are outside this expense-assignment skill. Keep any separately
authorized environment remediation and its evidence in the project workspace.
Verify actual task access before resuming history capture; source grants or
administrative completion alone are not successful history reads.

## Separate uncommitted selector assessment

For developer qualification of workbook choices, finish and exit the history
read first. In a separate preparation step, reopen the exact BU detail, record
the existing rows, and expose one blank new row in each assignment section.
Capture every option of its Name selector without selecting a rule or entering
dates. Record environment, signed-in identity, BU, capture time, family heading,
exact option labels and disabled state, and the complete raw UI snapshot under
the active project. The empty option is not a business default. Native select
option values can be row indexes; never treat them as Fusion rule identifiers.
Exit with Cancel, reopen the detail, and verify the original row inventory and
values remain unchanged. Do not Save, delete existing rows, or use this
assessment as an import execution route.

`reference_checks.crosscheck_rule_choices` accepts a normalized capture with
`environment`, `business_unit`, `ui_sha256` and all four `families`. Each family
contains Boolean `complete` and `options` entries with exact `name` and Boolean
`enabled`. Bind `ui_sha256` to the supplied raw UI bytes. Pass compatible
`fsm_snapshot.read_snapshot` results for every family. Each enabled nonempty
label must match one native parent; template/type roots must also match the
exact BU. Store the returned names and baseline hashes with the raw evidence.
Keep significant surrounding spaces in actual rule names. Compare exact UI
option text with exact native parent names; do not trim, reject a valid name
solely for spaces, or merge it with a distinct unspaced name. Whitespace-only
names, control characters and duplicate exact labels remain errors.
No capture, rule list or environment choice is cached between customer requests.

This local cross-check does not authenticate the capture's origin, decide its
freshness, retrieve reference data, or certify history/import readiness. The
owning workflow must retain and review the UI provenance and refresh the native
baseline. The developer selected these workflow-verified UI/export observations as
named local task-context authority. Runtime capture and reconciliation remain
required before any customer package preview; no public composite API is claimed.

## History evidence consistency check

Saved dates must have unambiguous full-year provenance before normalization.
Never apply a two-digit-year pivot to displayed history. A unique exact native
row with full dates can resolve its corresponding UI row; it cannot supply
dates for ended rows omitted by exports. If the UI exposes only two-digit years,
require a verified four-digit-year display (for example, the user's General
Preferences: Regional Date Format) and recapture before claiming complete
normalized history. Changing a user's preference is a separate environment
action with its own concrete approval, not permission to edit assignments.
Retain the original preference and restore it after an approved temporary change.

For `reference_checks.crosscheck_assignment_history`, normalize an actual history
assessment into a receipt with `request_id`, `environment`, `business_unit`,
`business_unit_id`, timezone-qualified `captured_at`, `ui_sha256`, and a
`families` object containing exactly the four entity types above. Each family
contains normalized `records`, integer `row_count`, `complete: true`,
`has_more: false`, `filters_active: false`, and `loading: false`. Populate these
facts only after the declared UI enumeration; they are not defaults for missing
evidence. Retain the original UI bytes and normalization evidence in the project.

Pass the current workflow request ID, request start time, check time, verified
BU identity, raw UI bytes and four validated `read_snapshot` results. Observation
must fall inside that explicit current-request interval; this does not authorize
reusing an earlier request's answers or history. Every retained native assignment
for the selected BU/type must match one captured identity, rule and date range.
Additional ended history rows are retained because exports may omit them. Never
silently drop a mismatched native row or replace the UI inventory with an export.

The result establishes local enumeration/baseline consistency only. The workflow
still owns capture authenticity, complete visible enumeration, source date
normalization, baseline freshness, rule eligibility and import approval. The
helper performs no I/O and cannot replace the live capture workflow.

## Qualification and asynchronous UI responses

The four owning import routes passed Create and end-date Edit on the releases
in live-qualification.json, with terminal success, saved UI values and native
post-import preservation checks. Detail UI observations included historical
ended rows omitted by export, current rows and new future rows. Evidence from
nonproduction tests remains in the project, never in customer templates.

After Add Row, wait for the new blank Name selector to appear and verify the
updated family row inventory before continuing. Existing future assignments
already have editable selectors, so waiting for any Name selector is insufficient.
Enumerate exactly one new blank selector per family; an empty or partial capture
fails. Do not select any option. Cancel and reopen must reproduce the original
saved inventory. Keep a failed capture as diagnostics rather than treating it
as an empty rule list.
