# Assignment UI parity and recovery contract

This task-specific semantic extension supplements the existing field,
reference, DFF, preservation and exact-candidate approval contracts.
It performs offline checks only and does not connect to Fusion.

## Changed end date: GAP-06

ManageSegmentMatrixBean.validateEndDate and validateEndDatePredelinq compare
the entered non-null date with the current UI calendar day (lines 505-598 in
the inspected source). A new or changed nonblank EndDate requires an explicit
strict ISO calendar day at resolvedScope.validationDate. The owning workflow
must establish that target day for the intended environment; workstation time
is not an automatic substitute. Offline fixture dates are not live target
evidence. Refresh the reviewed date context before delayed execution and
regenerate/reapprove when its business validity changes.

Reject an EndDate before that day; equality is allowed. An unchanged carried
historical EndDate does not trigger this value-change rule. Existing start/end
ordering and strict date/transport checks remain in effect.

## Enabled business scope: GAP-07

Validate the final effective baseline plus all proposed operations together.
Apply to new enabled rows and updates changing enabled state, scope or dates.
Disabled rows do not conflict. Existing untouched duplicate rows do not block
an unrelated request merely because they are present in the export.

The source validates delinquent and predelinquent rows separately:
- Delinquent scope: BusinessLevelCode, BU, profile class.
- Predelinquent scope: BusinessLevelCode and BU; the source omits profile class.
- A null PredelinqFlag belongs to the non-predelinquent branch via the UI VO
  NVL(PREDELINQ_FLAG,'N') filter. This is not a write/default of that column.

Use the exact source date predicate, including inclusive endpoints:
both ends absent; left open and right end >= left start; right open and right
start <= left end; or both finite and (right end >= left start OR right start
<= left end). The final OR is literal source behavior and rejects some disjoint
finite windows too. Do not describe it as a conventional interval intersection,
silently change it to AND, or claim general date-window parity beyond this
inspected predicate. Product-owner clarification is needed before changing it.

Portable exported BU/profile display identities are compared exactly. Do not
invent IDs or equate blank exports to -1 sentinels. Existing target-bound
reference resolution remains mandatory; offline checks cover supplied baseline
scope and cannot establish completeness of unseen target rows or aliases.

## Predelinquent currency omission

PredelinqStrategyAssignmentMatrixUIVO.LOV_BuId1 derives both BuId and
PredelinqCurrencyCode from BusinessUnitId/CurrencyCode (lines 160-177).
The inspected importData route does not establish the same automatic currency
derivation. On predelinquent Create with an amount, the normalizer may fill an
omitted PredelinqCurrencyCode only from one satisfied existing
RESOLVER-ASSIGNMENTS-BU-CURRENCY receipt for that exact operation. The unchanged
reference validator must verify its value, target, environment, baseline,
effective context, scope, match count and eligibility. Add the value/source to
explicitDefaults and the immutable preview. Never hardcode USD, derive from a
BU display name, replace explicit input/blank, or accept ambiguous evidence.

## Reverse-update safety

Before deriving a reverse Update, require every selected current business field
to match the confirmed forward result, allowing only the existing typed-date
transport equivalence and system audit exclusions. Missing forward persistence
or selected-row drift stops preparation; no automatic overwrite or retry.
Existing inverse-reference and DFF evidence checks still apply.

## Evidence and limits

Fusion source family: fin/components/receivables/iex/setupQuestionnaire.
Files: ManageSegmentMatrixBean.java, PredelinqStrategyAssignmentMatrixUIVO.xml,
StrategyAssignmentMatrixUIVO.xml,
StrategyAssignmentMatrixAMImpl.java and ManageSegmentServiceAMImpl.java,
resolved with native ade codesearch in FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.
View-source hashes and full provenance are retained in the repair evidence.
This does not establish deployed-build parity.

Historical request 257347 failed with generic JBO-56012/JBO-26041 diagnostics.
Its retained readback records 17 unchanged rows and no new assignment. Neither
Enabled omission nor currency omission is established as the SQL cause.
The separately reported unknown rollback outcome likewise remains unresolved
without request-bound authoritative diagnostics/readback. Do not relabel either
historical result as passed because these offline guards pass.
