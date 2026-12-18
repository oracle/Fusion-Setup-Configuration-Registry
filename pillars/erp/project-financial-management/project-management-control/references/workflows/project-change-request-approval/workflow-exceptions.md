# Project Change Request Approval profile exceptions

Paths are relative to this workflow directory. Source business mappings remain in the imported product documents.

## Profile settings

| Setting | Value |
| --- | --- |
| basicTemplate | ProjectChangeRequestApprovalRulesTemplate.xlsm |


## Verification limits

Metadata onboarding and read-only workbook inspection do not certify native Excel import/export, target availability, service access or transaction outcomes. Follow the shared SRC skill's existing validation and execution gates.

## Native import interface

Read-only inspection of the bundled `JsonToExcel.ImportJson` entry point records its argument contract. This is interface evidence, not platform qualification. The common adapter supplies one JSON text argument; file-dialog entry points are unsupported for programmatic import. Templates may display messages and are not certified for unattended execution.

| Template version | Template SHA256 | Argument count | Interaction |
| --- | --- | --- | --- |
| 11.13.26.01.0 | 7aee2b470f4fdbe09aebebabc2720805fe860e40d83da4b72c9aeed0dde58acb | 1 | message-box |

## Native Mac qualification observation

A synthetic import qualification on 2026-11-20, using Excel for Mac 16.115 (26110837), template version `11.13.26.01.0` and source SHA256 `f6128ca38e66bbd618823b6123c691f7d2fa1ebaddc0cdebaa4ee877b4e1da4c`, stopped at `native_import` with VBA run-time error 1004: `Application-defined or object-defined error`. Debug was disabled; the exact failing statement and cause were not established. The matching error number/message in another workflow does not establish a shared cause, and this observation is separate from the documented FYI metadata contradiction.

The adapter wait expired while the dialog was visible. The user ended the stopped macro; the failed attempt was preserved and reconciled without replay. No verified populated workbook or delivery ZIP was produced for it. The source signature and local document/readback coverage remain separate from this failed Mac case. A supported correction or separately established native result is required before claiming successful preparation for that case. Windows was not tested.

## Printer-settings cleanup

The current template hashes bind the bundled copies after removal of unresolved
printer-driver data. VBA, rule content and worksheet print layout settings were
preserved. Recorded desktop observations refer to the original copies.
