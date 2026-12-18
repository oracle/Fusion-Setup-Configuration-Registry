# Attribute Defaulting Rules Error Handling

Source: supplied ADM_fscr task guidance and mutation-readiness.md. This graph returns checks to the owning workflow; it performs no writes.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input/identity | Report affected fields/predicates and missing context. Apply documented defaults for omitted create priority/status. Require one identity for mutation; scoped browse may return zero/many. |
| Lookup | Keep Not yet looked up distinct from absent,ambiguous,unsupported or failed/incomplete. Run declared discovery when reached; never guess a domain,ID,finder or fallback. Secured/partial reads do not prove global absence. |
| Branch | Skip inapplicable value branches. Constant does not need Mapping Set discovery; condition-source checks remain applicable. |
| Condition | Report original intent,path,operator/type/grouping/literal issue and correction together. No external validation of locally rejected expressions,partial/unconditional replacement or create-as-validator. Failed/mismatched/truncated target validation blocks. |
| Enterprise/generic value | Report conflicting/unknown domains, missing enterprise identity or representation, and missing generic member eligibility or controller proof. Retained invalid values block; never create,replace or clear references automatically. |
| Auth | Delegate to core auth under the selected workflow. Preserve environment/scopes/trust; retry cached-token rejection only under the owning client's policy. |
| Unsupported mutation | Report ignored setters,conversion/atomicity gaps or clear-encoding limits. Retain valid design without claiming executable support. |
| Concurrent/uncertain write | Reconcile identity,before-image,priorities and status before retry. Changed semantics need fresh preview/approval. No blind replay,new retry priority,delete/recreate or cleanup. |
| Failed/partial load | Use core object/line diagnostics, not only generic summaries. Reconcile every submitted row; unreported rows or count mismatches are not successes. Preserve partial results; no silent subset submission. |
| Direct REST works,loader fails | Compare exact successful request/readback with prepared loader fields,types,omission/blanks and serialization. Source JSON/CSV is not the downstream HTTP body. A Constant error alone does not prove invalid lookup membership; obtain adapter/backend evidence for cause. |
| Controlled retry | Require explicit scope; preserve existing rules and change one factor at a time. Minimal single-row success does not isolate blank-field versus bulk/concurrency effects. Changed source/data needs fresh loader approval. |
| ADM source-null error | Cannot invoke String.length() because source is null identifies an internal variable, not a required Copy source field. Preserve diagnostics; compare omitted/empty/marker encoding with adapter evidence. Do not add Copy-only fields to a Mapping Set rule or claim a proven root cause. |
| Mapping handoff gap | Report the missing generated object binding, loader key/append contract, source-position evidence or flavor identity. Stop only dependent mutation; preserve completed reads and the proposed reuse/add/new-set result. Never redirect to accountingSetupMappingSets. |
| Successful job,wrong state | Separate process success from insertion/update and semantic verification. Report missing read fields or mismatches. |
| Persistence | Stop dependent execution if required artifacts cannot be stored; preserve existing artifacts and report safe recovery. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Invalid/missing intent,shape,priority,condition | Correct complete input; repeat applicable checks |
| catalog_or_metadata_mismatch | Missing registration,finder,field/setter contract | Resolve integration/authoring evidence; no fallback |
| auth_authz | Rejected identity/access | Approved auth/privilege workflow |
| transport_environment | Network/metadata-read failure | Report stage; no absence inference |
| fusion_api | Rejection/unsupported deployed contract | Retain sanitized response; correct through owner |
| process_timeout | Wait window ended/uncertain result | Report environment,operation,TaskCode/job,request ID,last status,elapsed time and resume path; stop polling |
| process_failed | Failed/partial load | Retrieve available core logs/status; preserve partial successes/errors |
| artifact_persistence | Required output unavailable | Resolve safe destination before dependent work |
| approval_blocker | Missing exact approval/project binding | Return actionable owning-workflow preview |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Blocker | Row/rule,field/path,original intent,normalized target,class,reason,correction,available full expression and Mutation not attempted when applicable |
| Evidence | Separate source findings,user reports,local checks,live expression validation,POST response,load status,persisted state and transaction tests. Never infer deployed release from resource version. Negative POST reproduction needs a declared test route/exact approval; normal validation must not create invalid setup. |
| Loader diagnosis | Retain safe source/artifact reference, submitted columns and scalar types/omissions, approved scope, request ID, status/errors and readback. Call reconstructed JSON REST-equivalent; only a sanitized adapter trace establishes the downstream HTTP body. Keep loader-owned captures/approval objects in their prescribed storage. |
| Handoff | Use the owning loader's exact preview/approval; do not duplicate approval. Prepared,accepted,completed and verified are distinct outcomes. |
| Redaction | No credentials,tokens,keys,secret-bearing URLs or protected customer data. Use safe evidence references; source/package claims are not tests run here. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing/ambiguous contract | No invented local authority,parameters,IDs,alternate service or readiness |
| Resource mismatch | No inherited Account Rules children,plural Conditions,C/S policy,COA modes,reference depth or application-context fields |
| Missing route/approval | No direct REST/browser/SQL or guessed loader keys |
| Uncertain prior write | No automatic retry,new priority,recreation or cleanup |
| Reduced scope | No silent row,field or predicate omission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ADR.EXECUTION_GATE | decision | 100 | execution_gate | handoff_ready->ADR.DONE_MUTATION;blocked->ADR.HANDLE_ERROR | ADR.ENFORCE_DESIGN | stop | Require artifact,active binding and owning loader preview/approval; never submit here |
| ADR.DONE_READ | terminal | 110 | terminal | none | ADR.ENFORCE_DESIGN | stop | Return scoped read/design result and continuation |
| ADR.DONE_MUTATION | terminal | 120 | terminal | none | ADR.EXECUTION_GATE | stop | Return approved preparation evidence to loader; no task-graph mutation |
| ADR.HANDLE_ERROR | step | 900 | error_handler | classified->ADR.RETURN_ISSUES | none | stop | Classify blockers; retain verified partial results |
| ADR.RETURN_ISSUES | terminal | 910 | terminal | none | ADR.HANDLE_ERROR | stop | Return issues,missing evidence and safe resume point |
