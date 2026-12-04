# Collections Methods reference contracts

Run Book owns inputs and orchestration; core.data-loader owns processing, immutable preview, approval and all Fusion writes. These task rules do not authorize a direct service call. Source IDs resolve in ora_input_validation.md.

## Reference evidence review

This node evaluates already obtained, target-bound evidence; it performs no REST call and invents no public endpoint. Obtain new evidence only through a read-only route explicitly selected by the active project workflow. A missing route remains a specific prerequisite for the requested change.

| Reference | Source-backed mechanism | Evidence required for this request | Failure boundary |
|---|---|---|---|
| SetCode | PreferenceServiceAMImpl.importData finds SetIdSetCodeKey then writes SetId. EO requires and validates SetId. Setup BO seed declares SetCode alternate key. | Exact set context and fresh same-target baseline; a new set needs independent target evidence or the disclosed governed import resolution path | No match leaves SetId unset; reference/mandatory validation can surface MigratorStatus error. Never create a set automatically or choose among ambiguous targets. |
| QuestionnaireCode | Methods UI fixed four-code filter; EO key QuestionnaireCode + SetId; seed key QuestionnaireCode + SetCode | Exact source-owned code and one matching update key; no dynamic question lookup | Reject out-of-scope requested change. Duplicate composite key stops. Shared import does not enforce Methods-only ownership. |
| Method choice | LOV_CollectionsMethod -> IEX_COLLECTIONS_METHODS; code stored, meaning displayed. Seed standard choices DUNNING/Dunning Plan and STRATEGIES/Strategies; customization U. | Changed/new method requires a reviewed target value receipt. Preserve unchanged target code. Known business labels normalize only within method row. | Public lookup and shared-import domain validation unqualified. Custom codes need functional meaning/engine verification; seed list is not a closed whole-column enum. |
| Default strategy | LOV_StrategyDefaultTemplate maps StrategyName to StrategyTempId | Changed/new reference requires exact target ID/name evidence in authorized set/context; keep receipt with design | Import hook does not resolve a strategy name. Do not copy an ID from another pod or substitute transactional strategy-assignment API. |
| Default collector | LOV_StryDefaultResource maps Name to CollectorId through CollectorVO MatchStatusVC status A | Changed/new reference requires exact active target collector evidence and disambiguation | No import name resolution proven. Missing or ambiguous evidence blocks this requested reference change, not an unrelated grace change. |
| BucketName / BucketSetCode | Import resolution and derived SELECT are DEFAULT_AGING_METHOD-only | No Methods lookup; preserve unrelated aging preference cells | Outside Methods-owned rows; route a requested bucket change separately. |

## Receipt checks

| Check | Required result |
|---|---|
| Binding | Evidence identifies target environment, release, exact stored ID/code, business label, relevant set/context, source artifact and review result. |
| Freshness | Evidence applies to the selected target baseline and request; reject stale, cross-pod, incomplete or ambiguous receipts. |
| Applicability | Only changed/new references require new resolution; no silent replacement or global blocker for preserved existing values. |
| Availability | Unavailable optional public preflight is not a successful zero-match. Record exact failure and use only an independently established workflow fallback. |
| Import outcome | Source contract is not a successful import. Retain exact status/log and verify persisted values using a fresh same-task export. |

## Offline receipt representation

For each changed method, default strategy or default collector, provide exactly one prerequisites row with entity IEX_APP_PREFERENCE, the applicable typed field, the exact question-specific resolver ID (RESOLVER-IEX-METHOD, RESOLVER-IEX-STRATEGY or RESOLVER-IEX-COLLECTOR), and status satisfied. Its evidence object contains reviewed=true, exact targetKey (QuestionnaireCode and SetCode), storedValue equal to the canonical requested code/ID, a nonempty logical sourceRef, baselineSha256 matching the fresh target export, and environment/release matching ProcessEnv/ProcessRelease. A collector receipt additionally requires status A. Store and review the actual routed target evidence under the project; a fabricated reviewed flag or sourceRef is not evidence. Receipts are validation inputs, never approval or execution authority. Duplicate, stale, cross-pod, mismatched or missing receipts fail before candidate preparation. Grace uses its scalar rule and needs no unrelated reference receipt.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMETH_REFS | step | 2 | evaluate_result | success->CMETH_DEPENDENCIES;failure->CMETH_ISSUES | CMETH_INPUT | stop | Evaluate applicability and target evidence for requested changed references only |
