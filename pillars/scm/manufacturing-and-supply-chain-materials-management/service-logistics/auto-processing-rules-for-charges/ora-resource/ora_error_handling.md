# Auto Processing Rules for Charges: Error Handling and Handoff

The create, targeted Customer-qualifier update and existing-parent child-addition profiles use the existing persistent core.data-loader session. Its approval transition is authoritative; no direct REST mutation or alternative execution route is permitted. Source-backed schema and mapping facts do not approve a submission.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing task or project binding | Stop before preparation; resolve the correct active task Run Book in the selected environment |
| Missing or changed current schema | Report metadata verification pending or the exact current mismatch; do not use a historical parent-only snapshot to claim current missing children |
| Unsupported operation | Only new-rule create, an identity/version-bound Customer RuleValue update and verified-parent child additions are supported here. Stop for general updates, delete, upsert or another operation without its own selected contract; do not reinterpret the operation |
| Invalid or ambiguous business value | Report the precise missing input, lookup conflict or unsupported binding and stop before preview |
| Explicit strict comparison | Preserve the requested operators when strictness is required. If the user explicitly accepts native-field mapping without an equality guarantee, validate the supplied bounds and record that choice; never claim native endpoints prove exclusion |
| Boolean conversion | Apply the shared coerce_dat_value contract only when the current descriptor and loader field are compatible; stop if conversion returns no valid value |
| Source/metadata contract mismatch | Stop and reconcile the owning source contract; never guess a replacement mapping |
| Validation or approval failure | Keep blockers visible. Use only the Data Loader session's complete validation preview and contextual approval; do not ask for duplicate task-level approval |
| Authentication or transport failure | Use the selected core helper's permitted recovery only; stop without switching environments, identity or client |
| Version or identity conflict | Stop and obtain current readback; never retry the update automatically or recreate the rule |
| Failed or uncertain upload/initiation | Preserve accepted partial effects and report failure; never replay a live write automatically |
| Artifact failure | Preserve existing valid outputs and stop if required audit persistence cannot complete |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing, malformed or conflicting request data | Correct only the affected inputs |
| catalog mismatch | Current task, metadata, mapping or graph contract conflicts | Resolve evidence and recompile before execution |
| auth/authz | Selected environment access is denied | Use the owning authentication/access workflow |
| transport/environment | The selected service is unavailable | Restore service, then resume a fresh validation |
| Fusion API | A declared Fusion request is rejected | Report the actual stage and sanitized error; no automatic write replay |
| process timeout or process failed | Owning helper fails or exceeds its bounded wait | Report operation, last known status and safe next-check path |
| artifact persistence | Required durable output cannot be stored | Resolve the project path issue before continuing |
| approval blocker | Session preview or current approval is absent | Use the existing Data Loader preview and approval protocol |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preflight | Distinguish current metadata from historical evidence, identify the task and target, and state whether a Fusion rule write was attempted |
| Approval | Display only the persistent Data Loader session's prescribed Business Object Validation preview and question |
| Accepted initiation | Return the helper's accepted-initiation Markdown immediately; inspect later status only on an explicit request |
| Failure | Identify origin, stage, failure class, sanitized evidence, confirmed partial effects and one safe resume action |
| Validation terminal | Return validation results only; never represent a completed graph as a completed Fusion change |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Source advertises REST create or upsert | Do not treat advertised capability or historical evidence as permission for a direct write; retain core.data-loader as executor |
| Missing evidence or ambiguous lookup | Do not invent codes, customer keys, IDs, versions or defaults |
| Protected data | Do not persist credentials, raw customer records, payloads, opaque URLs or ETags in reusable resources or audit records; follow core.data-loader source/session retention rules |
| Registration repair | Do not mutate the registry or publish guessed repair payloads; this profile declares reads and data loading only |
| Uncertain write | Do not replay, delete partial successes or compensate without the owning reconciliation route |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APRC.HANDOFF_GATE | decision | 60 | execution_gate | validated->APRC.VALIDATED;blocked->APRC.ERROR | APRC.DESIGN | stop | Require complete validated parent/child source and the owning persistent Data Loader handoff; this graph performs no mutation |
| APRC.VALIDATED | terminal | 70 | terminal | none | APRC.HANDOFF_GATE | stop | Return validated facts to the invoking session; no claim of a Fusion write |
| APRC.ERROR | step | 80 | error_handler | reported->RETURN_ISSUES | none | stop | Classify and disclose the failure without retry or alternate execution |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return actionable blockers and a safe next action |
