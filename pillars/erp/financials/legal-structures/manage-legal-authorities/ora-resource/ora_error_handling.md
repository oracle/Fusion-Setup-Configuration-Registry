# Manage Legal Authorities Execution Gates and Errors

The graph prepares or verifies one task; it contains no mutation action. A prepared graph is not an import. The owning workflow performs the declared shared export and Data Loader stages and reinvokes this task with phase=verify after receiving results. For package validation invoked before Data Loader preview, evaluate the design rules again against the captured native source and immutable candidate package; a prior abstract change-set check does not authorize a different package.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Preparation gate | Require exact target environment and task, active routed project/Run Book, valid session/privileges, complete applicable lookup evidence, successful validation, intended-row diff and safe project paths. Return READY_FOR_LOADER to the owning workflow to build/validate the package and obtain its single authoritative Data Loader approval. Do not submit directly or ask for duplicate approval here |
| No-change gate | Return READY_FOR_VERIFICATION and skip import. Run phase=verify against actual current identity, type and requested child values. A create collision remains an error; no-op does not override create intent |
| Successful submitted result | Inspect terminal result plus every object/row warning, then verify name/number, unique tax type/profile, LEGAL_AUTHORITY usage, requested category/address/purpose values, stable pre-existing party/site/profile identity and all omitted selected values. Require all expected facets, using a fresh declared export for CSV-only evidence. Preserve unrelated rows from the preflight export. Only phase=verify may return verified change |
| Completed with warnings or errors | Preserve per-authority and per-object successes plus an errors array. COMPLETED_ERRORS is failure even when some objects committed; warnings require explicit reconciliation before success. Do not infer success from HTTP 200, submission accepted or ProcessCompletedFlag alone |
| Tax PartyId-required after root creation | Research found missing tax PartyName could fail the tax object after party creation. Read party and tax separately; prepare only the missing/failed tax repair with exact canonical name and number under a separately reviewed repair scope. Never recreate the successful root |
| Missing OverallPrimaryFlag | Research address create failed without this flag; tax warnings about multiple matches could accompany zero organization matches. Inspect actual identity cardinality and per-object results, correct only the failed request and preserve successful batch members |
| Required OrganizationName/UniqueNameAlias on replay | Nonempty OrganizationName alone is insufficient for an existing profile update. Refresh selected profile, preserve nonblank alias and unrelated values. Correct package and obtain owning loader approval before retry |
| Rename alias readback | Native rename testing observed Fusion regenerate UniqueNameAlias to the new OrganizationName despite the import retaining the prior alias. Reconcile this as a system-derived change only when the submitted profile retained the prior nonblank alias, the saved alias equals the requested final name, party/profile identities are unchanged, and complete before/after comparison proves all unrelated business values preserved. Disclose the alias change and refresh it for later work; do not repair it back or fail preservation solely for this verified derivation. A different alias change, missing evidence or identity/business mismatch remains a verification failure |
| Contact native failure | Research observed EmailVerificationDate String-to-java.sql.Date conversion, null RelationshipVOImpl.first() and ORG_CONTACT exclusivity failures, including an unchanged native contact roundtrip. Do not invent dates or bypass usage rules; contact writes remain unsupported |
| Country-specific geography failure | Report exact field/record and sanitized native diagnostic. The unproven geography lookup cannot be used to reject or certify an address; user correction must follow actual native validation |
| Partial or uncertain import | Stop new submissions, retain the owning service's process/evidence references and required immutable artifact and approval envelopes, and reconcile current records through declared reads. Follow Data Loader retention rules after partial or uncertain failure. Resume only unresolved intended rows after a new preview and authorized retry. Do not resubmit an entire batch to repair one row |
| Authentication or transport | Delegate one eligible cached-token refresh/read retry and bounded read-only transient retries to core; final privilege/schema failures stop. No raw token or credential handling in this skill |
| Polling timeout | Owning shared/core service uses its declared polling interval and a bounded 180-second wait for the task research contract unless the active service requires a different explicit bound. Stop at the bound, report target, task, ProcessId, last status and elapsed wait. Resume retrieval for that process through the owning workflow; no blind export/import resubmission |
| Native schema drift | Stop on different CSV members/headers/metadata or incompatible REST fields. Keep the new export as project evidence for authoring review; do not pad, rename or reorder guessed columns |
| Artifact persistence failure | Stop before live operation if required project source artifacts or permitted diagnostics cannot be preserved. Never overwrite another run's evidence or move durable exports outside the active project exports directory. Retain the exact helper-produced immutable artifact and approval evidence required by Data Loader; never reconstruct them or bypass its integrity checks |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid business fields, contradictory batch, unsupported clear or malformed ZIP | Return MISSING or UNSUPPORTED with exact affected fields; fix before submission |
| catalog_or_metadata_mismatch | Wrong task, unsupported CSV flags, native schema mismatch or broken resolver contract | Stop and correct task/schema evidence |
| auth_expired_or_invalid | Cached-token rejection before successful permitted refresh | Use owning auth workflow once; login remains user-owned |
| authorization_or_privilege | Access denied after eligible refresh or required role missing | Stop with access requirement; do not switch execution identity |
| transport_or_environment | Network/timeouts/service unavailable during read | Use only bounded core read retries; preserve target and endpoint context |
| fusion_api_error | HTTP error or native service failure | Preserve sanitized status, endpoint, response summary and ECID if available |
| process_timeout | Job did not reach terminal status within configured wait | Retain process reference and safe next-check path; no duplicate submission |
| process_failed | Completed-errors, unresolved warnings, partial success or readback mismatch | Retrieve process log, list successful/failed units, reconcile before retry |
| artifact_persistence | Unsafe paths, unwritable output or lost evidence | Restore safe project storage before side effects |
| approval_blocker | Missing or stale Data Loader approval, unsupported retry or broader change | Owning workflow requests only the missing approval bound to the exact artifact |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Business preparation | Review intended authority changes, public keys, disclosed defaults/dates and known support boundaries before starting the load. Verify target, selected parent context, native row counts and unrelated-row exclusion internally against the selected source |
| Data Loader preview and approval | Display the owning loader's required user-friendly validation preview and final approval question, preserving its required fields. Do not expose raw approval JSON or sensitive diagnostics. Use the prescribed Task Hook and Data Loader approval lifecycle bound to the exact immutable archive and target; source/target changes require fresh validation, preview and approval |
| Error | Stage, failure class, affected request, native diagnostic summary, partial successes, safe next action and evidence references; distinguish validation rejection from Fusion failure |
| Persistence | Use active project artifacts for permitted sanitized research/run summaries, exports for shared-service native exports, and state/runs for durable run records. Persist status, stage, failure_class, message, recommended_action, environment and permitted evidence references through owning project services. Follow Data Loader and Task Hook for exact helper-produced validation-result, immutable archive and approval-envelope retention and cleanup; never regenerate or hand-edit those outputs. Requested status logs follow its separate diagnostic workflow. Track token usage under the manifest policy |
| Redaction | Never persist credentials, tokens, private keys, full base64 packages or raw sensitive payloads in diagnostics or skill source. Opaque runtime IDs/links remain within the selected service's authorized records; graph evidence uses sanitized artifact references and comparison outcomes |
| Final outcome | Exact task code/name, terminal Rule ID, completed path, observed facts, unresolved issues, verified side effects and one safe next action. READY_FOR_LOADER and READY_FOR_VERIFICATION are preparation outcomes, not ALL_GOOD |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported fields or contact branch | No silent dropping of fields, fabricated successful result, UI/database workaround or additional setup REST mutation |
| Missing evidence or failed validation | No upload, no guessed row/key/default and no treating an inaccessible reference as absent |
| Uncertain or failed submission | No automatic POST/import replay, new authority number or unconditional deletion; reconcile existing state first |
| Review versus live execution | Do not run an import or export merely to audit these resource files; tests prepared from evidence are not executed tests |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLA.GATE | decision | 60 | execution_gate | ready->MLA.READY_LOADER;blocked->MLA.ERROR | MLA.DESIGN | stop | Changed preflight: validate preparation gate and handoff facts; Data Loader retains mutation/approval ownership |
| MLA.READY_LOADER | terminal | 70 | terminal | none | MLA.GATE | stop | Return READY_FOR_LOADER; owning workflow prepares and revalidates captured package, previews, approves and imports via core.data-loader; then invokes phase=verify |
| MLA.READY_VERIFY | terminal | 80 | terminal | none | MLA.DESIGN | stop | Return READY_FOR_VERIFICATION with no import; owning workflow invokes phase=verify |
| MLA.DONE_NOOP | terminal | 120 | terminal | none | MLA.RESULT | stop | ALL_GOOD only for independently verified unchanged requested state and no submitted mutation |
| MLA.DONE_VERIFIED | terminal | 130 | terminal | none | MLA.RESULT | stop | ALL_GOOD only after completed result/log reconciliation and independent per-record readback of the submitted change |
| MLA.ERROR | step | 140 | error_handler | disclosed->MLA.ISSUES | none | stop | Any declared failure transition; classify and preserve sanitized diagnosis without retry or mutation |
| MLA.ISSUES | terminal | 150 | terminal | none | MLA.ERROR | stop | Return MISSING, UNSUPPORTED or FAILED according to the disclosed issue; preserve partial results and safe resume stage |

## Qualification and Source Boundaries

Research completed on 2026-12-10 against a native export identifying release 11.13.27.04.0: 13 import attempts, six terminal COMPLETED results, seven COMPLETED_ERRORS results with partial successes recorded separately. This is research evidence, not execution of the newly authored skill. Successful cases established minimal authority creation, Both with address/category/Legal purpose, targeted updates, alias-preserving replay and Mailstop clearing with one-time address/Address2. The project research workbook retains the 20-file/962-column inventory and source/DB mapping; runtime does not require that workbook or database access.

Public documentation supports the business name/type and address/purpose UI concepts, not every native CSV field. [Oracle's 26D task documentation](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/create-legal-jurisdictions-addresses-and-authorities.html) was accessible on 2026-12-11; the equivalent 27A topic was not accessible. The later live build is qualified by captured native metadata and experiments, not assumed identical to published documentation or indexed source.

Contacts and communications, address time zone, category removal, multi-address primary lifecycle, inactivation/deletion and explicit clears other than Mailstop are outside this initial executable input scope. Universal country-specific geography prevalidation remains unestablished; native FSM owns it. Creation-only runtime qualification on 2026-12-11 passed eight separate-session cases: five successful creation cases (Reporting, Collecting, Both with address/category/Legal purpose, proposed public number and a two-authority batch) and three expected pre-import rejections (invalid category, invalid country and an existing-number collision). Positive cases verified intended rows and preservation of existing setup. Rename alias reconciliation is supported by recorded before/after import evidence and offline verification; it is not included in those eight creation cases.
