---
task_code: "ORA_MANAGE_MOVEMENT_REQUEST_APPROVAL"
task_name: "Manage Movement Request Approvals"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.inventory-management"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Inventory Management"
functional_area_code: "ORA_WSH_INVENTORY_MGMT"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Movement Request Approvals

- **Task code:** `ORA_MANAGE_MOVEMENT_REQUEST_APPROVAL`
- **Purpose:** Configure approval routing for Requisition movement requests to the appropriate approval authorities before execution, then manually validate the approval flow.
- **Execution rule:** The user completes the approved change manually in Oracle Fusion through the HCM-based Transaction Console interface; no API, import, automated configuration, or browser automation.

Use the standard manual workflow in [shared.common.manual-tasks](../../../../shared/common/manual-tasks/SKILL.md).

Provide manual steps directly from this task using the user’s supplied values. Stay within the documented guidance, identify missing details, and do not create separate guides or project artifacts solely to explain the steps.

## Manual steps

1. Use the already established target environment; identify it only if none has been selected.
2. Before changing configuration, review the current approval feature state and existing HCM-based rules in Transaction Console.
3. Establish the approved business change. Before each affected configuration step, supply the relevant rule name, organization scope or other conditions, participants and approval sequence, approval/rejection/information-only outcome, approvers or approval groups or hierarchy details, and required routing parameters. Before completing any unmatched-condition rule, supply its approved outcome. Resolve missing decisions at the relevant step; do not assume thresholds, approval levels, recipients, scope, or routing parameters. Supply approved test values and expected results before manual validation.
4. Use the HCM-based Transaction Console procedure below. Existing rules migrate automatically to HCM; continue maintaining them in Transaction Console.

### HCM-based configuration through Transaction Console

1. Confirm configuration access through **Perform HCM Approval Transaction Actions**. **Review Approval Transactions** supports review; the documented administrator duty is **Review HCM Approval Transactions as Administrator**. Movement-request access uses **Manage Inventory Movement Request**. Resolve missing access before continuing.
2. Review the current approval opt-in state. Enable the approval feature through the offering’s **Opt In UI** only as required by your approved change.
3. Open **Tools** > **Transaction Console** > **Approval Rules**.
4. Find **Movement Request Approval**, select **Configure Rules**, then **Configure**. This is the process name within this interface.
5. On **Manage Participants**, select the participant required by your policy. Create or update its rules, use **Edit Condition Details**, and specify approvers. Use the participant, condition, action, and routing choices below only where applicable to this interface and your approved policy.
6. Submit the configuration.
7. Find the process again and clear **Bypass Approvals** when enabling approvals is part of the approved change. Approvals require both enabled opt-in and unchecked bypass; other combinations disable them.

### Participant, condition, action, and routing choices

1. Select participants within **Movement Request Approval Stage** according to your approved policy:
   - **Movement Request Parallel Consensus Participant**
   - **Movement Request Serial Participant**
   - **Movement Request FYI Participant**
   - **Movement Request Parallel First Responder Wins Participant**

   Participant names identify type and voting regime. For Parallel First Responder Wins, notifications are simultaneous and the first response determines that participant’s decision. Supply the required participants and sequence before configuring them.
2. Define conditions using the applicable documented attributes: **Created By**, **Requester**, **Destination Account**, **Source Subinventory**, **Destination Subinventory**, **Organization**, **Item**, **Item Category**, **Item Class**, **Total Cost**, **Transaction Type**, **Movement Request Header DFF** attributes, and **Movement Request Line DFF** attributes. **Item Category** is restricted to Inventory functional area categories. User-defined attributes are unsupported. Use **Equals** for free-text attributes. Supply each condition’s approved values before entering it.
3. Choose the required action: **Approval Required** requests an approval decision; **Automatic** approves or rejects through the configured rule; **Information Only** notifies the specified recipients. Supply the approved outcome and recipients before completing the action.
4. Choose the applicable routing option: **Approval Group**, **Job Level**, **Single Approver**, or **Supervisory Hierarchy**. Supply the required group, approver, hierarchy, level, and other parameters for the selected option. Resolve unclear required fields or values before completing the rule.

## Manual validation

1. Review configured participants, conditions, outcomes, routing parameters, and recipients against the approved policy. Verify the intended opt-in and **Bypass Approvals** settings.
2. Create and submit a **Requisition** movement request using approved test values for the configured conditions and intended unmatched-condition outcome. For a case requiring approval, confirm **Pending Approval** and expected approver routing. For automatic or information-only cases, compare the outcome or recipients with the approved expected result.
3. Check email or bell notifications. Approvers can respond through email, the bell notification, or **BPM Worklist**. Confirm approvers can view notification content; this requires **Approve Inventory Movement Request Notification**, included by default in **Warehouse Manager**.
4. For the applicable test case, confirm **Approved** after approval or **Rejected** after rejection. No further action is available on rejected requests. Confirm the seeded FYI reaches **Created By** after approval or rejection; users cannot change this seeded notification.
5. Search the corresponding lines on **Manage Movement Requests**. Requests in **Approved**, **Rejected**, or **Pending Approval** status cannot be edited or canceled.
6. If results differ from the approved policy or a transaction fails, open **Navigator** > **Tools** > **Transaction Console** with **Review Approval Transactions** access. Find the transaction and inspect its status, approval history, and **Process Details**. For a fault, review the reported issue and suggested resolutions. Follow only applicable documented recovery guidance; do not assume a universal recovery sequence or make further changes without resolving the discrepancy.
