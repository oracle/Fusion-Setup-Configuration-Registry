# Invoice Approval profile exceptions

Paths are relative to this workflow directory. All other settings use
[common profile defaults](../../../../application-extensions/manage-workflow-rules-in-spreadsheet/references/workflow-profile.md).


## Native dataset serialization

| Template version | Template SHA256 | Routing | Imported key | Exported key |
| --- | --- | --- | --- | --- |
| 11.13.25.10.0 | dac9a7908871515a2cf0324a8c50b9b5bd517d9da0118a9b9d1fb9cbd8b7400a | FYI | userName | approvalGroup |

Bundled Module3.getActionJsonForRule lines 3161–3163 and 3228–3230 and
readDataSets1 lines 1223 and 1307–1309 establish this native representation.
Actions Metadata row 7 permits FYI in the shared Group/User/Role Name field.
Preserve routing, dataset references, recipient values and conditions; this
exception does not establish tenant recipient resolution.

## Native import interface

Read-only inspection of the bundled `JsonToExcel.ImportJson` entry point records its argument contract. This is interface evidence, not platform qualification. The common adapter supplies one JSON text argument; file-dialog entry points are unsupported for programmatic import. Templates may display messages and are not certified for unattended execution.

| Template version | Template SHA256 | Argument count | Interaction |
| --- | --- | --- | --- |
| 11.13.25.10.0 | dac9a7908871515a2cf0324a8c50b9b5bd517d9da0118a9b9d1fb9cbd8b7400a | 1 | message-box |

## Printer-settings cleanup

The current template hashes bind the bundled copies after removal of unresolved
printer-driver data. VBA, rule content and worksheet print layout settings were
preserved. Recorded desktop observations refer to the original copies.
