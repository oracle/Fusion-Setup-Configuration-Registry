# Scoring Data Points reference resolution

Sources SDP-SCOPE, SDP-TRANSPORT, SDP-CODE and SDP-UI resolve in ora_input_validation.md. SDP-EXPORT-RESOLVER establishes the supported export-backed local resolver. The invoking workflow obtains fresh current data through shared.setup-export.task-level-export before evaluating these task rules. This resolver does not call or require an undocumented scoring-data-point REST endpoint.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_existing_scoring_data_point | Before any update candidate | Explicit ScoreCompName; authorized environment/release; successful fresh exact-task current-data export and its process-bound manifest supplied by SDP_INPUT | Compare ScoreCompName exactly and case-sensitively in ORA_IEX_SCORE_COMP_TYPE.csv; require exactly one row; require unique primary names, unique child parent/Language keys and every child parent present | Immutable ScoreCompName, observed ActiveFlag, all unchanged primary business values, linked translations and complete unrelated-row preservation baseline; bind to baseline SHA-256 and export process | Stop the whole request; never create, upsert, select the first ambiguous row or guess |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Baseline acquisition | Invoke shared.setup-export.task-level-export for TaskCode ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS with data mode; its shared engine creates setupTaskCSVExports, polls the returned process and downloads FileContent. A template export cannot resolve an existing identity |
| Source provenance | Require the successful process result, exact downloaded archive SHA-256, task identity, source ProcessEnv and ProcessRelease to agree with the authorized target context. The invoking workflow binds metadata ProcessEnv to its configured environment; a caller-supplied manifest label alone is insufficient |
| Freshness | Obtain a new export for this design attempt and another after each forward or reverse update. Older exports, changed environment/release, changed archive bytes, uncertain earlier writes or detected concurrent changes invalidate the baseline and design; obtain fresh evidence and approval |
| Local evaluation | Evaluate the validated SDP_INPUT baseline using the match rule above. The shipping manifest and normalize commands validate package and exact existing-key structure; the invoking workflow verifies process provenance and freshness before passing the baseline. Do not infer these contextual checks from normalize alone |
| Preserved values | Keep the complete original primary and translation baseline for read-back reconciliation. No SQL/function text is executed and no preserved field is offered as a mutable input |
| Readiness boundary | Successful identity resolution proves target existence in that process-bound snapshot. It does not prove import merge behavior, preservation of omitted translations or unrelated rows, consumer behavior, release compatibility, or authorization to submit |

## Choice mapping

| Field | Source | Mapping | Limit |
|---|---|---|---|
| ActiveFlag | SDP-UI static checkbox ValueList | Enabled -> Y; disabled -> N | Explicit requested value required. No new lookup for preserved fields. UI mapping does not prove FSM enum validation or field whitelist |

Do not resolve or expose SQL text, function flags, object level or translations as mutable inputs. IEX_LOOKUPS_V / IEX_YES_NO remains UI lookup evidence; it is not a public import-resolution fallback.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SDP_TARGET | step | 2 | evaluate_result | success->SDP_DEPENDENCIES;failure->SDP_ISSUES | SDP_INPUT | stop | Classify validated process-bound baseline from SDP_INPUT by find_existing_scoring_data_point; SDP-EXPORT-RESOLVER, SDP-TRANSPORT, SDP-CODE |
