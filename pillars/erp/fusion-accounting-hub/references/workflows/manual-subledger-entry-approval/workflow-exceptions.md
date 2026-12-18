# Manual Subledger Entry Approval profile exceptions

Paths are relative to this workflow directory. Source business mappings remain in the imported product documents.

## Profile settings

| Setting | Value |
| --- | --- |
| basicTemplate | AEJournalApprovalRulestemplate-Basic.xlsm |

## Verification limits

Metadata onboarding and read-only workbook inspection do not certify native Excel import/export, target availability, service access or transaction outcomes. Follow the shared SRC skill's existing validation and execution gates.

## Native import interface

Read-only inspection of the bundled `JsonToExcel.ImportJson` entry point records its argument contract. This is interface evidence, not platform qualification. The common adapter supplies one JSON text argument; file-dialog entry points are unsupported for programmatic import. Templates may display messages and are not certified for unattended execution.

| Template version | Template SHA256 | Argument count | Interaction |
| --- | --- | --- | --- |
| 11.13.24.04.0 | e018d7161ef6ffe7e713860cf42984c0dcc0322fdbd648b50f245d5c9d12328d | 1 | message-box |

## Native Mac qualification observation

A synthetic import qualification on 2026-11-20, using Excel for Mac 16.115 (26110837), template version `11.13.24.04.0` and source SHA256 `adb9319034a590139c81a78bad690fc69112a43299eee8fcae70790c4de2289e`, stopped at `native_import` with VBA run-time error 1004: `Unable to get the DropDowns property of the Worksheet class`. The exact failing control and root cause were not established. The bundled importer accesses worksheet dropdown controls during cleanup and attribute-column creation. Its one-argument signature is compatible with the adapter, but that declaration does not establish successful Mac execution.

The failed attempt was ended without replay; no verified populated workbook or delivery ZIP was produced for it. Keep this observation separate from JSON/readback coverage and from other template/platform combinations. A corrected supported template or separately established native evidence is required before claiming successful Mac preparation for the affected case. Windows was not tested.

## Printer-settings cleanup

The current template hashes bind the bundled copies after removal of unresolved
printer-driver data. VBA, rule content and worksheet print layout settings were
preserved. Recorded desktop observations refer to the original copies.
