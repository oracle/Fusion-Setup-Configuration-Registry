# Schedule of Values Approval profile exceptions

Paths are relative to this workflow directory. Source business mappings remain in the imported product documents.

## Profile settings

| Setting | Value |
| --- | --- |
| basicTemplate | ScheduleOfValuesApprovalRulesTemplate.xlsm |


## Verification limits

Metadata onboarding and read-only workbook inspection do not certify native Excel import/export, target availability, service access or transaction outcomes. Follow the shared SRC skill's existing validation and execution gates.

## Native import interface

Read-only inspection of the bundled `JsonToExcel.ImportJson` entry point records its argument contract. This is interface evidence, not platform qualification. The common adapter supplies one JSON text argument; file-dialog entry points are unsupported for programmatic import. Templates may display messages and are not certified for unattended execution.

| Template version | Template SHA256 | Argument count | Interaction |
| --- | --- | --- | --- |
| 11.13.26.10.0 | 9f1025b9ac6b199b2ad00bb3f2f4f5b01a430901a0c6f2ae8c0c15b3dbaacae3 | 1 | message-box |

## Native Mac qualification observation

A synthetic import qualification on 2026-11-20, using Excel for Mac 16.115 (26110837), template version `11.13.26.10.0` and source SHA256 `6791ab391b68582c8ec7757aed7382da4259466d739694689c6340808bcd801f`, stopped at `native_import` with VBA run-time error 1004: `Application-defined or object-defined error`. Debug was disabled; the exact failing statement and cause were not established. This is separate from the documented FYI enablement contradiction and does not establish that contradiction as its cause.

The adapter wait expired while the error dialog was visible. The user ended the stopped macro; the attempt was reconciled without replay, and no verified delivery workbook or ZIP was produced. Its compatible one-argument import signature and local JSON/readback coverage do not certify this Mac case. Retain the observed limitation until a supported correction or separately established native result is available. Windows was not tested.

## Printer-settings cleanup

The current template hashes bind the bundled copies after removal of unresolved
printer-driver data. VBA, rule content and worksheet print layout settings were
preserved. Recorded desktop observations refer to the original copies.
