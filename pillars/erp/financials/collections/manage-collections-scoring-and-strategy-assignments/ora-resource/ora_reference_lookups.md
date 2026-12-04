# Manage Collections Scoring and Strategy Assignments

Evidence: refreshed PT source label FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261102.1801.S; deliverable 26.10. Target export observed 27A; deployed compatibility remains unverified. SRC-ADE-REFRESH-VERIFIED and SRC-DEVELOPER-HELPER-CONFIRMATION establish source applicability and trusted framework results; helper internals were not independently reviewed.

## Task Nodes

|Rule ID|Node Type|Sequence|Action Type|Transitions|Prerequisites|On Failure|Applies When|
|---|---|---|---|---|---|---|---|
| ASSIGN-LOOKUPS | step | 30 | evaluate_result | success->ASSIGN-DEFAULTS | none | stop | Every requested create or update |

Read-only source contracts below are import-framework or reviewed UI mappings, not invented REST endpoints. Use sanctioned authenticated read-only lookup evidence; if unavailable, obtain governed reference verification before preview. Never create master data as a side effect.

## Local Lookups

|Resolver|Runs When|Source Values|Match Rule|Values to Fill|If No Match or Many Matches|
|---|---|---|---|---|---|
| assignment_business_unit | Name supplied | BusinessUnitPVO.BuAltKeyByName(Name, EnterpriseId) | Exact Name plus tenant EnterpriseId; helper result trusted | BusinessUnitId -> BuId inside FSM import | Stop affected row; do not guess ID or tenant |
| assignment_profile_class | Name1 supplied | CustomerProfileClassVO.AltKey(Name1) | Exact existing profile-class name | ProfileClassId inside FSM import | Stop affected row; no synthetic -1 generation |
| assignment_score | ScoreName supplied | ScoreVO.AltKey(ScoreName) | Exact master name; UI eligibility checked separately | ScoreId -> ScoreFormulaId inside FSM import | Stop affected row |
| assignment_strategy_group | GroupName or segment group supplied | StrategyTemplateGroupVO.AltKey(GroupName) | Exact name per supplied group; UI category/level/set eligibility separately verified | GroupId -> corresponding StrategyGroupId inside FSM import | Stop affected row |
| assignment_ledger_currency | Amount context supplied | BU LOV joins GL_LEDGERS primary ledger | Exact approved BU primary ledger currency | Explicit segment and predelinquent currency codes | Stop affected amount row; no fallback currency |
| assignment_business_level | Business level supplied | BusinessLevelVVO on IEX_LOOKUPS_V and IEX_OBJECT_CODES | PARTY=Customer; IEX_ACCOUNT=Account; IEX_BILLTO=Site; only task UI choices | BusinessLevelCode | Stop; Transaction is outside task UI choices |
| assignment_dff_context | DFF intent supplied | Exact assignment DFF definition/context/segment evidence from its supported owner | Request-bound effective context and physical columns; conditional mapping proof only | AttributeCategory, Attribute1 through Attribute15 | Stop affected intent on missing or ambiguous evidence; no inferred configuration |
| assignment_reference_scope | Reference supplied or eligibility context changed | Reviewed current owner lookup/read evidence and current exact-task baseline | Exact field/value/operation/target/environment/baseline/effective-context binding, complete scope, one eligible match | Name, Name1, ScoreName, GroupName through GroupName3 and applicable currencies | Stop on missing, conflicting, stale-scope, incomplete, ambiguous or ineligible evidence; no live lookup is invented |

## Live Lookups

|Resolver|Runs When|Source Values|Request Path or URL|Requested Fields|Match Rule|Values to Fill|If No Match or Many Matches|
|---|---|---|---|---|---|---|---|

## Lookup Execution Rules

|Situation|What Happens|
|---|---|
| Import reference mapping | ManageSegmentServiceAMImpl resolves names then updates AltKey and calls readXML; only non-null helper rows map IDs |
| Public preflight absent | FSM import resolution is authoritative; do not claim public API eligibility proof |
| Blank reference or duplicate handling | Exact helper edge behavior is not independently established; preserve baseline and block uncertain candidate |
| All Others | UI synthetic -1 rows are not proof of portable import input |
| Complete verified zero-match | Classify the exact reference as MISSING; use Prerequisite Ownership and Handoff and Continuation in ora_dependency_readiness.md. For requested PROFILE creation, return the explicit manual user step; no direct creation by this resolver |
| Incomplete, failed or ambiguous read | Classify as BLOCKED, not missing; report exact affected fields and required evidence; do not create a replacement |
| After owning-task or manual-profile completion | Re-read applicable references and their eligibility for the retained parent/environment context before assignment preview; a manual completion statement or import status is not business verification |

## Request-bound Reference Verification

Create requires nonblank Name, Name1, ScoreName and GroupName because the import
hook maps these to mandatory EO IDs. Do not infer blank-import defaults, create
UI-only sentinel rows or recreate global/default rows from absent names. Existing
default rows can be updated narrowly while preserving unrelated exported names.
Predelinquent input keeps its additional source-backed requirements; no hidden UI
default is substituted for a mandatory import mapping.

For each supplied reference, and for affected retained references after Name,
Name1, BusinessLevelCode, StartDate, EndDate or PredelinqFlag changes, obtain one
operation-scoped prerequisite record with exact entity, field, existing resolver
and operationId, status satisfied. Its evidence object contains:

- schemaVersion assignment-reference-evidence-v1;
- environment equal to resolvedScope.environment;
- baselineSha256 equal to the current exact-task package hash;
- targetKey equal to the operation target, referenceValue equal to the effective
  exported/supplied field value, and context equal to assignment_dependency_context;
- nonblank sourceReference and lowercase64-hex sourceSha256;
- scopeComplete true, integer matchCount1, and eligible true.

The context captures Name, Name1, BusinessLevelCode, StartDate, EndDate and
PredelinqFlag. Dates use canonical ISO calendar days, accepting the evidenced CSV
calendar format at the export boundary. Every supplied reference is checked; a
context change expands the check to common references, populated low/high/predelinquent
groups and applicable amount currencies. Each group is independently qualified.
Actual LOV eligibility predicates remain those in the reviewed source; an evidence
context field is not a new product restriction. A changed assignment date requires
renewed scoped evidence, not an invented rule that formula dates span the assignment.

The owner must verify actual artifact contents, exact match, authorized scope,
freshness, source predicates and target identity through its supported route.
Runtime validates this evidence contract and baseline/context binding; it does not
fetch a URL, authenticate a caller, compute every remote LOV predicate or turn
synthetic records into pod proof. Generic prose, override status, failed reads,
zero/many matches, eligible false, incomplete scope, another baseline/context or
another operation cannot satisfy this gate. Missing owner routes remain blockers.

Explicit blank/clear and -1 sentinel reference changes have no proven portable
mapping and stop. Unchanged blank/default references are not guessed: when their
context changes, qualify their exact existing-row meaning through the owner or
stop. When references and context are untouched, preserve them without a new
blanket dependency check. Amount branches require explicit verified currencies.

Independent candidate validation checks actual context/value bindings again.
For rollback that changes references or eligibility context, supply fresh inverse
proofs via the task CLI's optional --dependency-evidence JSON containing only a
prerequisites array. Bind them to RB-OP IDs and the actual current/post-forward
export. Forward evidence is not silently renewed or reused as inverse authority.
Normal design confirmation, exact-candidate approval, monitoring and reconciliation
remain separate. Unrelated/DFF-only rollback retains its existing behavior.

## Conditional Assignment DFF Evidence

Source DescriptiveFlexfieldSD.xml and the StrategyAssignmentMatrixEO binding
identify application `695`, DFF `IEX_STRATEGY_ASSIGNMENT_MATRIX`. All16 raw string
columns have precision150. Never copy another task's context length, configured
context, segment meaning or value-set choices.

Evaluate DFF evidence when an operation supplies AttributeCategory or Attribute1
through Attribute15. Unrelated updates preserve existing DFF values without a new
populated-DFF check. Create may omit optional DFF input; this does not establish
blank-import defaults or globally optional deployed segments. If requirements or
target metadata identify mandatory deployed segments, resolve them before preview.

For the ordinary evidence-backed route, prerequisites contain exact entity, a
requested DFF field, resolver `RESOLVER-ASSIGNMENTS-DFF`, operationId, status
`satisfied`, and structured evidence. Prose, context-name lists, another operation
or environment, and generic override labels are not context/column proof.

The evidence object contains schemaVersion `assignment-dff-context-evidence-v1`,
applicationId695, flexfieldCode `IEX_STRATEGY_ASSIGNMENT_MATRIX`, environment equal
to resolvedScope.environment, nonblank sourceReference, lowercase64-hex sourceSha256,
and contexts mapping exact context codes to explicit Attribute1...Attribute15 column
arrays. Optional globalSegments lists verified global columns. Conflicting records,
duplicate columns, unknown columns and ambiguous selected global/context mappings stop.

The owning workflow must obtain and review the referenced current artifact through
its supported provider. Runtime checks supplied structure and request binding; it
does not fetch the source artifact, authenticate its author or verify a live pod.
Synthetic fixtures must stay labelled synthetic and cannot qualify target state.

Use the effective row: supplied values over the fresh baseline. A segment update
may retain its existing exact context. Context-sensitive values require a proven
nonblank effective AttributeCategory and exact column mapping. Global-only values
may use proven global columns without inventing a context. A supplied nonblank
context must be proven even without segment changes. A context switch rechecks
retained populated segments; do not silently remap or clear them.

Explicit blank/null DFF input remains unresolved clear/import intent. For updates,
retain the existing exact field/operation-bound informed FSM application-validation
option, warnings, environment authority and normal design/candidate approvals.
That option does not waive known scalar constraints, prove the mapping, authorize
an import or permit automatic retry. Malformed/contradictory supplied proof is not
accepted as valid evidence. Omission preserves the baseline value.

Context/column mapping is separate from deployed requiredness, value-set membership,
data type/format, configured segment limits, deployment and import clearing. Obtain
applicable evidence through Core DFF/Value Sets owners and disclose named unresolved
requirements. Do not close the general26-field checkpoint from structural tests.
A successful export with zero configuration rows is insufficient DFF evidence.

Normalize, build and independent candidate validation enforce the mapping. Existing
preservation and reconciliation cover unrequested values and rows. This task does
not configure or deploy DFFs or create prerequisites.

DFF updates require the fresh baseline even when the supplied context is explicit.
For a nonblank update rollback, bind the same source-qualified mapping to the
inverse operation ID and revalidate restored values against the actual current
export. This is offline rollback derivation, not fresh target evidence or import
approval. A restoration that requires blank/clear intent remains unresolved and
does not automatically copy a forward override or authorize an execution.
