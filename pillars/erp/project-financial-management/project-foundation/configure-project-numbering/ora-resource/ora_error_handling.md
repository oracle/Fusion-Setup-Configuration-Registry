# Project Numbering Errors and Completion Gates

## Error Situations

| Situation | What Should Happen |
|---|---|
| PJN.MISSING_INPUT | Message: Supply the missing business field {field} for {operation}. Affects the named input/case. Owner: business requester only for an unresolved choice; reuse existing context first. User action: provide that choice |
| PJN.INVALID_INPUT | Message: {field} value {value} fails {established_shape_or_method_rule}. Owner: implementation owner explains the exact correction. User action: correct only the established conflict; do not label a technical lookup failure invalid input |
| PJN.LOOKUP_UNAVAILABLE | Message: Could not retrieve {reference}; existence and eligibility are Not assessed. Affects all dependent fields/cases. Owner: implementation team restores the declared route/access/service. User action: none for a technical failure |
| PJN.LOOKUP_INCOMPLETE | Message: Retrieval of {reference} is incomplete because {scope_gap}; dependent checks are Not assessed. Owner: implementation team completes scope, pages and required fields. User action: none |
| Framework qualification fails | A failed declared catalog GET is PJN.LOOKUP_UNAVAILABLE. Malformed, missing, wrong-family/context, stale or incompatible capability evidence is PJN.LOOKUP_INCOMPLETE. An owner-required header that the selected adapter cannot send is PJN.EXECUTION_UNSUPPORTED. Stop dependent export/reference acquisition and mark checks Not assessed; no version guessing, filter weakening, transport substitution, candidate-check deferral or business-input correction |
| PJN.REFERENCE_NOT_FOUND | Message: No exact {dimension} named {value} exists in the successful complete verified scope. Owner: implementation owner checks spelling, scope and prerequisites. User action: supply another business value only if a business choice remains |
| PJN.REFERENCE_AMBIGUOUS | Message: Several distinct identities match {dimension} {value}; no row was selected. Owner: implementation owner checks full keys and scope. User action: supply a meaningful discriminator only when required |
| PJN.REFERENCE_INELIGIBLE | Message: {dimension} {value} resolves but fails {proven_eligibility_rule}. Owner: functional setup owner resolves the evidenced condition. User action: select another eligible reference if that is the intended business choice |
| PJN.VERIFICATION_UNAVAILABLE | Message: {reference_or_operation} is identified but {required_evidence} is unqualified; affected checks are Not assessed. Owner: implementation team qualifies target behavior or saved-state verification. User action: none for implementation gaps |
| PJN.EXECUTION_UNSUPPORTED | Message: The requested operation has no selected supported workflow in this contract. Owner: implementation owner identifies the exact task/release gap. User action: none for a technical route gap; retain the requested intent |
| PJN.OPERATION_UNQUALIFIED | Message: {operation_or_encoding} is outside the currently implemented native scope; no import was submitted. Affects the named operation/fields. Owner: implementation team qualifies that specific boundary. User action: none for a technical capability limit; retain the intended business result |
| Qualified default or override update | Use the declared native existing-row contract for both Method directions and explicit empty Automatic Prefix cells in every supported dimension. Missing conditional Type/Next values are PJN.MISSING_INPUT; contradictory final values and noninteger/over-precision Next inputs are PJN.INVALID_INPUT. Explicit null/special-null and omitted native columns keep their distinct PJN.OPERATION_UNQUALIFIED finding. Do not block a valid integer solely because it is zero, negative or 18 digits. Native rejection or a failed saved-field/clear/preservation comparison remains a real failure; never force a pass, retry another encoding or change Configure By as recovery |
| PJN.CONFIGURE_BY_CONFIRMATION_REQUIRED | Message: Confirm changing Configure By in {environment} from {saved_basis} to {requested_basis} after reviewing the affected existing/requested overrides and default fallback. Owner: implementation owner supplies the complete impact proposal; customer confirms or declines the business effect. Pending, held, declined or stale confirmation blocks the whole combined request, not just the parent. Resume with unchanged confirmed effects; retain normal Loader approval |
| PJN.VALIDATION_DEFERRED | Message: Supplemental candidate-number coverage is incomplete; Fusion will perform its native service validation. Record deferred_to_fusion, blocking=false and the exact scope/reason in the immutable preview under PJN-POL-001. Owner: implementation team reports actual later service/readback results. This is not a passed existence check and never applies to determinant identity/eligibility, pair uniqueness, baseline, package or approval failures |
| PJN.PAIR_CONFLICT | Message: Another automatic configuration uses the same Prefix and Next Number pair. Retain Oracle code PJF_PREFIX_NEXT_NUM_NOT_UNIQUE when actually returned. Owner: functional owner chooses a nonconflicting pair |
| PJN.CANDIDATE_USED | Message: The exact candidate is already used by a financial project in the verified FIN_EXEC scope. Retain Oracle code PJF_NXT_PROJ_NUM_USED_IN_PROJ when actually returned. Owner: functional owner chooses another candidate |
| Manual prefix rejected | Retain Oracle code PJF_NO_PREFIX_MANUAL_PROJ_NUM when actually returned, the affected row/field and safe correction. Do not manufacture localized Oracle text |
| Import accepted | Return the owning Loader initiation result; acceptance is not terminal success or matching saved state |
| Partial or uncertain outcome | Report known successful, failed and unassessed rows separately with actual owner identifiers/status. Stop dependent changes and reconcile before a new proposal; no batch rollback assumption |
| Saved state differs or cannot be read | Report intended and observed values plus preservation failures; outcome is verification incomplete. Implementation owner resolves the reader or discrepancy; no automatic corrective import |
| Artifact persistence fails | Report artifact_persistence, last completed stage and safely retained references. Stop the affected handoff; preserve confirmed external outcomes |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required business choice or established input rule fails | Report exact field and correction |
| catalog_or_metadata_mismatch | Wrong task, template, target, incomplete registry or explicitly held operation | Implementation owner resolves the exact contract; do not recast normal mandatory runtime evidence as a global authoring gap |
| auth_authz | The owning workflow reports actual authentication/authorization failure | Use its declared recovery; preserve reference status as unassessed |
| transport_environment | Supported reader or service cannot complete | Restore that route without inferring absence |
| fusion_api | Actual owning API response rejects an operation | Preserve its redacted diagnostics and native code |
| process_timeout | The owning workflow's bounded monitoring expires | Retain process ID, last status, elapsed time and next supported check |
| process_failed | Owning workflow reports terminal failure | Retain row errors and available ProcessLog through that workflow |
| artifact_persistence | Required result/run evidence cannot be retained | Repair persistence without replaying the business operation |
| approval_blocker | Owning workflow lacks approval for the exact validated proposal | Follow that workflow's current approval step |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Proposal | Target, task, operation, each affected identity and row dimension, current/intended values, explicit clears, preservation and default effects. Show saved Configure By separately. A detail-only request preserves that basis and identifies inactive stored overrides without a dimension-only waiver; an explicit parent change follows the impact-confirmation gate. Every PJN-POL-001 deferred candidate check is disclosed with its reason and unverified scope |
| Explicit parent change | Show the old/new Configure By and existing/requested rows becoming applicable or inactive, default fallback, future-project impact and preservation of existing project numbers. Obtain the explicit customer confirmation required by the design gate before task-rule approval handoff; it does not approve an upload. Reuse an unchanged current confirmation; do not combine a stale basis confirmation with a new artifact approval |
| Default update | Show Method, Type, Prefix and Next Number before/after, including required resets and supplied empty versus omitted values. Show the preserved Configure By and which future projects use the fallback. Retain default key/baseline bindings internally; normal exact-artifact Loader approval remains mandatory. Verify all requested fields, clears, parent and unrelated overrides in fresh native readback |
| Consolidated issues | Problem, affected fields/cases, owner, next action and user action; group only proven shared causes and mark dependent checks Not assessed |
| No change | ALREADY_MATCHES requires a fresh complete baseline; no import proposal or submission |
| Result | Prepared, approved, accepted, in progress, terminal outcome and business verification remain distinct |
| Diagnostics | Redacted evidence and safe references only; retain source values without exposing authentication material |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown lookup or operation contract | No invented resolver, target identity, eligibility, clear encoding or execution readiness |
| Scope or baseline changes | No reuse of approval for changed business effects or artifact bytes |
| Unknown prior outcome | No automatic resubmission or claim of rollback |
| Completed process only | No claim of saved-state success before independent comparison |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJN.GATE | decision | 60 | execution_gate | ready->PJN.PROPOSAL_READY;already_matches->PJN.ALREADY_MATCHES;issues->PJN.ISSUES | PJN.DESIGN | stop | Require all mandatory current task-rule evidence and supported selected-operation scope, including current explicit downstream-impact confirmation for an actual parent change. Pending/declined/held/stale confirmation returns issues. Only PJN-POL-001 supplemental candidate deferral is nonblocking and must be disclosed. Ready is a proposal for the owning Loader workflow only |
| PJN.PROPOSAL_READY | terminal | 70 | terminal | none | PJN.GATE | stop | Qualified create/update proposal only; Loader preparation, approval and submission remain separate |
| PJN.ALREADY_MATCHES | terminal | 71 | terminal | none | PJN.GATE | stop | Fresh complete requested state already matches; no import proposal or business write |
| PJN.ISSUES | terminal | 90 | terminal | none | none | stop | Return accumulated task-specific issues with dependent Not assessed results and safe next actions; no business write |
