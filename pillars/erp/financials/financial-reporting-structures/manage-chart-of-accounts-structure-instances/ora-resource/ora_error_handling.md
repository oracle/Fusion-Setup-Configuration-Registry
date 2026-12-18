# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Existing definition matches | Report existing object and do not create duplicate |
| Existing definition differs | For CREATE identify differences and ask update versus new. For explicit UPDATE_SHORTHAND_FLAG use the exclusive comparison/diff branch; any other requested change is blocked. |
| Technical default unresolved | Stop before package generation |
| StructureInstanceIdentifier missing | Derive it from StructureInstanceCode using the documented first-letter capitalization and special-character normalization rule, then validate the result before package generation. |
| StructureInstanceIdentifier cannot be derived | Stop before package generation when StructureInstanceCode is blank or a special character isn't immediately followed by a letter. Request a corrected code or an explicitly supplied identifier that satisfies the documented rule. |
| Generated member-ID collision | Stop cube-ready approval, report the segment sequence and conflicting value, and require the value to be corrected before revalidation. |
| FND-3042 structure instance identifier required | Persist ProcessId, request ID, ProcessLog, affected instance, row and object counts, and post-failure lookup result. Invalidate the package approval and require a corrected identifier, validation, and fresh approval before retry. |
| Import error | Persist diagnostics; never use failure as normal default discovery |
| Data Loader authentication or UCM authorization failure | Refresh the cached token once when the Data Loader contract permits it; on a repeated 401 or 403, stop with auth or authz diagnostics and do not fall back to a direct FSM import endpoint. |
| Data Loader upload or initiation failure | Preserve the approved package fingerprint, environment, Data Loader stage, and returned identifiers; correct the failure and require fresh validation and approval before another submission. |
| Structure or referenced value set unresolved | Stop before instance package generation; report the missing structure identity or each affected SegmentCode and ValueSetCode with its lookup result. |
| Vague COA-creation request | Stop before structure-instance creation or artifact generation; return the proposed baseline and request COA identity, confirmation or revision, segment lengths, and any additional user-designed segments. Do not request or create segment values. |

| Situation | What Should Happen |
|---|---|
| Missing update target | Block UPDATE_SHORTHAND_FLAG; never create a target or default the flag. |
| Expected-current mismatch or concurrent drift | Retain compared evidence, block update/verification, reconcile and require fresh capture/preview for another package. Snapshot checks are not atomic conditional updates. |
| Flag already matches | Verify exact identity and expected-current first, then return no_change without package/upload/import. |
| Unexpected business difference | Block before preview or final success. Report affected members/fields; never tolerate more than named server audit columns. |
| Empty completed export or invalid archive/CSV | Apply the complete Markdown baseline gate. Retain the export outcome separately from usable-baseline status; do not fabricate rows, use stale state, extract unsafe members or repeatedly dispatch exports as a diagnostic shortcut. |
| Package/audit conflict, wrong fingerprint or persistence failure | Stop before preview/upload. Preserve the partial artifacts and original evidence; never overwrite reviewed paths or substitute a member hash for the whole captured ZIP hash. Reconcile and use fresh paths for a new attempt. |
| N succeeds but Y restoration is pending/failed | Record actual saved N as partial state; use a separately validated/approved Y leg. Never claim round-trip success or silently restore through another route. |
| Saved flag verified but deployment not verified | Record saved_flag_verified=true and deployment_verified=false, retain the actual flag and block completion of the leg and preparation of the next leg. |
| Deployment active, failed, timed out or conflicting | Use the owning core KFF status/error flow; preserve job/validation/error evidence. Do not blind-retry POST, force deployment, modify other structures or substitute a UI deployment. Any recovery requires its declared route and authorization. |
| Saved flag/business verification fails before deployment | Do not submit deployment; retain differences and actual partial state. A deployment status cannot substitute for the required prior saved-state comparison. |
| DEPLOYED with valid pre-deployment saved-state evidence but no later export | Complete the leg; absence of a post-deployment flag/business verification export is not a blocker and does not authorize a redundant export. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COAINS.GATE | step | 8 | error_handler | pass->COAINS.READY_IMPORT | COAINS.BULK | stop | CREATE and object absent |
| COAINS.READY_IMPORT | terminal | 9 | terminal | none | COAINS.GATE | stop | Creation readiness record passes |
| COAINS.DONE_MATCH | terminal | 10 | terminal | none | COAINS.COMPARE | stop | CREATE and existing definition matches |
| COAINS.UPDATE_GATE | step | 12 | error_handler | pass->COAINS.READY_UPDATE | COAINS.UPDATE_DIFF | stop | UPDATE_SHORTHAND_FLAG exclusive diff passes |
| COAINS.READY_UPDATE | terminal | 13 | terminal | none | COAINS.UPDATE_GATE | stop | Flag-only validation passes; live preview/approval still required |
| COAINS.DONE_NOOP | terminal | 14 | terminal | none | COAINS.COMPARE | stop | UPDATE_SHORTHAND_FLAG desired/current match after expected-current check; no import |
