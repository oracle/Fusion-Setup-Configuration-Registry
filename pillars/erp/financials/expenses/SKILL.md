---
skill_id: "erp.financials.expenses"
name: "Expenses Implementation Guidance"
description: "Routes Expenses setup work, including supplied EBS/Fusion assignment CSVs, audit-list-rule and profile CSVs, to the matching task skills."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "expenses_scope"
  - "expenses_requirements"
  - "ebs_profile_csv (optional)"
  - "source_bound_migration_decisions (optional)"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "ebs_profile_intake_report (when CSV supplied)"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENTS"
  - "EXM_MANAGE_AUDIT_RULES_BY_TEMPLATES_AND_TYPES"
  - "EXM_MANAGE_CONVERSION_RATES_AND_POLICIES"
  - "EXM_MANAGE_EXPENSE_FIELDS_BY_CATEGORY"
  - "EXM_MANAGE_EXPENSE_REPORT_TEMPLATES"
  - "EXM_MANAGE_EXPENSES_SYSTEM_OPTIONS"
  - "EXM_MANAGE_TAX_FIELDS"
  - "ORA_EXM_MANAGE_AUTO_SUBMISSION_AND_MATCHING_OPTIONS"
  - "ORA_EXM_MANAGE_POLICIES_BY_EXPENSE_CATEGORY"
  - "EXM_MANAGE_CORPORATE_CARD_PROGRAMS"
  - "EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES"
  - "EXM_MANAGE_CORPORATE_CARD_ISSUERS"
  - "EXM_MANAGE_AUDIT_LOOKUP_TYPES"
  - "EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES"
  - "EXM_MANAGE_MERCHANT_CATEGORY_CODES"
  - "EXM_MANAGE_MIS_INDUSTRY_CODES"
  - "EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING"
  - "EXM_MANAGE_DETAIL_TRANSACTION_CODES"
  - "EXM_MANAGE_CORPORATE_CARD_USAGE_POLICIES"
  - "EXM_MANAGE_CORPORATE_CARD_TRANSACTION_SUBMISSION_POLICIES"
  - "EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES"
  - "EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULES"
  - "EXM_MANAGE_EXPENSE_AUDIT_LIST_RULES"
  - "ORA_EXM_MANAGE_DELEGATIONS"
  - "EXM_MANAGE_RECEIPT_AND_NOTIFICATION_RULES"
  - "EXM_MANAGE_EMPLOYEE_MATCHING_RULES"
  - "ORA_EXM_MANAGE_PERSONAL_EXPENSE"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Optional local EBS profile intake report and token-usage log; no external calls."
required_privileges: []
---

# Expenses Implementation Guidance

## Purpose

Provides ERP Financials implementation guidance for the Expenses functional area.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs expenses setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Expenses` (`FIN_EXPENSES_DEPLOYED`)

## Setup Tasks

Route Business Unit audit or receipt rule assignment intent and CSV/XLSX
assignment records to [Manage Expense Report Audit and Receipt Rule Assignments](manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md).
Inspect BuName/Business Unit, RuleName/Name, RuleSetType and effective-date
headers together with actual record types. Receipt parent-reference headers
identify receipt assignments; use the assignment skill's four-family contracts
for other native signatures. Distinguish assignments from rule definitions;
ambiguous generic headers require supported mapping clarification. Customers
need not choose EBS or Fusion or re-enter complete CSV data into a workbook.


When a customer supplies CSV data and asks to find the suitable skill and
import it, inspect the headers and discriminating values locally. Do not ask
them to choose EBS or Fusion, infer the task from the filename, or ask them to
run an extraction query. `RULE_SET_ID`, `RULE_SET_NAME`, `RULE_SET_TYPE`, the
four audit criterion flags and `AUDIT_LIST` records identify
[Manage Expense Audit List Rules](manage-expense-audit-list-rules/SKILL.md).
Its task-local `manage-expense-audit-list-rules/scripts/ebs_intake.py --detect <csv>` confirms that signature
without environment calls. Follow its source-bound CSV mapping into the existing
FSM import workflow; a complete source needs no customer workbook re-entry.
Unmatched or ambiguous structures require another owning skill or a specific
mapping clarification, never a guessed import.

For EBS profile-option CSVs, first use the [shared Expenses profile intake](references/ebs-profile-migration.md)
and `scripts/ebs_profile_intake.py`. Account for every profile, retain unknown
profiles as explicit mapping questions, and route maintained mappings to their
owning task. Do not infer the task from the source filename. Scope, exclusions
and missing behavior choices require explicit user intent; technical mapping
evidence and the owning task's import gates remain separate requirements.

Persist EBS intake reports in an initialized project's artifacts directory.
The Expenses EBS artifact helper validates the workspace, refuses traversal and
symlinks, and publishes private complete JSON files without overwriting existing
evidence. Register the report and retain its core token-usage record before handoff.

1. [Manage Expense Fields by Category](manage-expense-fields-by-category/SKILL.md) (`EXM_MANAGE_EXPENSE_FIELDS_BY_CATEGORY`)
2. [Manage Expense Report Templates](manage-expense-report-templates/SKILL.md) (`EXM_MANAGE_EXPENSE_REPORT_TEMPLATES`)
3. [Manage Expenses System Options](manage-expenses-system-options/SKILL.md) (`EXM_MANAGE_EXPENSES_SYSTEM_OPTIONS`)
4. [Manage Tax Fields](manage-tax-fields/SKILL.md) (`EXM_MANAGE_TAX_FIELDS`)
5. [Manage Auto Submission and Matching Options](manage-auto-submission-and-matching-options/SKILL.md) (`ORA_EXM_MANAGE_AUTO_SUBMISSION_AND_MATCHING_OPTIONS`)
6. [Manage Conversion Rates and Policies](manage-conversion-rates-and-policies/SKILL.md) (`EXM_MANAGE_CONVERSION_RATES_AND_POLICIES`)
7. [Manage Policies by Expense Category](manage-policies-by-expense-category/SKILL.md) (`ORA_EXM_MANAGE_POLICIES_BY_EXPENSE_CATEGORY`)
8. [Manage Corporate Card Programs](manage-corporate-card-programs/SKILL.md) (`EXM_MANAGE_CORPORATE_CARD_PROGRAMS`)
9. [Manage Corporate Card Expense Types](manage-corporate-card-expense-types/SKILL.md) (`EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES`)
10. [Manage Corporate Card Issuers](manage-corporate-card-issuers/SKILL.md) (`EXM_MANAGE_CORPORATE_CARD_ISSUERS`)
11. [Manage Expense Report Auditing Lookup Types](manage-expense-report-auditing-lookup-types/SKILL.md) (`EXM_MANAGE_AUDIT_LOOKUP_TYPES`)
12. [Manage Standard Industrial Classification Codes](manage-standard-industrial-classification-codes/SKILL.md) (`EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES`)
13. [Manage Merchant Category Codes](manage-merchant-category-codes/SKILL.md) (`EXM_MANAGE_MERCHANT_CATEGORY_CODES`)
14. [Manage MIS Industry Codes](manage-mis-industry-codes/SKILL.md) (`EXM_MANAGE_MIS_INDUSTRY_CODES`)
15. [Manage Corporate Card Expense Types Mapping](manage-corporate-card-expense-types-mapping/SKILL.md) (`EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING`)
16. [Manage Corporate Card Issuer Product Codes](manage-corporate-card-issuer-product-codes/SKILL.md) (`EXM_MANAGE_DETAIL_TRANSACTION_CODES`)
17. [Manage Corporate Card Usage Policies](manage-corporate-card-usage-policies/SKILL.md) (`EXM_MANAGE_CORPORATE_CARD_USAGE_POLICIES`)
18. [Manage Corporate Card Transaction Submission Policies](manage-corporate-card-transaction-submission-policies/SKILL.md) (`EXM_MANAGE_CORPORATE_CARD_TRANSACTION_SUBMISSION_POLICIES`)
19. [Manage Corporate Card Expense Type Mapping Rules](manage-corporate-card-expense-type-mapping-rules/SKILL.md) (`EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES`)
20. [Manage Expense Report Audit Selection Rules](manage-expense-report-audit-selection-rules/SKILL.md) (`EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULES`)
21. [Manage Expense Audit List Rules](manage-expense-audit-list-rules/SKILL.md) (`EXM_MANAGE_EXPENSE_AUDIT_LIST_RULES`)
22. [Manage Expense Report Audit and Receipt Rule Assignments](manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md) (`EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENTS`)
23. [Manage Expense Report Audit Rules by Expense Templates and Types](manage-expense-report-audit-rules-by-expense-templates-and-types/SKILL.md) (`EXM_MANAGE_AUDIT_RULES_BY_TEMPLATES_AND_TYPES`)
24. [Manage Delegations](manage-delegations/SKILL.md) (`ORA_EXM_MANAGE_DELEGATIONS`)
25. [Manage Expense Report Receipt and Notification Rules](manage-expense-report-receipt-and-notification-rules/SKILL.md) (`EXM_MANAGE_RECEIPT_AND_NOTIFICATION_RULES`)
26. [Manage Employee Matching Rules](manage-employee-matching-rules/SKILL.md) (`EXM_MANAGE_EMPLOYEE_MATCHING_RULES`)
27. [Manage Personal Expense Categorization](manage-personal-expense-categorization/SKILL.md) (`ORA_EXM_MANAGE_PERSONAL_EXPENSE`)

For Report Templates, System Options, Conversion Rates and Policies, and Merchant Category Codes, use each linked skill's task-local
input workbook and setup contract.
For a new Manage Expense Report Templates request, follow the task's first-response
workbook instructions as soon as it is selected, before project readiness intake.

Issuer Product Codes, System Options, Merchant Category Codes, MIS Industry Codes
and Policies use the Expenses offline workbook runtime. Provision the versions
in `scripts/requirements-workbook-runtime.txt` in a Python environment outside
the repository and set `FSCR_WORKBOOK_PYTHON` to its absolute executable path.
Use an environment controlled by the running account or a system administrator.
On Windows, restrict write access to the interpreter and its environment using
the host's access controls. The runtime
builds literal-value XLSX workbooks, reads selected ranges and renders PNG
previews. It does not install packages, evaluate formulas, or contact Fusion.
The runtime's pinned libraries are installed externally.
[openpyxl 3.1.5](https://pypi.org/project/openpyxl/3.1.5/) ·
[et_xmlfile 2.0.0](https://pypi.org/project/et-xmlfile/2.0.0/) ·
[Pillow 13.0.0 license](https://github.com/python-pillow/Pillow/blob/13.0.0/LICENSE)

The Expenses offline FSM helpers in `scripts/fsm_lookup_runtime.py`,
`scripts/fsm_typed_lookup_runtime.py`, and `scripts/fsm_package_contract.py`
use the task contracts and callbacks provided by the nested adapters. Keep the
Expenses scripts directory with the task packages when materializing a bundle.

## Inputs

- `implementation_objective`
- `project_context`
- `expenses_scope`
- `expenses_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
