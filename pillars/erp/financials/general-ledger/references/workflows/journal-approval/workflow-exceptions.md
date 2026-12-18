# Journal Approval profile exceptions

Paths are relative to this workflow directory. Source business mappings remain in the imported product documents.

## Profile settings

| Setting | Value |
| --- | --- |
| basicTemplate | JournalApprovalRulestemplate-Basic.xlsm |

## Verification limits

Metadata onboarding and read-only workbook inspection do not certify native Excel import/export, target availability, service access or transaction outcomes. Follow the shared SRC skill's existing validation and execution gates.

## Native import interface

Read-only inspection of the bundled `JsonToExcel.ImportJson` entry point records its argument contract. This is interface evidence, not platform qualification. The common adapter supplies one JSON text argument; file-dialog entry points are unsupported for programmatic import. Templates may display messages and are not certified for unattended execution.

| Template version | Template SHA256 | Argument count | Interaction |
| --- | --- | --- | --- |
| 11.13.25.10.0 | 8d74748bab5463637b7126dc1417e9bea2cb1e9fa6a16195045bd1a0e6d79fa3 | 1 | message-box |

## Printer-settings cleanup

The current template hashes bind the bundled copies after removal of unresolved
printer-driver data. VBA, rule content and worksheet print layout settings were
preserved. Recorded desktop observations refer to the original copies.
