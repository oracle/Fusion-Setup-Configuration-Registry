# Receipt Application Exception Rule Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target and privileges | Bind the project environment and verify task setup, reference-set data access, export and loader privileges without granting access |
| 2 | Duplicate source and task format | Use REST first, automatic exact-name FSM only on REST failure, and a fresh template for package format |
| 3 | Header reference set | Resolve one exact set, then construct the header and its child links |
| 4 | Rule and detail identity | Check the selected REST/FSM duplicate receipt plus parent keys, sequence identities and orphan rows in the complete candidate |
| 5 | Intended processing dependencies | Capture required downstream setup separately; this task creates the rule, not its consumer assignments |
| 6 | Data Loader handoff | Complete immutable FSM package validation and Task Hook before approval/submission through core.data-loader |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| raer_package | Current task format and code contract | Yes | CREATE | Verify | Fresh target task template supplied locally by the calling workflow | verify_exception_package_contract | CSV support does not prove field writability or code mappings | Obtain fresh task packages and resolve every requested action code before candidate generation | Package contract receipt |
| raer_set | Reference data set | Yes | Every header and child | Lookup | Successful primary REST set receipt, fresh local target FSM reference-set snapshot or qualified positive task header | resolve_exception_reference_set | Set is required; header-first resolution establishes consistent child SetCode | Provide an exact set code or select a uniquely resolved set | Canonical SetCode and displayed SetName |
| raer_parent | CREATE identity with ordered duplicate checks | Yes | CREATE | Verify | Completed primary REST receipt, or REST failure plus qualified FSM fallback receipt | verify_exception_duplicate_decision | Prevent accidental merge into an existing rule | Supply a new name within the selected set | Empty, existing, ambiguous or unknown; one valid selected-source result decides |
| raer_details | Parent/child linkage | Yes | Detail rows supplied | Verify | Complete local candidate for CREATE; qualified exact-Name target export for reconciliation | find_exception_rule_details | Children must belong to exactly one rule | Preserve row order and exact parent links | Ordered rows and linkage receipt |
| raer_create_audit | Audit fields for newly authored FSM rows | Yes | CREATE | Verify | Fresh target template and candidate CSVs checked against the source-backed column-omission contract in ora_reference_lookups.md | verify_exception_create_audit | The reviewed converter emits supplied columns; both task entities inherit session-maintained WHO fields | Omit the five audit columns from both candidate CSVs; preserve all other columns, both members and ASM metadata; never copy or fabricate audit values | Audit policy omit_who_columns, projected headers and candidate fingerprint |

## Authoring Readiness Resolution

The 2026-11-18 template-only export completed successfully and contains the same
two header-only CSVs and ASM metadata as the full export. It establishes column
shape and types. The separately reviewed task source, current shared CSV
converter and Oracle WHO documentation now establish a narrow CREATE policy:
omit the five WHO columns, allowing the importing session to maintain them.
The full source trace and exact projected headers belong to the named resolver
in ora_reference_lookups.md. All six action codes are known.

This resolves the authoring gap without asserting blank audit cells are accepted.
Source-reviewed readiness is distinct from a successful target import. Every
candidate must still pass the resolver, target compatibility checks, Data Loader
preflight, Task Hook and its approval workflow. No readiness override is needed
to compensate for an unknown audit contract. No target import round trip was
performed during this source review.

Audit serialization and duplicate coverage are separate checks. REST is the
first duplicate source. A successful complete zero does not need an FSM name
export. Only primary REST-stage failure selects the verified exact-name FSM
fallback, which the caller obtains automatically without an export-approval
prompt. Qualified fallback zero means empty; failed or unqualified fallback
evidence remains unknown. Target qualification and exact candidate validation
remain mandatory. Reference-set evidence may come from the primary REST set
receipt or the declared qualified FSM sources; do not ask users for internal IDs.

The [Oracle 26D FSM CSV guide](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
documents editing template data, preserving format and CSV members, and import
verification. The omission policy derives from the source trace, not that guide.

## Processing Dependency Boundary

These are disclosed business prerequisites for using the saved rule. A
setup-only create may finish with an explicit unassigned status. If the user
requests operational readiness, the calling implementation workflow must resolve
and validate these setups in their owning skills before declaring it ready.

| Scenario | Needed Outside This Task | Required Outcome |
|---|---|---|
| General AutoApply | Applicable system options, customer/profile or lockbox assignment; configured activities and accounting/approval limits for the intended action | Capture owner and evidence; never claim saving this rule enables processing |
| Automatic underpayment adjustment | AutoCash tolerance with Match payment with invoice, matching reference set, applicable system options and customer-site currency tolerance/reason, eligible transaction type | Coordinate the documented scenario through separate tasks; do not copy the documentation's illustrative threshold |
| Invoice-related Channel Revenue Management claims | Channel setup and integration, appropriate activities, applicable system options/profile/receipt method/lockbox setup | Validate separately and enforce review off/nonoverlap here |
| Legacy per-row activity migration | Exact ReceivablesTrxName, BUName and activity validation contract | Not part of the observed current create UI; stop rather than copy another environment's activity or invent a resolver |

Sources: [Oracle 26D underpaid receipt processing](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/lockbox-underpaid-receipt-processing.html),
[Oracle 26D claim setup](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/channel-revenue-management-claim-creation-and-settlement-for.html).

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required exact identity and fresh evidence verified | Continue validation only |
| Lookup | Current set evidence needed | Use the declared primary REST set receipt or qualified FSM reference evidence |
| Verify | Package or baseline evidence must be checked | Declared primary REST or conditional FSM evidence plus the local candidate |
| Blocked | Missing authority, unresolved identity, unsupported code or contract, stale/partial source, insufficient access | No mutation or guessed fallback |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RAER.CHECK_DEPENDENCIES | decision | 40 | resolve_dependency | ready->RAER.ENFORCE_DESIGN;blocked->RAER.HANDLE_ERROR | RAER.RESOLVE_REFERENCES | stop | Validate lookup receipts, complete set-derived fields and classify setup-only versus operational-readiness scope |
