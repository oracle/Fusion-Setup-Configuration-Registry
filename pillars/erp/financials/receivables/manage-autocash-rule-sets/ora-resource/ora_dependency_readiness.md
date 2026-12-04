# AutoCash Rule Set Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project, environment and access | Route implementation through the project workflow, binding selected target and verifying setup, lookup, export and loader access |
| 2 | Target template | Verify current task, CSV members, types, column order and supported import mode |
| 3 | Reference set | Resolve header set before constructing child links |
| 4 | Create identity | Establish authoritative name availability across sets; resolve any existing record explicitly |
| 5 | Candidate and serialization | Validate child links, both uniqueness constraints and session-maintained audit treatment |
| 6 | Intended business use | Separate rule-set creation from assignments, tolerance/claim integration and receipt processing |
| 7 | Data Loader | Return immutable validated package to Task Hook, preview and loader approval workflow |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| acash_package | Task package compatibility | Yes | CREATE | Verify | Fresh selected-target template and reviewed reference shape | verify_autocash_package_shape | CSV support alone does not establish field writability | Obtain target package format through the declared export workflow | Format receipt |
| acash_set | Reference data set | Yes | Every parent and child | Lookup | Fresh local target FSM reference-set snapshot or qualified positive task header | resolve_autocash_reference_set | Children need the same resolved set as their parent | Provide an exact code or select a unique name/code pair | SetCode and displayed SetName |
| acash_name_available | CREATE identity with ordered duplicate checks | Yes | CREATE | Verify | Completed primary REST receipt, or REST failure plus qualified FSM fallback receipt | verify_autocash_duplicate_decision | FSM uses a name alternate key and may merge an existing row even under a different set | Use the verified exact-name contract with current target qualification; any set containing this name blocks CREATE | Empty, existing, ambiguous or unknown; one valid selected-source result decides |
| acash_links | Parent and child identity | Yes | Candidate present | Verify | Explicit user-authored local candidate | verify_autocash_candidate_links | Sequence and rule must each be unique within a parent | Preserve intended order and exact parent links | Validated rows and linkage receipt |
| acash_audit | Audit serialization | Yes | CREATE | Verify | Target template, candidate and source-backed omission contract | verify_autocash_create_audit | Exported WHO values belong to their source session | Omit exactly the five reviewed WHO columns from both CSVs | Audit receipt and candidate fingerprint |

REST is the primary duplicate source. Successful complete zero means empty
without an FSM duplicate export. Only REST-stage failure selects the verified
exact-name FSM fallback; the caller automatically runs that preauthorized
export without another approval prompt. Qualified fallback zero means empty;
failed or unqualified fallback evidence remains unknown. Current source
qualification, candidate validation and Data Loader creation approval remain
mandatory; graph readiness does not certify an import.

## Processing Dependency Boundary

| Scenario | Setup Outside This Task | Required Outcome |
|---|---|---|
| General receipt application | Customer site/account profile or Receivables system-options assignment, matching references and discount grace days | Disclose the saved rule's unassigned status unless assignments were separately requested and verified |
| Tolerance adjustments | Match payment with invoice, receipt application exception rule, adjustment activity/reason, system/customer currency tolerance and eligible transaction types | Route each owning setup separately; do not add exception conditions to the AutoCash CSV |
| Claim Investigation residuals | Channel Revenue Management integration, claim-investigation activity/accounting and applicable lockbox/profile/system options | A saved CLAIM option does not establish operational integration readiness |
| Related customer receipts | Applicable receipt-processing access and the documented oldest-invoice scenario | Do not promise that other AutoCash rules apply receipts across related accounts |

Sources: [26D selection hierarchy](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/how-is-an-autocash-rule-set-selected-and-used.html),
[26D lockbox processing](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/lockbox-underpaid-receipt-processing.html),
[26D claim setup](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/channel-revenue-management-claim-creation-and-settlement-for.html).
The lockbox guide's AutoCash subsection contains exception-condition steps that
do not correspond to the observed AutoCash page. Do not copy those steps into
this task: current UI/source and the explicit
[tolerance configuration guidance](https://docs.oracle.com/en/cloud/saas/readiness/erp/25a/fins25a/25A-fin-wn-f35758.htm)
identify Discount None, tolerance enabled and Match payment with invoice.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence verified for the exact target and candidate | Continue validation |
| Lookup | Current FSM reference-set evidence needed | Caller obtains the export through the active workflow; task validates supplied local evidence |
| Verify | Local package/candidate or current identity evidence requires checking | Validate its stated authority; no implied live operation |
| Blocked | Unknown absence, contract, target access or DFF evidence; incompatible source; conflict with existing identity | No creation, guessed source or browser fallback |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACASH.CHECK_DEPENDENCIES | decision | 40 | resolve_dependency | ready->ACASH.ENFORCE_DESIGN;blocked->ACASH.HANDLE_ERROR | ACASH.RESOLVE_REFERENCES | stop | Require successful resolver receipts and distinguish setup-only scope from operational-readiness scope |
