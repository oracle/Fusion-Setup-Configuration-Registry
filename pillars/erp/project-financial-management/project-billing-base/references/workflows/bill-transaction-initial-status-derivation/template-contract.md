# Bill Transaction Initial Status Derivation template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `PrjPjbBillTxnInitialStsDrv` |
| Template version | `11.13.25.10.0` |
| Workflow type | `Tagging` |
| SHA-256 | `1d24b5ee011750d09899deaaa6080db415c63a5925350fe613adb76820d0da01` |

Use [the maintained seed](seeded-templates/BillTransactionInitialStatusDerivationRulesTemplate.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Bill Transaction` → `BillTransaction`.

Actions: `Bill Transaction Initial Status` → `hold`.

Stages: `Rules` → `Rules`.

Use [product semantics](policy-interpretation.md) for action meanings, scope and unavailable bindings. Match object codes and exact spreadsheet labels against this workbook.

## Shared execution boundary

The shared adapters support bounded sheet-specific product actions, scalar conditions and saved-cell verification. Use the selected action alias and enum/free-text value; do not add approval routing to a non-approval action. Named blocks, participant expressions and rule priority are present only when exposed by this template. Lists, aggregates and broader expressions require separate authoring review and native adapter coverage. Offline tests do not certify native Excel execution or target behavior.
