# External Bank Account Approval profile exceptions

## Profile settings

| Setting | Value |
| --- | --- |
| basicTemplate | ExternalBankAccountApprovalRulesTemplate.xlsm |

## Verification limits

Registration enables metadata discovery and template copies. Preparation must preserve the selected template’s sheet-specific actions. Local adapter coverage does not certify native Excel execution, tenant availability, or service access.

## Native import interface

Read-only inspection of the bundled `JsonToExcel.ImportJson` entry point records its argument contract. This is interface evidence, not platform qualification. The common adapter supplies one JSON text argument; file-dialog entry points are unsupported for programmatic import. Templates may display messages and are not certified for unattended execution.

| Template version | Template SHA256 | Argument count | Interaction |
| --- | --- | --- | --- |
| 11.13.25.04.0 | c8634d8a734a1e26fb7d872945387b7d03bace760e9fcd3a2de3c16757f510ba | 1 | message-box |

## Native import action restrictions

The synthetic Mac import/save qualification on 2026-11-20 completed its macro but failed independent readback: the Role recipient at `Approval Rules!E8` was blank. Read-only VBA inspection of `JsonToExcel.bas` shows the action-alias map keeps the first `assignee` declaration (User, column D; lines 1839-1841), and the generic writer uses that map (line 1816). Role requires column E under the selected action metadata. The same alias is not resolved by routing enable criteria in that importer map.

| Template version | Template SHA256 | Routing | Reason |
| --- | --- | --- | --- |
| 11.13.25.04.0 | c8634d8a734a1e26fb7d872945387b7d03bace760e9fcd3a2de3c16757f510ba | Role | Bundled importer maps the shared assignee alias to the User column and did not populate the Role recipient; requires a supported template correction or separately established native coverage. |

This restriction applies to native import of rules using Role with this exact source. Preserve those authored rules for JSON/manual preparation; do not drop the Role rule, redirect its recipient or edit workbook XML to manufacture native success. Other actions retain their separate assessment. The failed saved workbook and intended JSON were retained, and no delivery ZIP was produced. Windows execution was not tested.

### Scoped desktop adapter correction

FSCR now binds a post-import recipient-column correction to this exact workflow,
version and template hash. After the vendor import returns, the desktop adapter
checks the planned rule description and Role routing. The User and Role cells
must be blank or contain that exact recipient; native worksheet handling can
clear the inactive User cell after import. The adapter restores the hash-bound
candidate's recipient to the Role column and clears the inactive User cell
through Excel, with events temporarily suspended and restored. Unexpected values
stop the operation. The original candidate, seeded template and vendor VBA
remain unchanged. This is not a recovery for a failed native import.

Capability assessment reports this correction separately from the original
vendor restriction. Every run still requires native import/save and independent
readback of both recipient columns and all remaining rules. Static regression
coverage alone does not establish Mac or Windows native qualification.

## Printer-settings cleanup

The current template hashes bind the bundled copies after removal of unresolved
printer-driver data. VBA, rule content and worksheet print layout settings were
preserved. Recorded desktop observations refer to the original copies.
