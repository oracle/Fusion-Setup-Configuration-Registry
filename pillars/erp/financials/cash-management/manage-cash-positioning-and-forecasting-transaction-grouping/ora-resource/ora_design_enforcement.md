# Transaction grouping design enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_CE_CP_TRANSACTION_GROUPING::InterfaceColumn, ORA_CE_CP_TRANSACTION_GROUPING::Name, ORA_CE_CP_TRANSACTION_GROUPING::Description, ORA_CE_CP_DIMENSION_SOURCE::ORA_CE_CP_TRANSACTION_GROUPING.InterfaceColumn, ORA_CE_CP_DIMENSION_SOURCE::Source, ORA_CE_CP_DIMENSION_SOURCE::SourceSystemType, ORA_CE_CP_DIMENSION_SOURCE::SourceTable, ORA_CE_CP_DIMENSION_SOURCE::SourceColumn, ORA_CE_CP_DIMENSION_SOURCE::SourceDefaultValue -->
<!-- fscr-update-fields: ORA_CE_CP_TRANSACTION_GROUPING::Name, ORA_CE_CP_TRANSACTION_GROUPING::Description, ORA_CE_CP_DIMENSION_SOURCE::SourceDefaultValue -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Baseline and keys | Bind exact fresh baseline; preserve all existing slots and full source tuple identities. |
| 2 | Create allocation | Root creates derive EXT_DIM_ATTRIBUTE followed by count+1 only from a contiguous complete slot set; allocate successive slots in request order and reject collisions or drift. |
| 3 | References and policy | Check exact parent, source-specific tables, reference evidence, unique names and cube readiness. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Grouping create | Error |  | Incomplete/noncontiguous slot baseline, arbitrary requested slot, concurrent drift or collision | Derive from fresh complete baseline; do not renumber existing rows | No silent correction |
| Grouping name create/update | Error |  | Blank or duplicate exact Name in final grouping set | Choose a required unique grouping name; Name is not the import key | User correction |
| Source create/update | Error | find_grouping_by_interface_column | Exact parent missing or ambiguous | Require existing or explicit same-candidate root; child mapping key cannot be reassigned | User correction |
| New source mapping | Error |  | Reference evidence unresolved or selected source/table relation contradicted by reviewed seeds | Use source-specific enabled choices; column evidence must match selected table | No automatic prerequisite creation |
| Other application mapping | Error |  | Source/null/NOVALUE representation and nullable identity not yet established | Keep this capability unresolved; do not invent null or NOVALUE import behavior | No |
| Any mutation | Error |  | Cube is locked after extraction or readiness is unknown | Resolve through supported implementation workflow; Cash Position Data Deletion is a separate destructive task | No automatic unlock or deletion |
| Mixed/bulk request | Error |  | Any material row invalid, duplicate/conflicting request, stale baseline or unresolved identity | Atomic local preflight before candidate; no partial local candidate | User correction |
| Delete or end-date request | Error |  | No qualified CSV removal path; no lifecycle/end-date field | Report unsupported end-date and unresolved physical-delete mechanism separately; never invoke UI delete which renumbers slots | No |
| String size ambiguity | Error |  | Requested value depends on an unproven UI/import limit or byte/character unit | Show exact source precision and uncertainty; no guessed limit or silent truncation | No |
| Successful local preflight | Information |  | Import may allow partial failure | Local atomic preflight does not imply server transaction atomicity; reconcile every requested and preserved row | No automatic retries |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_grouping_by_interface_column | Source mapping requested | Exact parent InterfaceColumn | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TG.DESIGN | step | 50 | design_enforcement | pass->TG.DONE;fail->TG.ISSUES | TG.DEPENDENCIES | stop | create or update |

## Evidence

- SRC-CS-UIAM: CubeDimensionAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-IMPORT: CubeExtensibilitySetupServiceAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-DOC-HELP: https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/how-you-set-up-cash-positioning-and-forecasting.html
- SRC-DOC-OVERVIEW: https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/overview-of-cash-positioning-and-forecasting.html
- SRC-CS-LOOKUPS: CeLookupTypeSD.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-TABLE-P: ce_cp_cube_dimensions.table; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.

## Audit transport boundary

The complete source/template/export schema remains authoritative. Derive import CSV headers by omitting only the ten audit fields explicitly mapped to evidence in e2e-adapter.json/importProjection. Preserve all business/key fields in template order, every CSV member, header-only unused members and native metadata bytes. Reject arbitrary header subsets or audit input values. Keep export and import fingerprints separate. This transport change has offline qualification only; it does not identify the redacted failed bind or qualify live create. A new attempt requires fresh exports, exact design confirmation, candidate-specific approval, one submission and complete fresh-export reconciliation.
