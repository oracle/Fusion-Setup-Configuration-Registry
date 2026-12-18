# Handle profile errors

Record the task, environment, failed check, affected entity, recommended correction and artifact references in the project. The service can remove invalid input nodes. If an authorized future job reports partial processing, retain its process ID and log and compare a fresh export with the baseline and approved changes across all four entities. Hold further submissions until the original result is known.

### Workbook behavior and evidence boundaries

SSP Import Rules v39, rows 10–19, distinguishes foreign-key and historical end-date failures, which can remove an incoming assignment XML node, from an overlap error, which alone does not set the same removal flag. Recovery Rules v44, rows 3–9, describes targeted refresh attempts and processed counts that can include failed rows. Record row errors, process status and observed persisted differences separately. Use the error stage and persisted-state comparison to assess partial success.

Trace header key rewrite, assignment references and periods, price-parent resolution, readXML, row recovery and commit separately using [import and recovery rules](../references/product-rules.json). Read-only reference entity keys are excluded from rewrite. The alternate-key call uses skipWhere=false for headers and true for children. Only the first qualifying child error per parent is appended during preprocessing. FK and historical-end failures can remove assignment nodes; overlap alone does not. A processed count can include failed rows. Cancellation, targeted refresh and conditional undo do not establish a transaction-wide rollback. Commit is guarded by component-name equality. Verify the fresh export even when a status object is returned.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSP.END | terminal | 50 | terminal | none | SSP.DESIGN | stop | Design review ready |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | Failed checks |
