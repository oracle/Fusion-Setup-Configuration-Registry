# Standalone sales pool exclusion rules — design enforcement

## Design Rules

| Condition | Required Action |
| --- | --- |
| Request is for standalone sales pool exclusion | Identify which standalone sales lines the proposed rule would exclude from observed standalone selling price calculation. |
| A create, update, criterion removal, retirement, or predicate edit is requested | Stop before candidate construction until operation-specific identity, writable fields, side effects and preservation are established. |
| An existing row is absent from proposed changes | Preserve its original scope and values. Omission cannot authorize deletion. |
| Package inspection completes | Report structural findings. A persisted setup change and its downstream calculation effect require separate evidence. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSPE.DESIGN | decision | 40 | design_enforcement | inspection_complete->SSPE.INSPECTED;replay_qualified->SSPE.REPLAY_HANDOFF;mutation_unqualified->RETURN_ISSUES | SSPE.READY | stop | Classify local inspection, qualified unchanged replay or an unqualified mutation |

## Unchanged replay

Select `replay_qualified` only for an explicit request to replay the original, unedited current-data ZIP from the same target, using its exported filename. The qualified 27A case contains one existing disabled query with a case-sensitive Document Ship To Customer Number equality condition. Compare the eight CSV members to a fresh same-task baseline, including scoped parent keys, `QueryName`, `QueryUserName`, `EnabledFlag=N`, the exact serialized `SelectStatement` and all other rows and values. A different query shape, content change, ambiguous match or target mismatch goes to `RETURN_ISSUES`. A request for inspection alone goes to `SSPE.INSPECTED`.

At `SSPE.REPLAY_HANDOFF`, present the target, exported filename and digest of the immutable ZIP to `core.data-loader` for its normal preview and approval. After a successful import, re-export through `shared.setup-export.task-level-export`. Require exactly one matching disabled rule with the original scoped query identity and serialized condition, and reconcile all eight CSV members against the baseline for unexpected changes. Record any difference or uncertain result before considering a retry.

## Workbook guidance

A top-level criterion points to QUERY/QueryId. A nested criterion points to GROUP/CriteriaId. Preserve GROUP versus ITEM, parent type, conjunction, operand types, sibling identity and order. Report cycles, unresolved parents or ambiguous scope. CurrentCriteriaVO is editor state. RuleEngineResultVO represents evaluation output.

Read requests must avoid editor initialization, new transactions that modify setup, validation that executes configured SQL, and rule evaluation. The initializer can insert a group and commit. Use the documented field contracts to explain a proposed search, including typed operators, related-row quantifiers, null handling, stable root sorting and a caller-bound cursor. A missing authorized execution adapter leaves the request at design or local export inspection.

For an unshipped-order request, establish the target attribute, document type, value interpretation and serialized criterion. Ship-to names and numbers describe destinations. The initial editor SQL supplies no business predicate. Preserve a requested disabled state explicitly in the review.
