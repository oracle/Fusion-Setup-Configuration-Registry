# Project Task DFF Outcomes and Recovery

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT_TASK_DFF.READ_GATE | step | 60 | execution_gate | verified->PJT_TASK_DFF.DONE_READ;incomplete->PJT_TASK_DFF.RETURN_ISSUES | PJT_TASK_DFF.DESIGN | stop | Complete only the selected read/export/inspection/status assertion; no write |
| PJT_TASK_DFF.PREPARE_GATE | step | 70 | execution_gate | prepared->PJT_TASK_DFF.DONE_PREPARED;incomplete->PJT_TASK_DFF.RETURN_ISSUES | PJT_TASK_DFF.DESIGN | stop | Require passed finished-package ancestor/value/template-order checks on exact candidate, counts and three source hashes, references, preservation and limitation preview; do not upload or require execution approval |
| PJT_TASK_DFF.TEST_GATE | step | 80 | execution_gate | approved->PJT_TASK_DFF.VERIFY;incomplete->PJT_TASK_DFF.RETURN_ISSUES | PJT_TASK_DFF.DESIGN | stop | Recheck native-template/composite-key order on identical candidate at existing pre-import handoff, delegate exact nonproduction artifact and disclosed limitations to owning Data Loader approval; submit only under its current approval |
| PJT_TASK_DFF.IMPORT_GATE | step | 85 | execution_gate | approved->PJT_TASK_DFF.VERIFY;incomplete->PJT_TASK_DFF.RETURN_ISSUES | PJT_TASK_DFF.DESIGN | stop | Recheck native-template/composite-key order on identical candidate at existing pre-import handoff; require verified applicable current-state/protection and full affected-set evidence, confirmed target, active task-bound Run Book, positive sequence and owning Data Loader exact-artifact approval; no production uncertainty exception |
| PJT_TASK_DFF.DEPLOY_GATE | step | 90 | execution_gate | approved->PJT_TASK_DFF.VERIFY;incomplete->PJT_TASK_DFF.RETURN_ISSUES | PJT_TASK_DFF.DESIGN | stop | User-confirmed exact application/code API deployment of independently verified configured state with effective privileges and its own action-time approval; no new import, full environment inventory or FSM uncertainty acceptance |
| PJT_TASK_DFF.VERIFY | step | 100 | execution_gate | verified->PJT_TASK_DFF.DONE_TEST;incomplete->PJT_TASK_DFF.RETURN_ISSUES | PJT_TASK_DFF.DESIGN | stop | For FSM review native result/warning/process logs and fresh independently completed saved-state export comparing requested/preserved values; DataLoader SUCCESS alone is insufficient. For a selected deployment require actual exact-target terminal/status/error evidence; unselected branches are Not Applicable; retain impact/transaction limits |
| PJT_TASK_DFF.DONE_READ | terminal | 110 | terminal | none | PJT_TASK_DFF.READ_GATE | stop | Selected read completed; configuration_submitted false; exported evidence only |
| PJT_TASK_DFF.DONE_PREPARED | terminal | 120 | terminal | none | PJT_TASK_DFF.PREPARE_GATE | stop | Immutable local candidate prepared; configuration_submitted false; submission_ready false until owning approval |
| PJT_TASK_DFF.DONE_TEST | terminal | 130 | terminal | none | PJT_TASK_DFF.VERIFY | stop | Selected submitted stage verified only within its evidenced scope; no implied unverified FSM impact, transaction acceptance or overall production qualification |
| PJT_TASK_DFF.RETURN_ISSUES | terminal | 140 | terminal | none | none | stop | Invalid/unsupported inputs, failed or unresolved stage, missing execution approval or partial/unknown result |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Finished package fails ancestor/value/order checks | Classify input_validation with affected member, data-row number for row failures and correction; COLUMN_ORDER_MISMATCH includes expected/observed headers or mapped key order without row values. Retain failed package/template hashes, block valid preview and create/revalidate a corrected immutable candidate before its applicable new approval. Never reorder approved bytes or retry the failed package automatically |
| Unknown template-helper result | Apply find_pjt_task_dff_template_result only for the already completed bound template process; preserve original unknown diagnostic, separately retain reconciled result and resume only normal preparation. Actual failed/nonterminal/timeout outcomes remain held with the original operation |
| Complete discovery reader unavailable | Use declared registration/export/reference evidence for supported preparation and retain false completeness flags. Block only a dependent import requiring unavailable evidence; a concrete nonproduction test may accept disclosed residual uncertainty. API-only deployment of verified configured state needs no complete environment inventory; never invent a reader |
| Registration/reference missing or known conflict | Block the affected package; no guessed storage, fabricated reference or risk acceptance that overrides an observed conflict |
| Read fails | Classify auth/privilege/transport/process failure through its owner; never interpret it as no setup or free storage |
| Native validation failure or adjustment | Retain the actual error/warning, including invalid/reserved identifier or adjusted name/order. Independently re-export; do not claim exact acceptance, silently rename or replay. A corrected artifact needs new owning approval |
| Export exclusions | Eligible deployed/sandboxed unprotected parents are exported; protected contexts and seeded labels are excluded. Missing rows are unexported, not absent |
| Partial import | The selected CSV path transforms intermediate FSM XML to seed data, enables full model validation and calls ADF loading with PATCHING and nocust=true. The attribute loop assigns supplied updateable attributes; absent intermediate attributes are not explicit clears. Model defaults and DML hooks still apply. The loader can commit in batches, and migration processes multiple files. A later failure does not undo earlier committed work; preserve logs and compare actual records before any separately approved correction. Do not claim unchanged hidden state. |
| Import-triggered deployment | Native import invokes deployment of already-ready flexfields across the environment, including other DFFs and KFFs. Import completion does not establish that deployment succeeded or stayed within the package. The controlled test may retain deployment_scope_verified=false with exact prior acceptance; it cannot claim full affected-set preservation. Normal imports, including production, require verified applicable state/protection and full affected-set evidence with owning approval; unavailable evidence blocks only that import. |
| Explicit deployment | Standalone deployment follows the common exact application/code API contract with current PJT_TASK target confirmation, with api_target_scope_source=current_request_confirmation. This is contract evidence, not independent source verification or a live receipt. Reconcile uncertain prior operations, verify configured state and privileges, then obtain exact environment/endpoint/payload approval immediately before POST. No new FSM package, full environment inventory or acceptance of unknown FSM impact is required for API-only deployment. Retain actual returned exact-target, job/status/validation/error evidence and report earlier FSM impact separately. Do not invent another endpoint or bypass the owning client. |
| Missing deployment job | A GET reads the associated job record. A missing request is not absent configuration or proof that import-triggered deployment failed |
| Timeout or lost response | Retain environment/task/process/job, last status, elapsed wait and next-check path; stop bounded polling, reconcile the same operation and never replay automatically |
| Synchronization or transaction | Record service synchronization success/skip separately from ADF deployment. Missing transaction adapter/evidence limits that stage; it does not invalidate verified setup results |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Invalid/missing field or native shape | Correct exact issue before side effects |
| catalog_or_metadata_mismatch | Unsupported branch, missing/conflicting registration, incompatible reference or known collision | Resolve actual evidence or return the scoped unsupported result |
| auth_expired_or_invalid / authorization_or_privilege | Rejected session or insufficient privilege | Owning client may refresh cached token once; otherwise stop |
| transport_or_environment / fusion_api_error | Network or service failure | Owning bounded read recovery; never blind write retry |
| process_timeout / process_failed | Nonterminal timeout, failure or partial outcome | Retain logs/IDs and reconcile same operation |
| artifact_persistence / approval_blocker | Cannot retain audit or exact owning approval absent | Stop before execution; retain a valid local preview when available |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Prepared preview | Exact target/application/code/key; supplied/derived/preserved fields, candidate column reasoning, registration/export/reference provenance and limitations; ZIP/hash and no-submission status |
| Import | Exact immutable package, active task/Run Book binding and verified applicable current-state/protection and full affected scope; only the nonproduction test exception may instead disclose and accept residual uncertainty. Use owning Data Loader/Run Book approval once |
| Deployment | Exact environment/application/code/endpoint/payload, current-request-confirmed targeting contract and independently verified configured state; separate action-time common-route approval. No FSM uncertainty acceptance or new import required |
| Completion | Prepared/submitted/terminal/exported-configuration-verified/target-deployment-verified/synchronized/transaction-verified results separately, with wider impact explicitly verified or unverified |
| Diagnostics | Safe evidence refs, failure class/stage/message/action and actual external IDs; redact credentials/tokens/private keys and sensitive payloads |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported or missing prerequisite | No direct definition REST, SQL, alternate loader, generic ESS or browser fallback |
| Approval missing | Do not upload/import/deploy. Do not confuse authoring permission or a prior checksum with current artifact approval |
| Retry or recovery | No automatic write replay, deletion, assumed rollback or restoration. Reconcile first and preview any supported correction separately |

## Controlled native qualification

Global-segment, context, ordinary-segment and label branches use explicit
supported attributes and omit unused
optional/audit columns. Validate the complete observed/proposed batch with
scripts/validate_design.py before materialization. Each supported branch needs
actual native acceptance and independent exact-field/preserved-export readback.
Context creation does not alter the discriminator; label creation does not
enable BI. Deletion and native clear, non-character storage, derived/formula/
custom validation and reporting/service branches remain held. No graph or local
validator pass is a live-success claim. Diagnose rejected or adjusted rows;
corrected immutable packages require new owning approval, never blind replay.
