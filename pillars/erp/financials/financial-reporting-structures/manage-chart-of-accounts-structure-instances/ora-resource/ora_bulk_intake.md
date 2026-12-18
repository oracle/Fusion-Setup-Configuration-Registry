# Bulk Intake

## Accepted Bulk Inputs

| Input Format | What Must Be Provided | How Rows Are Processed |
|---|---|---|
| Complete same-task FSM CSV export and metadata XML | Every required exported file and column; template-only files only when needed to clarify shape | Validate, default, lookup, then preview each row |

## Preview and Execution Rules

| Gate | Requirement |
|---|---|
| First-go import readiness | List files, XML, columns, generated/defaulted values, source evidence, unresolved values, and approval state |
| Unresolved technical value | Do not generate or submit package |
| UI label in technical field | Block unless export or metadata proves acceptance |
| UPDATE_SHORTHAND_FLAG | Prepare only the exact existing parent and target instance row from an approved fresh completed same-task export. Preserve all target fields except the flag and retain all original files, metadata and headers. Leave other CSVs header-only; never replay structure, segment or unrelated instance changes. |
| Local preparation and preview | Execute the Markdown procedure below with general-purpose local tools; preparation is not approval. Evaluate captured Data Loader sources against the retained baseline/audit and update branch; retain the native preview/session approval contract. |
| Verify exclusive update | After successful load, obtain an approved fresh export and follow the Markdown saved-state comparison below. Require desired saved flag and unchanged business data across all exported CSVs; ignore only the five named audit columns. Concurrent drift requires review. |

## Exclusive flag update procedure

This section owns the local algorithm. Do not depend on a task-specific executable, import a removed implementation, or substitute a separate implementation's tests for validation of these instructions. Codex may use general-purpose local tools or temporary project-local code to carry out these steps. Temporary code is an execution detail, not a new runtime dependency to merge. The shared export and Data Loader skills remain the only live transport/approval routes.

### 1. Capture and validate the baseline

1. Obtain explicit operation UPDATE_SHORTHAND_FLAG, the resolved environment, KFF/application, exact existing instance code, expected-current flag and desired flag. Run the declared identity lookup; a missing/ambiguous target blocks updates. No creation fallback is allowed.
2. Obtain the separately approved fresh complete same-task export. Apply every check in [Exclusive update baseline gate](ora_input_validation.md#exclusive-update-baseline-gate), including a unique parent and target before a no-op can be accepted. A server COMPLETED result alone is insufficient when the target rows are absent.
3. Keep the originally captured ZIP bytes, SHA-256, member order, exact XML bytes, ordered headers and parsed rows as one retained baseline snapshot. Parse quoted CSV rather than splitting lines or commas. Do not trim or convert cells. When implementation variables are used, keep the archive bytes distinct from loop/member bytes so the baseline fingerprint cannot become a last-member hash.
4. Bind the instance by the tuple (FND_APP_KEY_FLEXFIELD.KeyFlexfieldCode, FND_APP_KEY_FLEXFIELD.ApplicationId, StructureInstanceCode). Bind its parent by (KeyFlexfieldCode, ApplicationId). Match complete strings exactly; do not use name substrings, fuzzy aliases or a match in another application.
5. Compare exported current with expected first. A mismatch blocks even if current already equals desired. Only after the complete gate passes, equal current/desired produces status=no_change, package_created=false and no package, upload or import. Record the verified identity, flags and baseline fingerprint.

### 2. Construct and check a change package

1. A differing valid current/desired pair takes COAINS.UPDATE_DIFF. Copy the exact existing parent row and target instance row from the retained snapshot. Change only ShorthandAliasEnabledFlag in the copied target row. Preserve all other fields, including empty strings and audit values, exactly during local preparation. Apply no CREATE defaults or structure/segment transformations.
2. Retain every member and its original order. Keep ASM_SETUP_CSV_METADATA.xml byte-for-byte unchanged. Retain every CSV's original ordered headers. Write the one existing parent in FND_APP_KEY_FLEXFIELD.csv and the one modified existing target in ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_INSTANCE.csv. Every other CSV contains its header and no data rows; do not omit a member or replay unrelated baseline rows.
3. Serialize valid UTF-8 CSV with correct quoting and escaped quotes; preserve the baseline's line-ending convention for each member. Format preservation concerns the cell strings and ordered columns, not an assumption that all CSV bytes remain identical after serialization. Never replace missing cells with inferred defaults.
4. Before Data Loader capture, validate the prepared member map against the retained baseline: same member set/order, identical XML bytes and ordered headers; parent rows exactly equal the selected baseline parent; target rows exactly equal the selected baseline target with only the flag replaced; every other table has zero rows. For this preparation difference, ignore no columns, including audit columns. Any other difference blocks preview.
5. Use fresh, exclusive-create package and audit paths under the active project; never overwrite a reviewed output or baseline. If audit/package persistence fails or only one artifact is written, stop before preview, retain the partial outcome and use fresh paths after reconciliation. Read the written package once to establish its whole-ZIP SHA-256 and confirm the authored member/row checks. Preserve the original baseline hash separately.
6. Save a machine-readable audit with operation, environment, full identity, expected/current/desired, source export ProcessId, baseline and package paths/hashes, the one member/field before/after change, preserved members/headers and a recorded time. Set live_submission_performed=false. A completed local audit does not approve a Fusion import.

### 3. Hand off through Data Loader

1. Start a fresh core.data-loader persistent session with the immutable package and the real active project/task context. Retain its process/preview lifecycle. Do not use a direct FSM import, SQL, guessed PATCH or browser flag edit.
2. Evaluate the session's captured nativeSources/records against the retained baseline/audit and the authored update branch. Do not reopen load sources for Task Hook evaluation. Confirm captured rows/headers match the prepared expectation; use the session's captured identity/hash when exposed, never invent a byte fingerprint from decoded text. All seven planned resource results remain required, with CREATE-only defaults marked not applicable.
3. Present the unmodified native Business Object Validation preview and wait for later contextual user approval. Approve the exact pending preview in that same session once. If the package/context changes or the process is lost/expired, require fresh capture, validation and approval.
4. Return the accepted-initiation report immediately. Check the existing request only when the user requests status; use core.data-loader for the data set, errors and FSM ProcessLog. Do not automatically retry an upload/import or infer saved state from an accepted request.

### 4. Compare independently saved state

1. After confirmed successful import, obtain a separately approved fresh complete same-task export. Reapply the environment/task/shape/identity gate to it. Do not infer the saved flag from the submitted package, an earlier export or chartOfAccountsLOV, which omits it.
2. Require the retained before target's flag to equal expected and the fresh saved target's flag to equal desired. A mismatched or missing row blocks success. Require the complete before/after member-name sets and every CSV's ordered headers to match. Process-specific metadata XML values may differ between independent exports; each must independently prove the same task/environment and completed export type/status.
3. Form an expected complete before-data set by replacing the flag on only the exact target row with desired. Leave all other before rows unchanged, including unrelated instances, structures, segments and labels.
4. For each CSV, compare the expected rows with the fresh saved rows as multisets of complete (column name, string value) records. Row order is irrelevant; duplicate multiplicity is significant. Exclude only CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy and LastUpdateLogin from this saved-state comparison. Do not ignore similarly named columns, other business fields, missing rows, changed duplicate counts or any headers.
5. A passing result records status=verified, full identity, before/saved flags, whole-ZIP before/after SHA-256, ignored column names, verification export ProcessId and time, and all_other_exported_business_fields_preserved=true. Otherwise record the affected members/fields as differences and block an exclusive-success claim. Do not silently tolerate concurrent business-data drift.
6. For a Y-to-N-to-Y test, verify saved N before its deployment request, complete that deployment, then prepare the return leg from a verified N baseline. After the Y import and before its deployment request, verify N-to-Y and separately compare the original Y snapshot with the saved Y snapshot using the same multiset rule. Both transitions and original-to-final preservation must pass before final deployment; the deployment status then completes the round trip. If restoration is pending/failed, retain the last verified saved state as partial completion.

### 5. Deploy after each successful flag update

1. After each UPDATE_SHORTHAND_FLAG import succeeds and the independently saved flag/business-preservation comparison passes, execute the post-update deployment flow in [Execution Contract](ora_rest_execution.md#post-update-kff-deployment). Saved-state verification alone does not complete the update workflow.
2. Delegate to core.fusion-api.apps-common.key-flexfields for the resolved parent application/KFF. Deployment is flexfield-wide, not instance-only; disclose that scope. Keep deployment transport in core.fusion-api.rest-api-client. Retain the existing exact-request approval requirements, honoring an explicit user auto-approval instruction for this active workflow.
3. Verify the desired saved flag and exported business-field preservation before submitting deployment. Confirm the resulting deploymentStatus is DEPLOYED and retain its validation/error evidence. After deployment, verify deployment status only; do not create another flag/business-field verification export as a completion requirement. Record pre-deployment saved_flag_verified and deployment_verified as separate results and never infer either from the other.
4. For Y-to-N-to-Y, complete import N, saved-N verification and deployment N before preparing return Y from a verified N baseline. Then complete import Y and saved-Y verification, including original-Y versus saved-Y preservation, before deployment Y. Declare round_trip_verified only when both pre-deployment saved-state comparisons, original-to-final preservation and both deployments pass. No post-deployment flag/business verification is required for either leg.
5. A verified no-op submits no import and no deployment. Failed, incomplete or ambiguous imports do not trigger deployment. An active deployment is monitored using its existing identity; never submit another POST to check progress. Failure, missing status, transport error or timeout preserves the last verified saved flag with deployment pending/failed and blocks round-trip completion and the next leg. Follow the owning core workflow for any explicit recovery or continuation.

Snapshot evidence is not atomic server-side compare-and-set. DEPLOYED verifies the KFF deployment state; it does not certify alias definitions, cube readiness or runtime entry behavior. Preserve the shared/core approval and retry boundaries for every operation.

## Local acceptance scenarios

Use synthetic fixtures for negative cases and recorded exports only for explicitly selected offline replay. Run these cases with local general-purpose tools following the procedure, without importing a task-specific runtime module. Persist inputs, expected/observed outcomes, differences and source hashes under the project, outside the reusable skill folder. Local outcomes are not new Fusion execution evidence.

| Case | Input or change | Expected outcome |
|---|---|---|
| MD01 | CREATE with explicit Y and explicit N | Preserve each exact value |
| MD02 | CREATE with missing/null or zero-length flag | Default to N only for those inputs |
| MD03 | Lowercase, padded/whitespace-only, boolean, numeric or unsupported flag | Block; no coercion/default substitution |
| MD04 | Existing current Y, expected Y, desired N | Prepare only the exact Y-to-N change |
| MD05 | Existing current N, expected N, desired Y | Prepare only the exact N-to-Y change |
| MD06 | Complete gate passes and current=expected=desired | Verified no-op; no package/import |
| MD07 | Expected differs from current, including when current=desired | Block stale comparison |
| MD08 | Missing/duplicate target or only another application matches | Block; never create |
| MD09 | Wrong task/environment, incomplete export or missing flag header | Block baseline |
| MD10 | Missing/duplicate parent or all CSVs header-only | Block, including a proposed no-op |
| MD11 | Unsafe path, duplicate member, directory, symlink, excessive expansion/member count or unknown non-CSV member | Block before extraction/preparation |
| MD12 | Duplicate/empty headers or malformed row widths | Block; do not repair cells |
| MD13 | Prepared package changes XML, ordered headers, parent, another target field or adds other data rows | Block before preview |
| MD14 | Package/audit destination already exists or artifact persistence is incomplete | Do not overwrite or submit |
| MD15 | Whole ZIP hash differs from last member hash | Audit must use the whole ZIP hash |
| MD16 | Saved flag wrong/missing, member/header drift or target business-field change | Block saved-state success |
| MD17 | Unrelated instance, segment or other business row changes | Block exclusive success |
| MD18 | Only one or more of the five named server audit columns change | Permit if desired flag/all business data match |
| MD19 | Row order differs, but values and duplicate counts match | Permit; changing a duplicate count must block |
| MD20 | Complete saved Y, N and final Y snapshots | Both transitions and original-to-final preservation must pass |
| MD21 | Graph paths CREATE, existing CREATE match, update change and update no-op | Distinct correct terminals; update paths never apply CREATE defaults |
| MD22 | Successful flag import and matching saved-state export | Deployment remains required; saved-only result is partial completion |
| MD23 | Valid no-op or failed/incomplete import | No deployment POST |
| MD24 | Deployment accepted or still DEPLOYING | Do not claim deployed or start the next leg; monitor existing deployment only |
| MD25 | Deployment error, ambiguous response or polling timeout | Preserve actual saved flag, retain diagnostics and block completion; never automatically resubmit |
| MD26 | Saved flag/business preservation passed before request, then deployment reports DEPLOYED | Mark saved_flag_verified and deployment_verified independently; complete without another saved-state export |
| MD27 | Saved flag is missing/wrong or business data differs before the deployment request | Block deployment; retain the actual partial state and differences |
| MD28 | Y-to-N-to-Y with deployment evidence for only one leg | Do not declare round_trip_verified; require both deployments and original-to-final preservation checked before final deployment |
| MD29 | Both pre-deployment saved-state checks and both deployments pass, with no post-deployment export | Complete the round trip; do not block or dispatch another export for post-deployment flag/business verification |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COAINS.BULK | step | 7 | process_bulk | ready->COAINS.GATE | COAINS.DEFAULT | stop | CREATE and object absent |
