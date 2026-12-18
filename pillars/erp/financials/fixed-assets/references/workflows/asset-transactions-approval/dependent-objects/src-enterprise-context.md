# Enterprise and runtime dependencies

Resolve the asset book and its chart of accounts separately from the asset category (CAT#), asset key (KEY#), and asset location (LOC#) flexfields. Source and destination assignments can use different account combinations and cost centers. Use the appropriate structure instance and value set for each flexfield; do not treat category, location or key segments as GL account segments.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Asset Details | Ledger | ledgerName | Name of the ledger associated with the asset book’s ledger setup. It is the book ledger’s name, not a ledger identifier or currency code. |
| Asset Assignments | Employee Name | employeeName | List/display name for the person assigned to the approval-related distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Asset Assignments | Employee User Name | employeeUserName | Application user name for the person assigned to the approval-related distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Asset Assignments | Employee Number | employeeNumber | Person business number (text; retain leading zeros) for the person assigned to the approval-related distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Asset Assignments | Employee Email | employeeEmail | Primary email address for the person assigned to the approval-related distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Retirement Submitter | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Retirement Creator | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Retirement Preparer | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Mass Transaction Details | Ledger | ledgerName | Name of the ledger associated with the asset book’s ledger setup. It is the book ledger’s name, not a ledger identifier or currency code. |
| Mass Asset Selection Criteria | Employee Name | employeeName | List/display name for the assigned person used as a mass-selection criterion. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Mass Asset Selection Criteria | Employee User Name | employeeUserName | Application user name for the assigned person used as a mass-selection criterion. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Mass Asset Selection Criteria | Employee Number | employeeNumber | Person business number (text; retain leading zeros) for the assigned person used as a mass-selection criterion. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Mass Asset Selection Criteria | Employee Email | employeeEmail | Primary email address for the assigned person used as a mass-selection criterion. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Mass Transaction Submitter | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Mass Transaction Creator | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Mass Transaction Preparer | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Asset Source Details | Supplier Name | supplierName | Supplier name captured with the staged source invoice. It is not re-resolved to a current supplier-master name by this view. |
| Asset Source Details | Supplier Number | supplierNumber | Supplier business number captured with the staged source invoice. Stored as text; retain leading zeros. |
| Addition Submitter | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Addition Creator | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Addition Preparer | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Employee | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Destination Asset Assignments | Employee Name | employeeName | List/display name for the person assigned to the receiving transfer distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Destination Asset Assignments | Employee User Name | employeeUserName | Application user name for the person assigned to the receiving transfer distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Destination Asset Assignments | Employee Number | employeeNumber | Person business number (text; retain leading zeros) for the person assigned to the receiving transfer distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Destination Asset Assignments | Employee Email | employeeEmail | Primary email address for the person assigned to the receiving transfer distribution. A missing person or joined workforce record can leave the value null. User-name resolution selects one matching application user record. |
| Transfer Submitter | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Transfer Creator | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Transfer Preparer | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Destination Employee | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Adjustment Submitter | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Adjustment Creator | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |
| Adjustment Preparer | HR Organization Name | hrOrganizationName | Name of the HR organization attached to the primary assignment, in the session language and current effective period. |

The transaction approval details expose the last-updating user as submitter, the creating user as creator and the designated preparing person as preparer. A BPM task creator or actual submission principal can differ from these transaction-row identities. Resolve that separately when a routing expression uses Task.creator. A Task fact is selectable only if exposed by the workbook.
