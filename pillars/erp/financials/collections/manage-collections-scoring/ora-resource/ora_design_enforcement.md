# Scoring design enforcement



<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_COLLECTIONS_SCORING_COMPONENTS::EnabledFlag, ORA_COLLECTIONS_SCORING_COMPONENTS::ORA_IEX_SCORE.ScoreName, ORA_COLLECTIONS_SCORING_COMPONENTS::ScoreCompName, ORA_COLLECTIONS_SCORING_COMPONENTS::ScoreCompWeight, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ActiveFlag, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::EntityName, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ORA_IEX_SCORE.ScoreName, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ObjectFilterName, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ObjectFilterType, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::SelectColumn, ORA_IEX_SCORE::EnabledFlag, ORA_IEX_SCORE::JtfObjectCode, ORA_IEX_SCORE::OutOfRangeRule, ORA_IEX_SCORE::ScoreDescription, ORA_IEX_SCORE::ScoreName, ORA_IEX_SCORE::ScoreRangeHigh, ORA_IEX_SCORE::ScoreRangeLow, ORA_IEX_SCORE::ValidFromDt, ORA_IEX_SCORE::ValidToDt, ORA_IEX_SCORE::WeightRequired, ORA_IEX_SCORE_COMPONENT_DTL::NewValue, ORA_IEX_SCORE_COMPONENT_DTL::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompName, ORA_IEX_SCORE_COMPONENT_DTL::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompWeight, ORA_IEX_SCORE_COMPONENT_DTL::ORA_IEX_SCORE.ScoreName, ORA_IEX_SCORE_COMPONENT_DTL::RangeHigh, ORA_IEX_SCORE_COMPONENT_DTL::RangeLow, ORA_IEX_SCORE_COMPONENT_DTL::Value, ORA_IEX_SCORE_COMP_PARAM::Code, ORA_IEX_SCORE_COMP_PARAM::Description, ORA_IEX_SCORE_COMP_PARAM::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompName, ORA_IEX_SCORE_COMP_PARAM::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompWeight, ORA_IEX_SCORE_COMP_PARAM::ORA_IEX_SCORE.ScoreName, ORA_IEX_SCORE_STATUS::DelStatus, ORA_IEX_SCORE_STATUS::ORA_IEX_SCORE.ScoreName, ORA_IEX_SCORE_STATUS::ScoreValueHigh, ORA_IEX_SCORE_STATUS::ScoreValueLow -->
<!-- fscr-update-fields: ORA_IEX_SCORE::EnabledFlag, ORA_IEX_SCORE::ScoreDescription, ORA_IEX_SCORE::WeightRequired -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Operation scope | Keep source-backed create/update intent; evaluate each requested field and entity independently. |
| 2 | Preservation and dependencies | Bind complete identity and fresh baseline; validate exact reference/choice contracts. |
| 3 | Readiness | Resolve hard identity/mapping controls; retain eligible business-validation uncertainty through only the governed contract. No direct write is owned here. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Formula/component identity | Error | resolve_scoring_parent | Missing or inconsistent parent tuple, duplicate identity, stale baseline or requested rename/key behavior lacking evidence | Use complete business identity; component weight and descendant references must share exact serialized representation. Backend EO identity excludes weight. Sources: SRC-BIN-26D-CSV-PARENT-LINKS; SRC-26D-BO-IDENTITY-REVIEW. | No guessed identity or silent rename. |
| Component selection | Error | resolve_scoring_component | TBD current definition eligibility or unresolved reference/ambiguity behavior | Validate existing definition separately from importer resolvability. Do not maintain Scoring Data Points through this task. | No prerequisite creation inferred. |
| Known weight rule | Error |  | Documented/UI weight total rule is unmet when weighting applies | Weights use fractions with total 1 under the documented/UI design contract; FSM enforcement remains unproven. Per-component production ROUND(...,2) differs from UI sample arithmetic. Sources: SRC-26D-PRODUCTION-SCORING; SRC-26D-UI-VALIDATION; public 26D scoring documentation. | Do not normalize user weights silently. |
| Ranges and mapped values | Error |  | TBD field-specific overlap/gap/clear/expression and range-boundary validation where not established | Production range mapping is inclusive SELECT INTO; multiple matches/errors can skip contribution. Numeric NewValue mapping and per-contribution rounding are evidenced; arbitrary expression grammar is unqualified. Source: SRC-26D-PRODUCTION-SCORING. | No invented expression or implicit range repair. |
| Supplied child create | Error |  | Required weight/status-low/status-high/NewValue missing or blank; component weight outside the declared 0.01-to-1 interval; status low greater than high | Require the four source-backed inputs, preserve optional Value/Description semantics and validate known deterministic constraints. Arbitrary mapped-value expression grammar remains unresolved. Source: SRC-26D-CHILD-CREATE-FIELD-TRACE. | No invented defaults, omission repair or metadata input. |
| Formula scope | Error |  | Task request is conflated with another task, or BU/set is invented as formula identity | No BU/set column exists in the acquired six CSVs. BU applies to scoring execution policy context separately. Sources: package metadata; SRC-26D-SCORING-ESS. | Clarify real scope rather than inventing it. |
| Candidate parent closure | Error |  | A supplied child lacks its included parent, a parent serialized key is duplicated/colliding, or a descendant weight spelling differs | Validate root and component links before ZIP creation and independently on candidate read-back. Preserve exact strings and distinguish CSV parent identity from EO alternate identity. Source: SRC-BIN-26D-CSV-PARENT-LINKS; SRC-LOCAL-SCORING-PARENT-PREFLIGHT. | Do not insert unrequested parent values. Tuple-alias rejection is a conservative task guard, not an inferred Oracle validator or live qualification. |
| Lifecycle | Error |  | Physical deletion, arbitrary child replacement or guaranteed atomic rollback is asserted without evidence | Create/update are source-backed; omitted XML and CSV nulls differ. Unknown lifecycle remains unresolved, not product-prohibited. Sources: SRC-BIN-26D-MIGRATOR; SRC-BIN-26D-ADF-XML. | No automatic compensation or uncertain retry. |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_scoring_parent | Identity or hierarchy references | Exact existing snapshot identity, included candidate parent closure and preservation evidence | ora_reference_lookups.md |
| resolve_scoring_component | Requested existing component | One exact current exported definition name with its applicable definition attributes | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCORING.DESIGN | step | 50 | design_enforcement | success->SCORING.ERRORS;failure->SCORING.RETURN_ISSUES | SCORING.DEFAULTS | stop | Requested create or update within this exact task |
