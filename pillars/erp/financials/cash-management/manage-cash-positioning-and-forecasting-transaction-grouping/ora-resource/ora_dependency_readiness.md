# Transaction grouping dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Fresh exact-task baseline | Validate complete task/schema/environment/release and bind baseline hash; no stale allocation. |
| 2 | Parent grouping | Resolve exact existing InterfaceColumn or an explicitly requested same-candidate create. |
| 3 | Source reference evidence | Require applicable candidate-specific application/source/table/column evidence; preserve partial mechanism boundaries. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TG_PARENT | Exact grouping parent | Yes | Source requested | Lookup | Fresh complete exact-task baseline plus explicit same-candidate root creates | find_grouping_by_interface_column | Import child links to grouping alternate key | Select exactly one parent; never create it implicitly | Child parent-reference column |
| TG_SOURCE_EVIDENCE | Applicable source reference evidence | Conditional | New source mapping or changed reference | Blocked | Candidate-specific evidence selected by active reference validator |  | Automatic import lookup enforcement remains unqualified | Provide reviewed environment evidence or retain a visible blocker; no invented automatic API | Verified application/source/table/column evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact baseline parent or complete eligible reference evidence exists | Read-only routed lookup only; no implicit prerequisite creation |
| Blocked | Parent ambiguous/missing or applicable reference evidence unresolved | No candidate with material uncertainty |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TG.DEPENDENCIES | step | 40 | resolve_dependency | pass->TG.DESIGN;fail->TG.ISSUES | TG.REFERENCES | stop | create or update |

## Evidence

- SRC-CS-AM: CubeExtensibilitySetupServiceAM.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-IMPORT: CubeExtensibilitySetupServiceAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-COLUMNS: SelectTableColumnPVO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-UICVO: CashPositionDimensionSourceVO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
