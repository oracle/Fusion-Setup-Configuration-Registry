# Approval Rules Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| The current task uses the recognized flat nodeArray/linkArray single-stage format | Apply the declared conversion when adding stages; do not return unsupported solely because these keys are singular, stageName is absent, or isMultipleStages is the String false. Preserve the original stage identity and participant graph. |
| Single-stage classification or conversion preservation fails | Report the specific ambiguous stage ownership, mixed graph keys, dangling link, collision or unintended baseline change. Stop before writing; do not replace the original task with an example multi-stage task. |
| Converted or extended task readback differs from the approved candidate | Report write success separately from unverified persisted configuration, preserve the observed task and structural diff, and stop without another write. A legitimate converted container difference from the old flat baseline alone is not a failure; compare against the approved full candidate and its preservation checks. |
| writeTaskFile returns HTTP 400 with error 27503 | Compare the outer request against describe_task_file_action_contract before changing inner task graph content. The observed mismatch was taskJson/isCommitRequired versus deployed Json/commitNeededFlag, plus numeric versus String processId. Do not retry an old payload; prepare a corrected immutable preview and obtain new approval. |
| writeTaskFile returns HTTP 200 with Boolean result false for a converted multi-stage task | Treat false as failure, read the saved task and compare with the baseline. For diagnosis compare the candidate with the combined normalization contract in ora_input_validation.md, including the converted stage wrapper, stage/root labels and task-wide link IDs. The observed normalized conversion later succeeded, but the individual cause of earlier false results remains unconfirmed. Do not infer that voting, participant count or a specific individual field caused the rejection; preserve the evidence and require a new complete preview and approval before any corrected write. Do not replay a write merely to obtain logs or correlation headers |
| A voting-join write returns false despite a structurally valid graph | Inspect the complete voting-node naming tuple and references against the generic input contract before guessing a percentage or participant-type failure. The controlled change to a Voting-prefixed identity/labels/references allowed a previously rejected topology to save. This is diagnostic evidence, not proof that every false response has the same cause or that a particular identity field is solely responsible. Preserve saved state and require a new preview/approval for a naming correction; do not replay automatically or infer percentage verification from topology success |
| Task topology or property request lacks a source-backed mapping or writeTaskFile contract | Stop before preview/live execution with the exact missing field, type, parameter or response contract. Do not infer it from a task-level configuration action or a rule-file writer. |
| Task-file read has missing, ambiguous or duplicate stage/participant targets | Return the task-specific scope or collision diagnostic with sanitized stage/participant names; do not select or create a target implicitly. |
| A task-file write returns an error or its outcome is uncertain | Classify the failure, inspect the current task through read_task_topology_for_process, retain the last verified state and stop. Do not automatically retry writeTaskFile, including after HTTP 401/403; use the core client's no-auth-retry option for the write. |
| A task-file write returns HTTP 200 | Inspect the returned action result under the metadata-declared Boolean resultType; false or an error is failure even on HTTP 200. A true result still requires a separate readback of the complete task topology/properties through read_task_topology_for_process. Compare graph structure, requested property values and unchanged content; do not verify with readRulesFile or claim runtime behavior was tested. |
| A join's ANY threshold is absent from task-file readback | Report the topology/action result separately from ANY threshold verification. The inspected source supports voteOutcomeAnyPerc, but the observed POD response omitted it even after the user saved ANY 50 in the UI. Missing ANY and blank APPROVE/REJECT fields neither verify nor disprove the ANY setting. Do not overwrite existing settings with the new-relationship default, claim the default persisted, or replay the write. Retain the verification gap until a supported source exposes the value |
| Approval process name is missing | Classify as input validation; ask for the exact approval process name. |
| Process lookup finds no match | Classify as catalog mismatch; show the submitted name and ask the user to verify it. |
| Process lookup finds multiple matches | Classify as input validation; show candidates and require an explicit selection. |
| A supplied ruleset name or participant name is absent from the named-scope lookup | Classify as catalog mismatch; return RULESET_NOT_FOUND or PARTICIPANT_NOT_FOUND with the submitted names. Stop before executing the request and ask for corrected scope. |
| The named-scope lookup returns multiple matching identities | Classify as input validation; return RULESET_AMBIGUOUS or PARTICIPANT_AMBIGUOUS with sanitized candidate names, and require an unambiguous selection. Do not carry a selection from another request. |
| The named-scope lookup contract is incomplete or its task file cannot establish the requested scope | Stop with a catalog mismatch for missing contract or unusable evidence; classify an API, transport or authorization failure under its existing error category. Preserve a redacted diagnostic and request the missing contract or corrected source. Do not execute the original request. |
| Participant prerequisites are incomplete | Classify as input validation; show the selected participant type and missing prerequisite. |
| A simplified rule exceeds documented limits or needs advanced conditions | Classify as input validation; direct maintenance to BPM Worklist advanced mode. |
| Read-only lookup fails | Classify as auth/authz, transport/environment, or Fusion API as applicable; preserve a redacted diagnostic. |
| A mutation is requested without a registered write contract | Classify as approval blocker; do not infer an endpoint, payload, or verification method. |
| A complex-condition write returns a blank-operator, datatype-mismatch, or execution-failed result | Treat the action body as failure even on HTTP 200. Inspect the typed leaves, root conditionType/conditionString, group nodes, parents, and links against the supported contract; retrieve a read-only baseline to establish saved state. Do not retry by changing parentheses or connectives alone. Any corrected write requires a new complete preview and approval. |
| Constant-first date write returns RUL-05720 Calendar versus XMLGregorianCalendar | Read saved state and report rejection; do not retry the original operand order or change operand types speculatively. Apply Constant-First Date Normalization in ora_design_enforcement.md to prepare the equivalent attribute-first condition. If that equivalent is already saved, report no change required. Otherwise obtain a new exact preview approval before another write. |
| A date comparison fails validation or Fusion returns a function/type/operator error | Compare the candidate with the verified direct-date write contract. If ruleString contains nested date functions, identify the reproduced tokenizer limitation and prepare an equivalent direct-date candidate only when semantics and target mappings are verified. Do not retry by guessing function names, adding quotes, or toggling dateType. Read saved state; any corrected write requires a new exact preview and approval. |
| writeRulesFile returns HTTP 200 but read-back does not yet show the approved rule file | Poll only the declared readRulesFile verification path for the same ProcessId at intervals no greater than 60 seconds, up to 100 seconds total; do not resend the write. |
| The 100-second post-write polling timeout expires without a matching rule file | Classify as process timeout; preserve the last sanitized status and stop without retrying the write. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing rule, participant, automatic-action, or parallel-approval inputs | Return the exact missing inputs and correction guidance. |
| catalog mismatch | No exact configured process matches the supplied name | Verify the task and process name against the source environment. |
| auth/authz | A supported read-only lookup is denied | Confirm identity and privileges; refresh a cached token once only when the workflow permits it. |
| transport/environment | A supported read-only lookup cannot reach the selected environment | Record environment and operation; retry only through the governed workflow. |
| Fusion API | Fusion returns a read-only API error | Preserve redacted status/error details and report the recommended correction. |
| approval blocker | No approved write adapter or immediate execution approval is available | Stop before any state-changing request. |
| process timeout | The 100-second readRulesFile verification timeout expires | Report ProcessId, last sanitized read status, elapsed wait, and a safe next-check path; do not resend writeRulesFile. |
| process failed | readRulesFile returns a complete rule file that does not match the approved candidate | Preserve a sanitized structural comparison and require a new preview and approval before any further write. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Lookup failure | Environment, read-only operation, failure category, and redacted error/status details. |
| Ambiguous process | Submitted name, returned candidates, and the required selection action. |
| Named-scope validation blocker | Submitted ruleset and/or participant names, resolved process name, missing contract or failed match, sanitized candidate names where available, and the correction required before execution. |
| Write-contract blocker | Business object, missing contract elements, and the next authoring action; never show or construct a speculative payload. |
| Post-write verification | HTTP status, sanitized return.description, ProcessId, polling elapsed time, last read status, and verification outcome. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A write endpoint or payload is absent from the registered contract | Do not infer REST paths, request bodies, headers, actions, or verification behavior from UI screenshots or a read-only lookup. |
| Immediate explicit approval is absent | Do not create, update, delete, publish, import, or invoke a state-changing action. |
| Multiple processes match | Do not select a process automatically. |
| Requested ruleset or participant existence has not been verified | Do not execute a report or mutation for that existing scope, infer existence from chat history or rule-file content, substitute another name, or create the missing object implicitly. Explicit new definitions instead require the topology collision check. |
| A write returns HTTP 200 but the rule file is not yet visible | Do not resend writeRulesFile; use only the bounded readRulesFile verification path for the same ProcessId. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APPROVAL_RULES.TASK_METADATA_REPORTED | terminal | 16 | terminal | none | APPROVAL_RULES.DESCRIBE_TASK_ACTION | stop | Return read-only metadata evidence, signature discrepancies or explicitly unavailable/ambiguous action status. Never execute a write from this diagnostic terminal |
| APPROVAL_RULES.INPUT_ISSUE | terminal | 9 | terminal | none | APPROVAL_RULES.VALIDATE_INPUT | stop | Required design information is absent or invalid |
| APPROVAL_RULES.DESIGN_ISSUE | terminal | 10 | terminal | none | APPROVAL_RULES.ENFORCE_DESIGN | stop | A documented design gate blocks the requested rule |
| APPROVAL_RULES.PROCESS_ISSUE | terminal | 11 | terminal | none | APPROVAL_RULES.RESOLVE_PROCESS | stop | No exact process match exists or multiple matches need selection |
| APPROVAL_RULES.LOOKUP_ISSUE | terminal | 12 | terminal | none | none | stop | A process, named-scope or task-topology read-only lookup fails |
| APPROVAL_RULES.WRITE_CONTRACT_REQUIRED | terminal | 13 | terminal | none | APPROVAL_RULES.VERIFY_WRITE_CONTRACT | stop | A mutation is requested without a registered write contract |
| APPROVAL_RULES.WRITE_CONTRACT_AVAILABLE | terminal | 14 | terminal | none | APPROVAL_RULES.VERIFY_WRITE_CONTRACT | stop | The registered write contract is complete; obtain a current immutable preview and explicit approval before execution |
| APPROVAL_RULES.NAMED_SCOPE_ISSUE | terminal | 15 | terminal | none | APPROVAL_RULES.VALIDATE_NAMED_SCOPE | stop | A supplied ruleset or participant is missing, ambiguous, or cannot be verified because its lookup contract is incomplete |
