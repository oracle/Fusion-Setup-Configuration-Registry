# Encumbrance Type Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Required name, flag or length failure | Classify input validation; identify member, row and field; native blank EnabledFlag can raise JBO-27014; do not retry unchanged data |
| Duplicate source name | Preserve GL-780586 or the returned native error when present; show exact conflicting identity; do not trim, case-fold, rename or change create intent automatically |
| DFF length or value-set failure | Preserve FND_VS_VAL_MAX_LEN_EXCEEDED or returned error and segment context; resolve current owner metadata; never turn one deployed segment's label or limit into a generic default |
| Unsupported language accepted natively | Treat native acceptance as insufficient eligibility evidence; do not claim an unverified translation persisted; require installed-language checks and child outcome coverage |
| Parent missing or skipped child | Record warning and unprocessed child rows as incomplete failure of the requested operation even if the outer dataset says Succeeded |
| Outer/native disagreement | Inspect native ProcessLog, detail counts, skipped rows and warnings; preserve partial success and reconcile every submitted base and child row |
| Native success but requested description unchanged | Compare base and included base-language child representations against explicit intent; record a business-result failure, preserve the accepted import evidence, and prepare a corrected synchronized artifact through fresh preflight and Task Hook validation |
| Native success but supplied code replaced | A numeric-only create code with leading zeros has been observed to become a generated code despite exact CSV text. Arbitrary supplied-code persistence is unverified; require exact stored-code comparison, retain mismatches as business-result failures and do not automatically rekey or retry. Do not infer that all numeric codes fail |
| Explicit description clear | Empty native Description cells and an explicit null Description in the public read are observed empty representations; retain raw evidence, synchronize the base-language child under the defaulting rule and verify other-language text remains unchanged. An omitted response field is not proof of clearing |
| Follow-up depends on an earlier stored value | Confirm the predecessor's actual value before evaluating the dependent operation. If it differs from intent, report the dependent check as unverified or blocked; do not claim a duplicate rejection or upload another record merely to complete the scenario |
| Initiation receipt only | Report submitted/in progress with external identity; do not report task completion |
| Form save confirmation or downstream process submitted | A creation-style confirmation can also follow an edit; neither that message nor submission of Create Scenario Dimension Members proves terminal success of the downstream process |
| Completed process | Require terminal Data Loader and native success, every submitted row accounted for, none failed or skipped, and inspection of all available import logs; corroborate intended values with supported reads |
| Parent aggregate counts | A dataset Total/Loaded count can represent one business object containing multiple base rows as well as translations; reconcile native detail and file-line counts against each member's expected inventory and verify translations independently; disclose unresolved row coverage |
| Missing logs or post-load field coverage | Preserve terminal status and known counts but mark affected fields or child outcomes unverified; never replace evidence with browser verification |
| Description differs only by CRLF versus LF | Retain source and observed values and report the normalization finding under the input resource's line-ending rule; do not hide it as an exact match or confuse it with dropped text, failed rows or missing line breaks |
| Transport timeout after mutation | Reconcile the retained request/process identity before any resubmission; an unknown outcome is not a safe retry |
| Authentication/authorization failure | Use core-managed authentication and enrollment guidance; refresh once only when core policy permits; never copy tokens or configuration into project artifacts |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing, malformed, overlength, duplicate or ineligible value | Correct affected rows and validate a new artifact |
| Catalog mismatch | Task, hierarchy, mode or supported flags differ | Stop; resolve effective catalog and live contract |
| Auth/authz | Missing token, invalid scope or forbidden operation | Follow core auth policy without exposing secrets |
| Transport/environment | Connection, target identity or response-shape failure | Preserve target and request diagnostics; do not infer absence |
| Fusion API | Read/export API rejects the request | Preserve returned code and message; use only documented fallback |
| Process timeout | Terminal outcome not reached | Report external identity, last status and next status-check route; no automatic resubmission |
| Process failed | Native errors, skipped rows, count mismatch or partial outcome | Inspect logs, retain successes and failures separately; require new reviewed payload for correction |
| Artifact persistence | Archive, report or digest cannot be safely stored or verified | Stop before upload; repair workspace evidence |
| Approval blocker | Missing or mismatched retained preview/envelope | Use normal approval lifecycle for the exact final artifact |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation | Which checks ran, did not apply, failed or remain unverified; defaults and field diffs; source type and reference completeness |
| Approval | Exact target, task, create/update intent, row inventory, immutable artifact and digest through the core preview contract |
| Completion | Terminal native/Data Loader status, processed/failed/skipped counts, inspected logs, observed post-load values and remaining coverage gaps |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Failed or ambiguous validation | Do not manufacture passing rule results or omit failures from the preview |
| Unknown implementation source | Do not invent CodeSearch links, private endpoints, deployed revisions or native migration keys |
| Missing template, reference or workflow gate | Do not replace it with direct REST writes or Fusion browser actions |
| Native coercion or silent omission | Do not encode permissive native acceptance as the supported business-value contract |

Error handling uses normal core retry/approval policy. Any explicitly requested
validation waiver must retain the affected finding and reason through Task Hook;
it cannot waive target identity, artifact integrity or the separate mutation
approval. The success terminal below means task-rule validation passed only.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENC.VALIDATED | terminal | 80 | terminal | none | ENC.DESIGN | stop | All applicable validation nodes passed; return validation results to Task Hook |
| ENC.DIAGNOSE | step | 90 | error_handler | handled->RETURN_ISSUES | none | stop | Any reached validation failure; retain its source, classification and corrective action |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return blocking issues; do not approve or submit |
