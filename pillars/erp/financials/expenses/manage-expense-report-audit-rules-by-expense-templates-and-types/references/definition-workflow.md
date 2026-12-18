# Template/type rule definitions

Task: Manage Expense Report Audit Rules by Expense Templates and Types.
Code: EXM_MANAGE_AUDIT_RULES_BY_TEMPLATES_AND_TYPES.
Definition mode and assignment mode are separate mutation requests.

## Field contract

| UI field | Input field | Create | Edit |
|---|---|---|---|
| Name | Name | Required literal text, at most 60 characters; globally unique rule-set Name | Exact saved key; rename unsupported |
| Business Unit | BuName | Required exact active target choice | Exact saved key; moving unsupported |
| Description | Description | Optional literal text, at most 240 characters | Nonblank replaces; blank preserves |
| Rule Set Name | ExpRuleSetName | Existing parent or parent explicitly created in this request | Exact saved parent |
| Expense Template | ExpTemplateName | Required current choice for the parent BU | Exact saved key |
| Expense Type | ExpTypeName | Optional current type within the selected template; blank means template-only | Exact saved key, including blank |
| Currency | CurrencyCode | Required enabled monetary currency | Nonblank replaces; blank preserves |
| Amount | Amount | Required finite number greater than zero | Nonblank replaces; blank preserves |
| Cumulative Amount | CumulativeAmount | Optional finite number greater than zero; requires Period | Nonblank replaces; blank preserves |
| Period | Period | Current UI meaning or unique code from EXM_AUD_EXP_TYPE_PERIOD; requires Cumulative Amount | Exact saved key; changing or clearing unsupported |

Every row requires Operation = Create or Edit. A criterion key is parent
Name/BU plus template/type/period. The entity/import service resolves parent
Name globally; do not create the same Name in another BU. No fuzzy/case-folded
matches. No defaults are invented: although Fusion UI can initialize currency
from BU functional currency, intake requires an explicit verified currency.

## Current-request reference authority

The developer explicitly approved verified current-request UI/export evidence
for definitions. This is an assisted collection route, not a public-provider API.
Before collection, validate target origin and account through Core authentication,
record request start and selected environment, and confirm the exact task is in
the customer's scope. Read active BUs through the governed Core reference-data
service and preserve complete pagination/flags. Do not infer BU eligibility from
a label in an export.

The selected Core REST read contracts are GET
/fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV with exact safely quoted
BusinessUnitName, fields BusinessUnitId,BusinessUnitName,ActiveFlag;
GET /fscmRestApi/resources/11.13.18.05/currenciesLOV with finder
CurrencyCodeAllRowsFinder and fields CurrencyCode,Name,CurrencyFlag,EnabledFlag;
and the Apps Common Lookups standard route GET
/fscmRestApi/resources/11.13.18.05/standardLookups/EXM_AUD_EXP_TYPE_PERIOD/child/lookupCodes.
Use REST-Framework-Version 9, onlyData=true and complete limit/offset pages
until hasMore=false. Require exact positive BU ID and ActiveFlag=true, currency
flags Y/Y and enabled current period codes. Match period meanings to current UI.
If the declared lookup category is unavailable, stop with its diagnostic rather
than silently switching providers or guessing codes. No implicit privilege grants.

In the FSM task, fully enumerate visible rule sets across its search/filter
scope, recording exact Name/BU and whether each is Edit or View-only. Inspect
selectors on an unsaved Create detail page: current templates for each selected
BU, types for each template, currencies and period meanings. Record complete
lists and exact dependencies, then cancel without saving. Do not use UI indexes
as IDs or mutate setup to discover choices. Preserve raw UI captures and Core
responses outside commits. If the UI cannot enumerate complete choices or scope,
stop rather than mark the observation complete. Do not infer Edit eligibility
from a partial assignment export; the UI assignment-status rule is authoritative.

Build reference evidence with schema_version 1.0, status verified, environment,
request_id, captured_at (timezone), complete true, ui_sha256 of exact raw capture
bytes, and baseline_sha256 of the fresh native ZIP. Collections:

- business_units: name and active boolean, backed by the complete Core read.
- templates: business_unit, name and exact eligible types list from current UI.
- currencies: code, name, enabled and currency booleans verified by Core flags.
- periods: code and meaning from EXM_AUD_EXP_TYPE_PERIOD via the declared Core
  standard lookup service, matched against the UI. Missing codes block packaging.
- rule_sets: name, business_unit and edit_allowed boolean from current UI.

`reference_catalog.catalog` verifies current-request, same-environment hashes,
structure and freshness (one hour). It cannot authenticate the origin of files;
the governed collector must verify that origin before creating evidence. A
failed/partial lookup is unavailable evidence, not proof of an invalid value.
Reconcile full visible native parent inventory with captured UI rule sets. Any
scope mismatch requires fresh complete captures, never silent filtering.

## Package preparation and import

New rule sets require staged execution. Validate the entire source first,
including every criterion and missing-input/reference question. Prepare a
header-only model containing new `rule_sets` and no `rules`; obtain Core approval,
submit once and verify the saved headers. Refresh the full native baseline and
UI edit eligibility, then prepare a criteria-only model for those saved parents.
Existing-parent criterion Create and saved-record Edit keep their exact-key
contracts. Every stage uses its own immutable candidate and Core approval.
Do not load a combined new-parent/criteria package: live 11.13.27.04.0 testing
returned `ExpenseTemplateId` required for its new children; header-first then
saved-parent criteria Create succeeded. The reviewed importer resolves template
keys using the parent row's OrgId before its final XML read. Deployed-source
parity and a server repair have not been established. Preserve the failed test,
and retain the qualification gate rather than claiming general release readiness.

1. Obtain explicit current task-level template and setup export approval; use the
   shared task-level export client. Validate target/release/process metadata and
   all native headers/relationships through the sibling's public read_snapshot.
2. Map literal CSV or the combined Audit Rules workbook, retain original evidence,
   collect all missing required inputs together and confirm exact key matches.
3. Reconcile using current reference evidence and baseline. Create collisions,
   duplicate/conflicting rows, View-only rules and unsupported operations fail.
4. Run prepare_definitions.py with project-root, model, template, baseline,
   references, raw-ui, environment, request-id, request-started-at and a new output
   ZIP path; first use --dry-run. Inputs and outputs stay inside the active project.
5. Only ORA_EXM_EXPENSE_TYPE_RULE_SET.csv and EXM_EXPENSE_TYPE_RULE.csv may change.
   Preserve exact baseline member list and metadata. Preserve all unrelated
   member bytes, assignment CSVs, existing audit columns and unrelated row values.
   Parent keys are BuName/Name; child parent references include both. Never add
   internal IDs, guessed metadata, assignments or selection-rule mutations.
6. New audit cells are blank candidate values, not certified defaults. Normal
   customer import blocks until definition Create/Edit is qualified on the actual
   target release. A narrowly approved nonproduction qualification waiver is
   request-specific and never reused as customer readiness.
7. Use active same-target Run Book and shared validators, then Core Data Loader
   final immutable artifact preview/approval. Never submit through this helper.
   Record returned IDs immediately, monitor known jobs without resubmission,
   retrieve available failure logs and disclose partial/uncertain results.
8. Verify saved Create/Edit fields in FSM UI; export again after import and
   compare all unrelated members/rows and assignments with the full baseline.
   Test Edit against a saved existing row in a fresh request/baseline. A single
   package cannot create and subsequently edit the same alternate key.

Reopen the task from a fresh Setup context for post-import UI verification.
An already open task can retain a stale parent Description while its child
criteria refresh. Crosscheck any discrepancy against the native post-import
export before classifying it as a failed save; never fix it by saving cached UI
values over the imported record.

## Customer workbook — peer Expenses grid

Use one **Audit Rules** worksheet matching the user-selected
**Expense-Audit-List-Rules-Updated.xlsx**: Arial 11, left-aligned wrapped grey
headers, white/light-grey alternating input rows and thin light-grey (#D9D9D9) borders around every header and input cell in A2:J32.
Keep row 1 blank and marked field labels on row 2. Do not add section-heading
bands, blue form panels, separate action
tabs, title/environment banners, introductory prose or input hints. The user's
no-introductory-suggestions preference supersedes peers' instruction lines.

Each input row is a complete independent entry. Repeat Action, Name, Business
Unit and Description on every criterion row, followed by Expense Template,
Expense Type, Currency, Amount, Cumulative Amount and Period. Do not merge input
cells or infer missing values from a preceding row. Accept up to 500 entries.
Identical parent instructions for the same exact Name/Business Unit reconcile
once; conflicting actions/descriptions fail. The retained rule_rows argument is
legacy API compatibility only and never merges new inputs. Previous merged or
Operation-header layouts remain readable through their explicit legacy contract.
Reject concealed values, overlapping merges and unsupported ranges before mapping.

Create creates a new rule and listed criteria. Edit updates exact saved rule
and criterion keys; blank mutable cells preserve saved values. An unmatched
Edit key never becomes Create. Mixed actions retain the explicit CSV or legacy
route. Keep all qualification, exact reference/key, datatype, dependency,
duplicate and native-package checks unchanged. Previous unmerged grouped,
eleven-column, two-tab and complete form workbooks remain readable.

Use the peer Audit List Rules asset's compact row sizing: 26-point blank first
row and 40-point field-header and input rows, A:J widths 12, 25, 28, 34, 34, 24, 34, 34, 34, 34,
100% zoom and no frozen panes. Initially format 30 input rows.
Keep dropdowns and error highlighting through row 502. Blank input is
valid until a rule/criterion is started. Required markers distinguish Create
Currency/Amount and Period with Cumulative Amount. Dependent dropdowns follow
the current BU and template, using project-bound live choices. Retain hidden
context formulas only for Excel choices/errors; intake does not trust them.
ReferenceData stays very hidden. The blank authoring asset contains no customer
values or reference choices. Internal compatibility assets retain previous
layout/style contracts; current generation always uses the peer grid.

Keep mergeCells before conditionalFormatting before dataValidations in native
XML and verify package relationships and actual saved values with strict OPC
import. Tolerant XLSX loading alone is insufficient. Generator and reader
changes perform no external calls, security changes or imports.
Preserve namespace declarations referenced by mc:Ignorable and mc:Choice Requires
through scripts/workbook_xml.py; ElementTree otherwise drops unused declarations
while leaving prefix-valued attributes behind. Confirm native Excel opening when
repairing an opening failure; never claim success from ZIP/XML parsing alone.

## Source boundaries

Contracts were reviewed against the 26D CodeSearch index
FUSIONAPPS_11.13.26.10.0_LINUX.X64, updated 2 December 2026:
ExpTypeRuleSetEO, ExpTypeRuleEO, setup ExpTypeRuleVO, ExpTypeRuleSet.jsff,
ExpenseTypeBean, AuditSetupBean, AuditRuleAMImpl and
ExpenseReportAuditRuleServiceAMImpl. These establish lengths, mandatory UI
Amount/Currency, positive values, cumulative-period dependency, alternate keys,
View-only assignment behavior and portable-name import resolution. Private source
captures remain only in the project. This review does not establish deployed
release compatibility or server import success.

Public Oracle documentation verified for 26D:
https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/how-you-set-up-expense-report-auditing.html
It documents template/type auditing and cumulative periods. Deployment-specific
choices, numeric limits beyond the verified contract and live acceptance must
be established on the selected target; do not invent them.
