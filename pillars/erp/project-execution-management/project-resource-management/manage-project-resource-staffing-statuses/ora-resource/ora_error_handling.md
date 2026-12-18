# Staffing Status Findings and Handoff

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PSS.GATE | step | 60 | execution_gate | prepared->PSS.PREPARED;invalid->PSS.ISSUES | PSS.DESIGN | stop | Return validated source preparation to the governing core workflow with its normal approval and execution controls |
| PSS.PREPARED | terminal | 80 | terminal | none | PSS.GATE | stop | Return prepared source for the core owner's immutable artifact and approval workflow |
| PSS.ISSUES | terminal | 90 | terminal | none | none | stop | Return consolidated actual business-input, source or native-validation findings |

## Error Situations

| Situation | What Should Happen |
|---|---|
| PSS.INPUT_REQUIRED | Supply the missing staffing-status business choice. Name StatusName or the requested translation language/text; collect all missing business inputs in one response |
| PSS.INPUT_INVALID | Report the row/header and actual flag, length, date, decimal or timestamp format conflict; correct only the established invalid value |
| PSS.REF_NOT_FOUND | A complete supported language lookup returned no exact choice. Explain the verified language scope and request the intended language |
| PSS.REF_AMBIGUOUS | More than one distinct language code matches; present business-readable options and request the missing discriminator |
| PSS.REF_SERVICE_ERROR | Preserve the actual language-service/access response through the owning core workflow; do not mislabel the staffing-status name invalid |
| PSS.PROTECTED_DEFINITION | Supplied authoritative native context or native validation proves a delivered RESOURCE definition is being edited; preserve it and use additional custom terminology |
| PSS.NATIVE_VALIDATION | Keep the returned native row diagnostic and affected definition/translation. Include PJR_RES_STF_STAT_DUPLICATE_ERR only when actually returned; do not invent localized Oracle text |
| Submission outcome unknown | Preserve actual core attempt/process identity and reconcile through its workflow before another approved submission |
| Partial result | Keep actual successful definitions/translations and failed scope separate; correct source through the owning workflow |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required business input or actual static source format fails | Correct the evidenced row/field |
| catalog_or_metadata_mismatch | Task/member/header identity differs from the selected native contract | Resolve exact task/source identity |
| auth_expired_or_invalid | Actual cached authentication is rejected | Let the owning auth workflow apply its permitted recovery |
| authorization_or_privilege | Actual target permission is denied | Diagnose permission through the core owner |
| transport_or_environment | A selected service request fails | Preserve target/stage and actual response |
| fusion_api_error | Native service rejects the operation | Keep the redacted native diagnostic and row identity |
| process_timeout | The core owner's declared wait expires | Report target, task/job, request ID, last status, elapsed wait and next status path |
| process_failed | Native process fails or returns row exceptions | Retrieve supported logs/output and preserve partial successes |
| artifact_persistence | Required exact source/approval artifact cannot be retained | Recover through the owner before dependent side effects |
| approval_blocker | Exact artifact/target approval is absent or mismatched | Use the governing owner's normal approval workflow |

## Consolidated Findings

| Rule | Required Report |
|---|---|
| Independent causes | Collect actual independent findings once with code, business fields, native evidence and next action |
| Shared service failure | Report the actual service cause once and identify all affected language fields |
| User action | Ask only for an actual business choice or source correction; implementation teams handle service/access failures |
| Native authority | Preserve actual import results; source preparation is not a fabricated reference-check or business PASS |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation | Exact task/target/source, selected definitions/languages and requested/defaulted/source-preserved values |
| Before import approval | Core owner's exact immutable source preview, Task Hook results and current target/task binding |
| Status/readback | Actual native outcome and any requested verification result for definitions and translations |
| Business completion | created, updated, already_matches, failed, partial or unknown only from actual observations |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Imported setup | No internal core Python call, private adapter or transaction-status API as setup-definition execution |
| Required business input/static conflict | Do not fabricate a name, legalize an invalid value or conceal a known protected action |
| Source/approval changes | No silent replacement of an approval-bound artifact; use core reconciliation and renewed binding |
| Diagnostics | No credentials, tokens, private keys or sensitive payloads in reusable resources or reports |
