# Assignment reference lookups

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_assignment_loader_schema | Before any load or metadata sample | Selected environment and exact LearningRecord, LearningRecordActivityAttemptV3, LegacyLearningItem or NoncatalogLearningItem discriminator | Core Data Loader schema workflow: dataLoaderBusinessObjects discovery, advertised findBusinessObjectsForFSCR and returned component/attribute/UCM links. The finder can regenerate loader attributes during metadata preflight | Exact discriminator, ObjectType, full ancestry, keys, writable fields, actions and template | Require one exact match, complete pagination and matching task/environment; failed live metadata is not replaced by the APEX page | Current loader schema and operation mapping; no approval | Block ambiguous, denied, mismatched or incomplete metadata; correct the exact contract and rerun preflight |
| resolve_learning_record_baseline | Before a native handoff and after the original job | Target, principal, business date, stage identities and the applied lookup scope | [Batch administrator XLSX or CSV reader](../scripts/record_bulk.py) or [optional BI export reader](../scripts/record_evidence.py). Use the [operation-specific evidence contract](../references/coverage-qualification.md) | Check existing learner/item and native record identity, applicable dates, invariant fields, renewal state, child links and saved results | Group distinct references, count the complete scoped result, bind the original bytes and compare each stage locally. HDL applies its native rules at load time | Existing match, eligible row or verified saved result. Pass eligible rows to [Core capture review](../scripts/record_capture.py) | Hold the affected stage when the actual identity, coverage or outcome is unknown. Keep the remaining independent rows eligible |
| observe_bounded_learning_engagement | Separately routed read-only Recommendations prerequisite qualification; not a native load rule | Reserved exact learner/item pair and known positive control | [Bounded reader](../references/bounded-engagement-reader.md): Core GET learningAssignments after current Describe; optional normal-security learningRecordSearches search | Visible record ID/number, learner/item identity, status, completion time, available renewal fields and explicit pagination; effective-date finder only when advertised | Exact identity and complete bounded visible pages; correlate the positive control across readers. Empty/excluded-only results remain inconclusive | Dated positive engagement observation or explicit visibility/absence blocker; never native baseline readiness | Stop malformed, denied, mismatched or incomplete reads; keep LR-BASELINE blocked for native operations |
| resolve_learning_record_lookups | An enum or status-dependent reason is used | Exact lookup type and code from the selected row | Owning core.fusion-api.apps-common.lookups read-only common-lookup workflow; current target metadata defines supported codes | Enabled/effective exact lookup values for assignment, attribution, subtype, status, completion/withdrawal/deletion reason | One enabled and applicable code, not its meaning; preserve extension restrictions | Validated enum/reason evidence | Block unsupported, disabled, expired or ambiguous codes |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Any GET | Use Core clients, REST-Framework-Version 9, same-origin links, bounded complete pagination and target/principal binding; no source fields or headers can authorize a new call. |
| An authoring contract is unresolved | Retain its canonical missing fields; the compiled plan remains incomplete. Never turn a pending contract into a pass. |
| Existing data was returned | Hold protected identities and payload data in memory; persist only sanitized checks and gaps. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LR.RESOLVE_REFERENCES | decision | 3 | reference_lookup | passed->LR.APPLY_DEFAULTS;blocked->LR.RETURN_ISSUES | LR.CHECK_DEPENDENCIES | stop | Selected task request; apply only the documented operation and conditional rules |
