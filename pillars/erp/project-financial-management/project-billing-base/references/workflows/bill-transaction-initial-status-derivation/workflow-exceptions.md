# Bill Transaction Initial Status Derivation profile exceptions

Paths are relative to this workflow directory. Source business mappings remain in the imported product documents.

## Profile settings

| Setting | Value |
| --- | --- |
| basicTemplate | BillTransactionInitialStatusDerivationRulesTemplate.xlsm |

## Verification limits

The shared adapters support bounded sheet-specific product actions, scalar conditions and saved-cell verification. Use the selected action alias and enum/free-text value; do not add approval routing to a non-approval action. Named blocks, participant expressions and rule priority are present only when exposed by this template. Lists, aggregates and broader expressions require separate authoring review and native adapter coverage. Offline tests do not certify native Excel execution or target behavior.

## Native import interface

Read-only inspection of the bundled `JsonToExcel.ImportJson` entry point records its argument contract. This is interface evidence, not platform qualification. The common adapter supplies one JSON text argument; file-dialog entry points are unsupported for programmatic import. Templates may display messages and are not certified for unattended execution.

| Template version | Template SHA256 | Argument count | Interaction |
| --- | --- | --- | --- |
| 11.13.25.10.0 | 1d24b5ee011750d09899deaaa6080db415c63a5925350fe613adb76820d0da01 | 1 | message-box |

## Printer-settings cleanup

The current template hashes bind the bundled copies after removal of unresolved
printer-driver data. VBA, rule content and worksheet print layout settings were
preserved. Recorded desktop observations refer to the original copies.
