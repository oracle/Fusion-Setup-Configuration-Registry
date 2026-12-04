# FSM create package

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target and task context | Bind the selected project, build, task identity and execution access. |
| 2 | Set and duplicate evidence | Resolve every reference data set and clear every proposed name across all sets. |
| 3 | Candidate ZIP | Use a fresh current-target task template and generate only requested headers and children. |
| 4 | Handoff | Bind validation and preview to the same immutable bytes. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| automatch_package | Current template, request, selected identity receipts and candidate | Yes | Every CREATE | Verify | Current project artifacts and selected lookup outcomes | verify_automatch_candidate | Import reconciles by alternate key and can affect existing headers | Verify each resolved code, conclusive absence, full candidate fields and child linkage before preview | Project, target, task, counts, hashes, comparison result |

## Serialization

The Run Book obtains a fresh task template through shared.setup-export.task-level-export and retains its ASM_SETUP_CSV_METADATA.xml unchanged. Verify ObjectType TASK, ObjectShortName AR_MANAGE_AUTOMATCH_RULE_SETS, both BO names, node paths and sequences. Compare template columns and types to the reviewed contract. Reject unexpected or ambiguous schema drift. Keep the metadata and both CSVs even when no strings are requested. Start each CSV with the target header projection and zero rows. The reviewed export used yyyy/MM/dd dates. Use the selected target's verified format. Preserve quoting, encoding and column order with a CSV writer.

| Sequence | Member | Business fields in reviewed projected CSV order |
|---|---|---|
| 1 | AR_AUTOMATCH_RULES.csv | Name, ActiveFlag, AmountWeight, CustomerThreshold, CustomerWeight, Description, EndDate, MinMatchThreshold, NetFreightWeight, NetTaxFreightWeight, NetTaxWeight, NetUndiscWeight, NumberOfDaysClosed, RemittanceRegexp, StartDate, TransactionRegexp, TransactionThreshold, TransactionWeight, SetCode |
| 2 | AR_AUTOMATCH_RULE_DTLS.csv | AR_AUTOMATCH_RULES.Name, StringTypeCode, NumberOfPositions, PaddingValueCode, SequenceNumber, StringLocationCode, SetCode |

For CREATE project each CSV header by removing only CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin and LastUpdatedBy with their values. These are session-maintained history fields. The shared CSV-to-XML converter maps supplied columns and the task service resolves SetCode, reconciles AltKey and calls MigratorHelper.readXML. Verify the target path accepts this projection. Do not add numeric IDs, audit blanks, database seed fields, Total, source users or timestamps. The actual CSV includes a parent link absent from its XML attribute list. Preserve the CSV's own order.

Write exactly one header per requested Name. Map Days of Closed Invoices to NumberOfDaysClosed, the four exception labels to NetTaxWeight, NetTaxFreightWeight, NetFreightWeight and NetUndiscWeight respectively. Copy the verified parent SetCode and exact parent Name to each detail. Use its side, line number, location, padding and count, all required. Key each child by parent Name, StringTypeCode and SequenceNumber. Physical table linkage uses AUTOMATCH_RULE_ID, which the service resolves. Never copy the full source export into the candidate. [Header table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arautomatchrules-12360.html) · [Child table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arautomatchruledtls-12358.html)

Require S headers and the sum of the lengths of both line lists over all S sets as the child count. Reject extra ZIP entries, repeated member names, orphan children, a child SetCode that differs from its parent, duplicate keys, or any field or computed expression that differs from the reviewed design. Compare complete sets of business keys and values, independent of physical CSV row order. Preserve spaces in generated expressions. Keep prior exports and the candidate at distinct versioned project paths.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Qualified set and absence receipts, fresh compatible template, verified candidate | Advance to Data Loader preview |
| Blocked | Unknown identity, incomplete coverage, incompatible package, unresolved input or fingerprint mismatch | Return specific issue and resume stage |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.PACKAGE | decision | 70 | resolve_dependency | ready->AM.GATE;blocked->AM.ERROR | AM.DESIGN | stop | Require resolved sets and exactly the selected successful absence path for every key, then verify the prepared two-object package |
