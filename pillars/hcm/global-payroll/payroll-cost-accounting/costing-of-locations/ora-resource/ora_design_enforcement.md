# Location Costing Design Enforcement

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by LCP.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.26.10.0 | Compare the five numeric components as an integer tuple against (11, 13, 26, 10, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at LCP.RELEASE_BLOCKED before task input validation, costing or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fix operation | Preserve the operation selected before the first lookup; Create may stop for an explicit Update-or-Correct choice but may not switch silently. |
| 2 | Validate branch evidence | Require only the exact lookup outputs declared for that operation and reject evidence from another branch. |
| 3 | Enforce costing policy | Validate effective dates, distributions, physical identity, history scope, and destructive intent. |
| 4 | Gate handoff | Require an active authorized import workflow, current template validation, immutable preview, and fresh approval. This resource does not build or execute the import. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Query | Error | query_location_costing | The request attempts a mutation, current-state identity is ambiguous, or the resolver reports invalid or incomplete normalized state. | Return the complete read-only parent/distribution, including a proven empty distribution, or proven parent absence without a second GET. Apply the owning resolver contract rather than demanding a raw array. | Yes |
| Create | Error | resolve_location_source | Location evidence is not the complete no-Costing pattern, account input is empty or invalid, the total exceeds 1, or required Set and KFF dependencies are absent. | Continue only from complete Create-absence evidence; otherwise require an explicit Update or Correct request. | Yes |
| Update | Error | query_location_costing | CompleteCurrentState, exact current parent binding, SetCode, KFF layout, effective date, nonempty replacement distribution, generated sequence, or future-change directive is missing. | Use the normalized resolver outputs bound to the same observed parent and validate the full replacement collection before handoff. Preserve raw existing state; compare proportions with the resolver's separate derived values when needed. | Yes |
| Correct account MERGE | Error | query_location_costing | CompleteCurrentState, exact parent-bound account action scope, resolved SourceSubType, a positive resolved or explicit SubTypeSequence, current KFF layout, or one-action scope is missing. | Use the complete normalized resolver evidence, preserve raw returned state and its bound identity, and use the normalized returned sequence or the existing positive explicit-value rule when missing. Do not generate a sequence from normalized row order. | Yes |
| Correct child DELETE | Error | query_location_costing | The child is not selected from complete normalized current-state evidence, its parent-bound physical identity is incomplete, every current child would be removed, or confirmation is not literal true. | Delete one bound child only; treat removal of the complete allocation as Zap. Use observed parent binding when parent-only fields are not repeated on the child. Do not require a runtime KFF describe lookup. | Yes |
| End Date | Error | query_location_costing_history | History is incomplete, the target is not the latest effective parent, the requested end is outside the returned range, ReplaceLastEffectiveEndDate is not Y, or confirmation is not literal true. | Recompute the target from the same complete history and re-preview. | Yes |
| Zap | Error | query_location_costing_history_accounts | History or CompleteHistoryAccountFanout is incomplete, a historical parent lacks one exact normalized detail, parent-bound physical child identity cannot be preserved, template validation fails, or confirmation is not literal true. | Use complete history and normalized fan-out, retaining explicit childless parents and every distinct parent-child binding; validate preserved raw fields and required bound parent keys with the current template. Do not add KFF resolution or a comparison-based rewrite of DELETE state. | Yes |
| Delete or ED Split | Error | | No supported standard contract was provided. | Stop without substituting direct REST or another business object. | No |
| Mutation handoff | Error | | The active workflow, template validation, immutable artifact, target environment, or fresh exact approval is missing. | Remain at the handoff gate. The ora-resource files do not construct DAT or ZIP files and do not call Data Loader. | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_location_source | Create | CreatePresenceResult; LocationId; LocationCode. | ora_reference_lookups.md |
| query_location_costing | Query, Update, or Correct | CurrentParent; CurrentAccounts; CurrentAccountBindings; CurrentAccountKffItems; CurrentAccountProportions when applicable; CompleteCurrentState; PhysicalAccountIdentity; ReturnedSubTypeSequence. | ora_reference_lookups.md |
| query_location_costing_history | End Date or Zap | EffectiveHistory; HistoricalParentKeys; LatestEffectiveParent. | ora_reference_lookups.md |
| query_location_costing_history_accounts | Zap | ZapHistoryParents; ZapHistoryAccounts; ZapHistoryAccountBindings; CompleteHistoryAccountFanout. | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCP.CHECK_RELEASE | decision | 2 | design_enforcement | supported->LCP.VALIDATE_INPUT;unsupported->LCP.RELEASE_BLOCKED;blocked->LCP.RELEASE_BLOCKED | LCP.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later costing design rules |
| LCP.ENFORCE_DESIGN | decision | 720 | design_enforcement | ready_create->LCP.GOVERNED_DATALOADER_HANDOFF;ready_update->LCP.GOVERNED_DATALOADER_HANDOFF;ready_correct->LCP.GOVERNED_DATALOADER_HANDOFF;ready_end_date->LCP.GOVERNED_DATALOADER_HANDOFF;ready_zap->LCP.GOVERNED_DATALOADER_HANDOFF;blocked->LCP.HANDLE_ERROR | LCP.APPLY_DEFAULTS | stop | Enforce only the selected mutation policy and preserve its outcome for a distinct handoff terminal. |

## Minimum Release Enforcement Source

- Developer instruction: all Payroll Cost Accounting tasks must be unavailable in environments below 11.13.26.10.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the tasks.
