# Create package and dependency checks

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project and setup scope | Resolve the selected target, task code, access, Run Book and task guidance path. |
| 2 | Identity | Each requested new name has a conclusive duplicate decision. |
| 3 | Candidate | The Run Book constructs and validates exactly the requested three-level hierarchy from the current target template. |
| 4 | Handoff | Bind the validated three-object Receivables application rule set ZIP and its digest to the FSM task preview. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ars_candidate | Compatible task template and linked CREATE rows | Yes | Every candidate | Verify | Current target template, caller candidate and selected duplicate result | verify_application_rule_set_package | FSM uses alternate keys and related business objects | Validate each link, confirmed absence and value against the approved design | Target, task, counts, hashes and findings |
| ars_dff | Context and segment qualification | Conditional | A segment is requested or required | Satisfied | Current selected-target reference validation receipt for the specified level | | The same numbered segment can have different meanings on each entity | Require current context, deployment and value-set evidence before accepting the receipt | Validated header, rule or detail segment values |

## FSM package contract

The Run Book uses a fresh same-target template. Retain its ASM_SETUP_CSV_METADATA.xml byte-for-byte. Require ObjectType TASK, ObjectShortName AR_MANAGE_APPLICATION_RULE_SETS, and the three BO definitions and node sequences below. Preserve all CSV members, encoding, quoting and target column order, including linked-key prefixes. Use a CSV writer. Start from headers and write new records only. The supplied full export is reference material.

| NodeSequence and CSV member | Business columns in reviewed CSV order | Construction and checks |
|---|---|---|
| 1 AR_APPLICATION_RULE_SET.csv | RuleSetName, FreezeFlag, Description | One header per unique proposed name. |
| 2 AR_APPLICATION_RULE.csv | AR_APPLICATION_RULE_SET.RuleSetName, RuleName, OverappFlag, RuleSequence | Exact parent name on every row. Emit the ordinary rows in the user's business order and one residual rule. A newly created unfrozen residual has empty sequence. Frozen ordered patterns in the export place it last. For a complete frozen allocation serialize its last position after all ordinary sequences using the target's supported numeric representation. |
| 3 AR_APPLICATION_RULE_DETAIL.csv | AR_APPLICATION_RULE_SET.RuleSetName, AR_APPLICATION_RULE.RuleName, TaxTreatment, LineType, RoundingCorrectionFlag | Copy both exact parent names from the candidate. Emit the requested details plus the single residual detail. Match by keys on readback, independent of physical row order. |

All three reviewed CSVs then carry LastUpdatedBy, LastUpdateDate, LastUpdateLogin, CreatedBy, CreationDate, AttributeCategory and Attribute1 through Attribute15. The metadata's XML attribute list and CSV order can differ. Read each real CSV header. Who columns are session-maintained. For CREATE omit the five WHO fields from the CSV header and corresponding row values together, keeping every business, parent-key and DFF column in target order. Never fabricate timestamps, user IDs, DB identifiers or copy source-row audit data. Check that the selected import route accepts the projection before submitting. Surface a template or audit-policy mismatch at preflight.

Expected row counts for S requested sets, R ordinary rules and D ordinary details are S headers, R + S rules and D + S details. Reject duplicate members, unsupported schema changes, mismatched keys or any extra configuration rows. Check values as well as counts. Keep metadata's original business-object hierarchy. Database keys RULE_SET_ID, RULE_ID and RULE_DETAIL_ID explain joins and never belong in this name-linked intake. [Rule set table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arapprulesets-12342.html) · [Rule table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arapprules-12344.html) · [Detail table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arappruledetails-12339.html)

The indexed receiptSetup/applicationRuleSets module creates the residual row in AppRuleSetManageUIAMImpl. ApplicationRuleSetEO checks the header name and reserved prefix. Its Java implementation validates freeze and calls ARP_APP_CALC_PKG.COMPILE_RULE. ApplicationRuleEO and ApplicationRuleDetailEO enforce the alternate keys, and the detail entity supplies the Freight/Charges tax rule. The UI's per-level DFFs and the export have corresponding context and attribute fields.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Selected duplicate source cleared every name, current template and payload agree, applicable DFFs resolved | Continue to preview |
| Blocked | Missing receipts, unknown target coverage, unresolved context or incompatible package | Return findings before handoff |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARS.PACKAGE | decision | 60 | resolve_dependency | ready->ARS.GATE;blocked->ARS.ERROR | ARS.DESIGN | stop | Require a valid empty result from exactly the selected identity path and verify the prepared package and optional DFF evidence |
