# Error Handling and Execution Gates

The graph validates task rules and returns to the invoking workflow. It performs no configuration write. core.data-loader owns the eventual immutable package preview, approval, submission and status workflow. A registry-readiness override does not authorize a Fusion import, supply an unknown field value or prove a controlled test passed.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input validation or parent conflict | Return exact invalid/missing fields and keep the package unsubmitted |
| Catalog/schema mismatch | Reject wrong task ownership, native members, headers or unsupported CSV flag before submission |
| Auth or privilege failure | Stop; only the owning client may perform documented bounded recovery for a read. Never replay upload/initiation/import after auth rejection or invent a privilege diagnosis; never expose credentials |
| Failed reference or dependency read | Distinguish failed request, zero matches and ambiguity; hold the affected operation |
| Unknown write behavior | Use the supported create preparation and serialization contract from ora_input_validation.md and enforce the declared creation policy in ora_design_enforcement.md. Known current name/code mappings and explicit processing-size overrides do not require exhaustive combination experiments. Stop on a missing technical mapping, unsupported operation or declared policy failure; refuse updates/null/clearing. On partial, failed or uncertain submission, preserve errors and the original receipt, reconcile all affected hierarchy levels through declared read/status routes, and stop before another write. Do not promise atomicity, rollback or safe replay |
| Commitment type or raw-import dependency failure | Return commitment_type_required or raw_import_required with the affected document and input field. Apply the requiredness contract in ora_input_validation.md and the bounded creation policy in ora_design_enforcement.md; do not guess a commitment type or overwrite an explicit raw-cost No. Correct the draft before Core capture |
| Unchecked-field encoding or missing policy columns | Return unchecked_flag_must_be_blank or missing_policy_columns from scripts/validate_package_hierarchy.py. Follow ora_reference_lookups.md for lookup-backed native encoding. Reject the package before submission; never repair captured bytes. A corrected draft requires fresh validation and Core capture/approval |
| Explicit Bounded Native Qualification | Follow only the manifest's one-create non-production experiment. Retain the original incomplete-rule findings and exact user waiver reason as overridden results through Core; do not rewrite graph transitions or claim normal production validation passed. Nonwaivable scope, target, authentication, integrity and approval failures remain blocked |
| Explicit Bounded Exact-Repeat Qualification | Require the separate manifest procedure, original verified create artifacts, fresh unchanged baseline, repeat-specific user exceptions and fresh Core exact-package approval. Never reuse the first create approval or submit a changed-value package. Unchanged readback alone cannot distinguish rejection from accepted repeat; Core terminal status remains independently required |
| Explicit Bounded Minimum-Input Qualification | Require its separate manifest procedure, fresh baseline, exact selected-profile fixture, six accepted exceptions and fresh Core approval. Rejecting blanks is a useful native result, not permission to substitute N, guess defaults or retry. Preserve any partial hierarchy and compare observed values independently after a separately requested results workflow. Historical qualification approval never authorizes an ordinary production load |
| Process timeout | On an explicitly requested status check, retain target, task, data-set name, original Data Loader RequestId/ContentId and any resolved FSM migration identity, last status and elapsed wait; stop with the same-request next-check path. Never assume RequestId is the FSM ProcessId |
| Failed or warning-bearing process | Retrieve and retain redacted process status/log where available; return errors and partial successes distinctly |
| Fusion business-rule rejection | After the explicitly declared creation policy passes, Fusion owns remaining accounting, commitment, class, date-range, cross-charge and feature-eligibility validation. Return the actual native message and affected hierarchy; do not invent additional pre-import rules, silently correct business settings or retry. A corrected package requires fresh review and Core approval |
| Lost response or receipt | Reconcile original Data Loader acceptance identity and independently verified business state through supported read/status routes before considering a new submission; never automatically replay |
| Approval/persistence failure | Stop before another write; retain sanitized diagnostics and safe resume stage |
| Preparation default or override mismatch | Preserve supplied values except the declared processing-size normalization in ora_design_enforcement.md; retain its original and prepared values separately. Preparation issues, explicit blank/null and an absent key are distinct; never erase one by defaulting. If Core already captured the source, cancel before changing the draft and require fresh validation and approval |
| Readback differs from intended source/document/entry values | Return failed verification; do not release downstream completion |
| FSM groups source/document/entry under one detail object | Completed object blocks may refer to a previously processed parent/detail group. Use terminal status and failed/warning totals, then independently verify base rows; neither the number of displayed detail rows nor an already-processed note proves duplicate loading or complete hierarchy persistence |
| Heading-only translation inputs produce translation rows | Treat generated rows for the new fixture as observed importer effects and verify them; protect all pre-existing translation rows. Do not require the after-export translation members to remain empty or infer a translation-maintenance contract |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Invalid or incomplete names, dates, fields or package shape | Correct exact input before preview |
| catalog_or_metadata_mismatch | Wrong task/package/schema or unsupported flag | Obtain the exact supported native contract |
| auth_expired_or_invalid | Cached credentials rejected | Use the owning client's one permitted refresh; stop if rejected again |
| authorization_or_privilege | Missing privileges or persistent permission failure | Correct destination privileges through the owning workflow |
| transport_or_environment | Network/target failure | Diagnose and permit only bounded read retries |
| fusion_api_error | Fusion API rejects request | Persist redacted status and message; correct the exact failure |
| process_timeout | Polling bound elapsed | Report and resume checking the original process with permitted authorization |
| process_failed | Failed, error-bearing or partial process | Inspect log and independently reconcile business state |
| artifact_persistence | Cannot retain permitted task-owned preparation references, acceptance identity or diagnostics | Stop unsafe continuation; preserve sanitized recovery information; do not reconstruct provider receipts or keep pillar copies of internals; only prescribed Core verification outputs and the Data Loader-managed execution evidence may be retained |
| approval_blocker | No current immutable-artifact approval or requested scope exceeds contract | Return the exact gate; obtain approval only through the selected runtime workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Before handoff, review the exact target, parent TaskCode, operation, prepared source/document/entry values and each preparation default's original absent state, applied meaning and provenance. Disclose each processing-size normalization as Requested -> Prepared using the helper's normalizations and field_provenance; no separate rounding conversation. Hand the reviewed package and evidence to core.data-loader for its documented workflow; do not construct its approval or execution records |
| Approval binding | Bind approval to that exact target/action/artifact; any material package, scope or target change invalidates it |
| Submission durability | Accept only the owning core.data-loader success result with nonblank RequestId; preserve its returned ContentId, RequestId and dataSetName with permitted target/project/task acceptance context before another external action. Helpers do not create a durable receipt themselves. Return In Progress without automatic polling; only a later explicit status/results request may resolve that same data set and its FSM migration identity through Core's status workflow. Never persist pillar copies of provider internals; retain only the prescribed Core verification outputs and Data Loader-managed execution evidence |
| Completion | Require terminal process result plus matching independent source/document/entry readback; a test specification is not a test result |
| Create values and derived outcomes | Compare every prepared value serialized explicitly, including defaulted values resolved through live lookups, exactly against its documented native_value. Explicit No for CommitmentFlag and ModifyInterfaceFlag serializes as blank under ora_reference_lookups.md; retain lookup_code N as provenance rather than comparing that code to the export cell. For native-only/optional blank inputs, record the actual exported state. The historical v4 combination observed AcctDuringImport and AllowInactiveSuspAssgnFlag becoming N; do not impose those two results on every combination. Verify generated translations against actual base rows and protect every pre-existing row. An unexplained changed value or effect fails verification and requires investigation |
| Failure | Status, stage, failure class, message, recommended action, environment, artifact references and external process identity; redact secrets and sensitive row values |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Existing or predefined record in initial fixture | No update, deletion or silent overwrite |
| Requested alternate REST, ESS, FBDI or HDL route | No substitute route without its exact supported task contract and fresh preview/approval |
| Unknown null, omission or blank behavior | No invented clearing, defaulting or preservation rule |
| Uncertain earlier submission | No automatic resubmission, retry or new package load |
| Structural registry validation passes | No claim that a Fusion load, controlled test or independent readback passed |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PTXS.EXECUTION_GATE | decision | 8 | execution_gate | ready->PTXS.RETURN_VALIDATED;missing->PTXS.RETURN_ISSUES;unsupported->PTXS.RETURN_REFUSAL | PTXS.ENFORCE_DESIGN | stop | Check runtime contract, controlled-test completion and preview requirements before returning to the selected FSCR executor; RETURN_VALIDATED means task-rule handoff only |
| PTXS.RETURN_ISSUES | terminal | 9 | terminal | none | none | stop | Return MISSING or FAILED with exact blockers, redacted evidence and safe resume action |
| PTXS.RETURN_REFUSAL | terminal | 10 | terminal | none | none | stop | Return UNSUPPORTED for operations outside the declared task scope |
| PTXS.RETURN_VALIDATED | terminal | 11 | terminal | none | PTXS.EXECUTION_GATE | stop | Return validated task-rule handoff to the invoking FSCR workflow; no successful import or configuration change is implied |
