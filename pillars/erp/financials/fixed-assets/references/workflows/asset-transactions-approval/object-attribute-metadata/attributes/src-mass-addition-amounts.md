# Mass Addition Amounts

SRC object code: `MassAdditionAmounts`. Registered display name: `Mass Addition Amounts`.

Total and maximum proposed addition cost for the mass transaction book and batch, including merged children whose parent belongs to that book and batch. Results are grouped by approval, batch and book; the maximum is a single source-line maximum and may differ from a complete asset total.

The Policy display name column gives the general usage name qualified by this object. It is distinct from the exact spreadsheet label, registered SRC label/code and database identifiers. Synonyms are scoped to this object. An unqualified term that matches multiple objects or fields requires clarification. Flexfield aliases identify storage slots only; customer business labels require the deployed context mapping.

| Policy display name | Unambiguous synonyms | SRC spreadsheet display name (exact) | Registered SRC attribute display name | SRC attribute code | Type | Description and value handling | Workflows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mass Addition Amounts: Maximum Cost of an asset added | Maximum Cost of an asset added for Mass Addition Amounts; largest staged addition row cost of Mass Addition Amounts | Maximum Cost of an asset added | Maximum Cost of an asset added | maxCostAdded | BigDecimal | Largest single selected row cost in asset-book currency for the approval’s book and batch, including qualifying merged-child rows. The runtime aggregates the selected source-line costs directly; the maximum is not a reconstructed per-asset total and the sum has no explicit null-to-zero conversion. NER candidate: No. | Asset Transactions Approval |
| Mass Addition Amounts: Total Cost of Addition | Total Cost of Addition for Mass Addition Amounts; batch addition cost total of Mass Addition Amounts | Total Cost of Addition | Total Cost of Addition | totalCostAdded | BigDecimal | Sum of selected row costs in asset-book currency for the approval’s book and batch, including qualifying merged-child rows. The runtime aggregates the selected source-line costs directly; the maximum is not a reconstructed per-asset total and the sum has no explicit null-to-zero conversion. NER candidate: No. | Asset Transactions Approval |
