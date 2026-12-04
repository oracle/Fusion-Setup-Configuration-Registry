---
task_code: "ORA_SHIPPING_DOCUMENT_JOB_SET_RULES"
task_name: "Shipping Document Job Set Rules"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.shipping"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Shipping"
functional_area_code: "WSH_ENABLE_SHIPPING"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Shipping Document Job Set Rules

- **Task code:** `ORA_SHIPPING_DOCUMENT_JOB_SET_RULES`
- **Purpose:** Configure shipping document job set selection rules.
- **Execution rule:** The user completes the approved change manually on the Shipping Document Job Set Rules Redwood page in Oracle Fusion; no API, import, automated configuration, or browser automation.

Use the standard manual workflow in [shared.common.manual-tasks](../../../../shared/common/manual-tasks/SKILL.md).

Provide manual steps directly from this task using the user’s supplied values. Stay within the documented guidance, identify missing details, and do not create separate guides or project artifacts solely to explain the steps.

## Manual steps

1. Work in a non-production environment first and record the Fusion release. Confirm that **Redwood: Manage Shipping Document Job Set Rules Using a Redwood Page** is enabled and that your configured job role includes **Shipping Administration** (`ORA_WSH_SHIPPING_ADMINISTRATION_DUTY`). Agree the business condition and document job set with the shipping owner, and record existing conditions and assignments before changing them. If the task is unavailable, have the administrator confirm the opt-in and role access.
2. Open **Navigator > My Enterprise > Setup and Maintenance**, select **Manufacturing and Supply Chain Materials Management**, then **Shipping**, and search for and open **Shipping Document Job Set Rules**.
3. To create a rule, select **Create** and enter a meaningful name and description. In the initial group, select the shipment attribute and value. Use **Add Conditions** for additional conditions, choosing **All** when every condition must match or **Any** when one match is sufficient. Available attributes include Carrier, Customer, Customer Country, Customer Ship-to Site, Order Type, Ship-from Organization, Ship-to Organization, and Shipping Method.
4. If needed, use **Add Group** to add another group and set the rule-level operator for combining groups. Use **Add Subgroup** for nested logic and review the operator at each level. Save the rule.
5. In the saved rule's **Document Job Set** column, select **Add**, select the approved document job set, and select **Done**. Review the saved eligibility criteria and assignment.
6. To update an existing rule, locate it and capture its current criteria and job set. Open it for update using the controls available in your release, review the complete condition expression before saving, and confirm the job set afterward. Confirm control labels in your environment.

## Manual validation

1. During an approved test window, reopen the rule and verify its saved conditions and document job set. Review **All** and **Any** at every level and check for overlapping rules; confirm precedence behavior before relying on overlaps.
2. Test an approved matching shipment and a nonmatching shipment through the normal shipment-confirmation flow. Ensure another rule or a manually supplied job set does not obscure the result. Automatic processing occurs at shipment confirmation or pick-wave creation; a supplied job set can bypass rule-based selection.
3. In **Scheduled Processes**, inspect **Apply Document Job Set Rules and Output Preferences** and its child jobs for completion, logs, and generated documents. If a rule qualifies but documents fail, inspect the process logs, job set contents, and separately maintained output preferences; nested document job sets are unsupported. Avoid repeated submissions until the failure and potential duplicate output are understood.
4. Record the environment and release, rule name, full condition expression, assigned job set, shipment identifiers, process request IDs, criteria, expected and actual results, supporting evidence, and unresolved issues. Confirm the UI labels and behavior in the target environment before production use.
