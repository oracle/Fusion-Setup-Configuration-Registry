# Error handling

Report workbook errors by sheet and row. For an unavailable lookup or ambiguous or invalid package, stop before candidate generation and retain a safe error in the project. Follow the Data Loader approval and diagnostic workflow for an import.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PE_GATE | step | 6 | execution_gate | approved->PE_READY;pending->PE_WAIT | PE_DESIGN | stop | Report workbook errors by sheet and row |
| PE_READY | terminal | 7 | terminal | none | PE_GATE | stop | Proceed through approved core Data Loader |
| PE_WAIT | terminal | 8 | terminal | none | PE_GATE | stop | Wait for the Data Loader approval |
