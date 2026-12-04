# Error Handling

Source: design sections 9–11. Owning core/shared services perform export/import, approval, authentication and status operations; these rules do not implement transport or authorize execution.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input | Identify category, field and correction; rebuild preview after correction |
| Create From Date omitted without business-date context | Return input_validation at EXPCAT.APPLY_DEFAULTS; obtain a confirmed business IANA timezone or explicit From Date. Do not guess the host timezone or query an undeclared service |
| Unestablished native serialization | Return the affected field and unresolved encoding; do not submit or silently omit its clear intent. Other supported requests are not globally blocked |
| Undefined reference or serialization contract | Stop at authoring gap; do not bypass through browser, direct REST or guessed null marker |
| DFF field not exported, ambiguous or unusable | Stop the whole affected category request without preparing a partial row. Return exact reason and preserved request reference. Confirm coverage/exclusions before proposing additional-field configuration; the coordinator/router owns any supported Foundation configuration handoff |
| Customer chooses additional-field configuration | Preserve category inputs and return the read-only handoff. Do not invoke PJC-only creation or treat yes as concrete write approval. Missing Foundation configuration workflow is an explicit capability blocker; after a separately verified change refresh metadata and revalidate before resuming |
| DFF value-set or metadata service fails | Classify auth/authz, transport/environment, process timeout, Fusion API or catalog mismatch as appropriate. Preserve original export IDs and partial diagnostics; unknown constraints are not unrestricted. No blind export POST retry or alternate reader route |
| DFF applicability unresolved | Return constraints_unknown at EXPCAT.RESOLVE_REFERENCES; classify missing semantics as catalog mismatch. Retain exact constraint, completed checks, authority and resume action. This is an evidence gap, not proof the business value is invalid or Fusion rejected it |
| DFF verified applicable rule failed | Return invalid_value naming the failed rule and source-backed comparison; classify as input validation. Distinguish reader output, an assisted decision and an actual Fusion response |
| One request held among independent requests | Hold the whole affected category including its DFF; continue independent preparation and checks. Preserve agreed bulk membership until all records qualify or the owning workflow explicitly changes scope; never automatically import a reduced batch |
| Submission response lost | Preserve uncertainty and original request identity; resume original request and reconcile before any resubmission |
| Native import failure or partial result | Retain original status and ProcessLog, preserve successes, reconcile before separately approved correction |
| Receipt persistence failure | Do not claim success; recover original request identity and reconcile |
| Independent read-back route | Owning workflow obtains a separately approved post-submission data export through shared.setup-export.task-level-export; evaluate verify_expenditure_category_readback from ora_reference_lookups.md. This rule does not start exports or grant approval |

## Durable Output Handoff

This is the task's assisted output/recovery contract. The owning project workflow
performs the local writes through the declared core project services; this rule
does not add a writer, acquire Fusion data or change runbook processing.

| Situation | What Should Happen |
|---|---|
| Task outputs produced or changed | Resolve exactly one existing project from project_context and reuse its state/index. Ambiguous identity is input_validation. If no project exists, return the canonical initialization handoff; do not silently select or create another project from this task |
| Output destination preflight | Validate candidate sanitized outputs against Durable Output Contract. Use the task manifest's current artifact directory and filenames; run records use state/runs and token records use the shared token log. Resolve paths, reject traversal/symlink escape and missing/invalid project metadata, and check conflicts before writing |
| Existing artifact or no-change revisit | Use core.project-mgmt.artifact-version-manager to compare the candidate to the current registered artifact. A major change gets a new version and preserved prior reference; a minor replacement requires explicit confirmation. Reuse identical artifacts without replacing them; still record a new run and token estimate |
| Persist and register each changed task output | Save only the sanitized planning/checkpoint artifact under the selected project, then use core.project-mgmt.artifact-registry-manager with schemas/project-artifact.schema.json. Include artifact ID/type, producing task skill ID, project-relative repository location, version, actual review status, timestamps and checksum when available. New unreviewed artifacts are draft, never implicitly approved. Link service-owned evidence rather than copying it |
| Update project references | Use core.project-mgmt.project-state-manager with schemas/project-state.schema.json. Categories in state_updates describe affected outputs, not new JSON keys: retain artifact references in the canonical index and update only supported fields such as latest_run_ref and updated_at. Do not add configuration_blueprints, validation_results or token_usage_records as state keys; do not change runbook_control, active workflow, business status or sequence from a saved proposal |
| Record run and token estimate | Use a unique append-only run ID and schemas/skill-run.schema.json, including skill_id, started_at, actual completed_at/status, safe inputs/outputs and artifact_refs. Follow the state manager's token guidance and shared token logger; record the same estimate, estimation scope and log_ref in token_usage. A completed local handoff means persistence completed, not Fusion acceptance |
| Artifact, registration, state, run or token write failure | Stop the affected handoff with artifact_persistence; retain completed writes and prior registrations. Record a failed schema-valid run when writable, with notes identifying stage, failure class, safe cause, completed artifact refs and next action. If the diagnostic write also fails, report that failure without claiming persistence or switching project. No Fusion action may be replayed to repair local persistence |
| Resume a partial handoff | Reconcile existing artifacts/checksums/versions, index entries, state refs, run and token log through the same services. Resume only missing local steps; do not overwrite, double-register, duplicate an already logged activity or invent completion. If service support is unavailable or ownership is ambiguous, preserve the blocker rather than substitute another writer |
| Protected or sensitive runtime material | Never persist Data Loader session sources, payloads, hashes, previews or approval objects, nor tokens, secrets, private keys or sensitive customer values. Persist only the allowed sanitized task outputs and supported safe service references |

### Synthetic Handoff Walkthrough

This is a local assisted walkthrough of the contract, not a report of writes or
Fusion tests. For a selected synthetic project and a new run, a plan and routing
decision become two draft configuration_blueprint registrations and the check
summary becomes one draft validation_result registration. Each retains the task
skill ID, version, safe location and timestamps. The workflow records their refs
in one schema-valid run, updates only latest_run_ref/updated_at in project state,
and records the same scoped token estimate in that run and the shared log.
On an identical revisit it reuses all three artifacts and appends a new run.
If registration fails after a file save, it reports artifact_persistence and the
saved file reference; recovery reconciles that file with the index before adding
the missing registration. It never resubmits an import or labels the unfinished
handoff complete. A minor replacement without confirmation remains blocked.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Exact target, action, business identity, proposed changes, immutable artifact/checksum, unresolved checks and approval scope |
| Resolved From Date | Show supplied/defaulted/preserved provenance and final StartDateActive. For a current-date default include the agreed timezone and captured instant; retain the prepared value across midnight until intentional re-preparation |
| Rule completion | Readiness is not authorization or proof of Fusion acceptance |
| Success | Original request terminal success plus independent read-back of approved state; no claim from submission alone |
| No-op | Complete exact-match evidence and confirmation that no request was submitted |
| Evidence scope | Disclose the bounded historical narrative and generic test limitations in ora_input_validation.md. Native existing To Date update/clear and DFF clear are not proved; do not claim current target acceptance or bulk atomicity |
| Description update preview | Show supplied intent separately from serialized data: omitted input preserves the resolved baseline; explicit clearing submits an empty cell. Show before/after values and flag any unknown baseline; approval remains bound to the exact archive |
| Description read-back | For an explicit clear, require the exported Description to be empty; for omission, compare with the retained baseline. Import success alone is not proof of either result; stop on mismatch without automatic resubmission |
| DFF omitted | No new DFF mapping/discovery gate was run. Preserve update baselines and honor already-known mandatory/default blockers. Fusion may require other customer-configured data; do not promise acceptance or fabricate values |
| DFF supplied | Show requested label/value, resolved segment/name/prompt/context, storage column and category header, applicable constraint results and acquisition source/time. Separate metadata, value-set validation, deployment and persisted/UI readback evidence; never promote prepared cells to saved-state parity |
| DFF diagnostic provenance | State whether the reader actually ran, its exact code and constraint checks or handoff, versus an earlier assisted decision. Unresolved is not invalid; never invent a reader or Fusion rejection |
| DFF read-back | Compare every requested value and preserved DFF cell in an independently acquired category export. UI acceptance needs the actual displayed label/value as separate evidence. Report missing/changed values even when import status says success; do not normalize blank/null/N without proof |
| To Date or optional DFF clear | Show clear intent, resolved baseline and logical desired state; disclose that native encoding is not established and execution is blocked for the affected request until proved |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Undefined routes | No task-specific REST, ESS, FBDI or HDL fallback |
| Unknown previous outcome | No blind retry or duplicate submission |
| Secrets or diagnostic data | Never expose credentials, tokens or sensitive complete payloads |
| Design review status | No claim that SME review or documentation authorizes a live change |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXPCAT.EXECUTION_GATE | decision | 6 | execution_gate | ready->EXPCAT.RETURN_READY;missing->EXPCAT.RETURN_ISSUES | EXPCAT.ENFORCE_DESIGN | stop | Require completed contracts and evidence before owning Data Loader preflight |
| EXPCAT.RETURN_READY | terminal | 7 | terminal | none | EXPCAT.EXECUTION_GATE | stop | Return rule results only; Data Loader still owns immutable approval and submission |
| EXPCAT.RETURN_ISSUES | terminal | 8 | terminal | none | none | stop | Return blocking input, dependency or authoring issues; no mutation |
