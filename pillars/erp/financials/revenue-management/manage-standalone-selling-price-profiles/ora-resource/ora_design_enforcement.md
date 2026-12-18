# Review the profile design

Preview the intended header, assignment, price and translation differences against the baseline. List every requested field with its entity, parent, current value, proposed value and source of write support. Preserve untouched siblings explicitly. Hold rename, physical delete and child mutations for separate qualification. Keep every child CSV in the package with its original column headers when updating only MinimumLineCount.

The controlled header update persisted 26 to 27 and the reverse update restored 26. Before submission, require a unique Name, a fresh matching baseline and validation of the exact ZIP. Compare the full post-update export with the original baseline allowing only the approved header change. Verify every row in each child collection, including duplicate multiplicities. Before an approved rollback, confirm the forward state again. After rollback, require a full match with the original baseline across all four CSVs. Stop on drift.

### Workbook behavior and evidence boundaries

SSP State Rules v35, rows 2–3, describes a cursor-dependent UI-model guard on StructureInstanceNumber and DimensionAssignmentId. The structure setter can remove and rebuild price assignments. Preview the affected rows and dependencies before considering a structure change. SSP Action Rules v36, rows 2–5, describes cross-profile validation on dirty UI saves. A saved message supplies insufficient evidence of FSM persistence. Request an exact-task export to verify the result.

The captured UI guard for StructureInstanceNumber and DimensionAssignmentId uses the assignment accessor's current hasNext() result. It does not count all assignments. The structure setter removes visited price rows, creates rows from segment labels and toggles validation; same-value and null calls have no local equality guard. Child display setters can set item type and assignment name. UI remove order proves neither a database cascade nor a committed deletion.

Follow SSP36-ROUTES through SSP36-SPREADSHEET_NAME in the [product rules](../references/product-rules.json) for dirty/clean Save, SaveAndClose, Cancel confirmation, modified row selection, conflict collection and the first visited assignment in beforeCommit. The spreadsheet action opens a popup; profile duplication is unverified.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSP.DESIGN | decision | 40 | design_enforcement | ready->SSP.END;blocked->RETURN_ISSUES | SSP.READY | stop | Before design handoff |
