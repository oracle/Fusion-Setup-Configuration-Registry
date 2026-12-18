# Source Application Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid/conflicting row or incomplete reference | Block whole request before any selected write; report named row/requirement |
| New code contains whitespace | Stop before any write. Suggest an underscore-separated code and wait for confirmation before revalidating the batch |
| Existing spaced code requires a DFF or context write | Stop the whole request before any write. Preserve the existing code and report the unsupported change |
| Negative or fractional DisplaySequence | Ask for a positive whole number such as 10 or 20 and wait; never silently round or take absolute values. Distinguish integer API requirements from the skill recommendation for positive values |
| Denied, failed or incomplete GET | Classify auth/authz, transport or Fusion API failure; never infer absence |
| Malformed lookup or DFF evidence | Return a named input-validation blocker for the timestamp, collection, item, metadata or link that failed. Obtain a complete read before preparing another proposal |
| Apps Common Lookup preflight fails | Return the shared workflow's finding with the affected lookup type or code and safe next action. Hold the request before submission |
| Timeout, response/receipt loss | UNKNOWN; stop writes and reconcile original operation through supported status/read routes |
| Changed target or baseline before REST submission | Reconcile the change and require a fresh preview and approval |
| Preserved state differs | Report changed prior rows/parent controls; no automatic deletion or rollback |
| Local artifact persistence fails | Stop affected handoff, preserve existing outputs and reconcile local files without resubmitting Fusion work |
| DFF failure after base creation | PARTIALLY_CONFIGURED with base_state and dff_state per code; retain successful creation, stop writes and reconcile; reconcile the saved base before any newly approved correction |
| Unknown DFF or unsupported metadata | Block before base creation; retain user intent and identify field/context gap, no stripping or route fallback |
| REST response loss or failure | Stop mutation sequence and retain known outcomes. Reconcile the parent update via the exact type GET, or the code operation via item and complete collection reads. Require new exact approval for any correction |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Input, access, reference, active task context or runtime approval unavailable | Resolve named gate through its owner |
| UNSUPPORTED | Request exceeds the declared lookup type or code operation scope | Separate reviewed workflow |
| FAILED | Known input, catalog, auth/authz, transport/environment, Fusion API, process failure or artifact persistence failure | Disclose exact class and safe diagnostics |
| UNKNOWN | External mutation outcome uncertain | Reconcile original operation without resubmission |
| VERIFICATION_PENDING | Acceptance/terminal status lacks complete matching saved-state verification | Continue authorized read-only verification |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Original preparation | Lookup type current and proposed text, or per-code intended values/defaults/omissions/no-ops, with the applicable preservation requirements |
| Runtime preview | Show the exact target, identities, methods and requested values. Obtain explicit approval immediately before execution. For ordinary creates cover all planned POSTs in one preview and approval. For creates with DFF include the DFF values in that approval and independently verify all bases before any PATCH |
| Outcome | Report the observed lookup type values and preservation, or the code outcomes and availability. Keep acceptance separate from readback and retain known IDs and errors under project policy |
| Confidentiality | No credentials, tokens, auth codes, opaque links or raw client settings. Retain only sanitized task results and verification evidence |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported execution | Use the selected Apps Common Lookups workflow for standard lookup type and code requests and the task's declared continuation for DFF work |
| Partial/uncertain result | No blind replay, implicit overwrite, automatic cleanup or assumed rollback |
| Created code | No implied project import, integration provisioning or smoke-test success |

Use bounded core-client requests (default 60 seconds). On timeout report the environment, task, known request ID, last status,
elapsed wait and next supported check. Only the owning read
client may perform its documented authentication recovery; never replay a write.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.READ_VERIFIED | terminal | 45 | terminal | none | SRCAPP.STATE | stop | Return ITEM_READ_VERIFIED and the saved standard fields from the independently verified item GET |
| SRCAPP.PREVIEW | step | 70 | execution_gate | ready->SRCAPP.VALIDATED;issues->SRCAPP.ISSUES | SRCAPP.DESIGN | stop | Return the Standard Lookup REST proposal from complete target-bound evidence. Use the live parent snapshot for a lookup type update, the live code snapshot for a standard code update, or the expanded lookup response for a DFF PATCH. Apps Common Lookups owns preflight and approval before execution |
| SRCAPP.VALIDATED | terminal | 80 | terminal | none | SRCAPP.PREVIEW | stop | Return VALIDATED_FOR_PREVIEW. Business completion requires saved-state verification |
| SRCAPP.NO_CHANGE | terminal | 90 | terminal | none | SRCAPP.DESIGN | stop | Return ALREADY_CONFIGURED for complete exact no-op comparison |
| SRCAPP.ISSUES | terminal | 100 | terminal | none | none | stop | Return named blocker/failure and one safe next action |
