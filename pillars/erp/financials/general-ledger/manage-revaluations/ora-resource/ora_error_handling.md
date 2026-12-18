# Manage Revaluations Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| GL-780910 | UI rejected a create using an existing revaluation name in the selected chart. Preserve the chart/name business key and require an explicit update decision; do not treat this rejection as a successful create. |
| Source/template failed | Stop before payload construction. Preserve the existing export process reference and obtain ProcessLog through the shared export workflow. A metadata-only ZIP with COMPLETED_ERRORS is a failed template, not an empty successful template. Do not automatically replay the export or switch to a populated definition as a data source. |
| Template command or save failure | Distinguish a local argument/path error from the native export outcome. If a ProcessId was returned before a download/save failure, recover that same process through the owning result helper; do not resubmit the export. Use its supported flags and explicit project paths as described in SKILL.md. If ProcessLog reports Failure in SDOSerializer.deserialize, retain it as a native process_failed diagnostic, not an input-field validation or an instruction-only defect. Never select the failed candidate as a baseline. |
| Template reuse rejected | Retain the selected baseline reference and exact failed lifecycle, provenance or integrity check. Stop before constructing a new preview; acquire a fresh template-only export when required by ora_input_validation.md through the owning export workflow. Do not silently select another old package or edit metadata identifiers. Replacing the baseline invalidates any prepared payload approval and requires the normal new Data Loader lifecycle. |
| Server initialization failure | A process log reporting null HelperContext in a definition import or independent export is a service failure, not a validated payload-field error. Preserve process evidence together with the selected baseline reference and metadata checksum; do not infer a field correction or replay a write. Reconcile actual state before a separately approved corrected attempt. Any selected template replacement follows Template lifecycle and a new immutable validation/approval lifecycle; a fresh export alone is not proof that the service is repaired. |
| Required SecurityFlag | Blank was rejected by the import entity even though it is absent from the visible form. Verify the target-compatible UI-equivalent definition-security choice and apply only that approved field change, and reconcile current identities before a new immutable validation/approval lifecycle. Never invent an access assignment as a fix. |
| BOSS read incomplete or stale | Preserve the shared client diagnostic and return inconclusive; HTTP 200 alone, a failed filter or incomplete pages do not establish absence. Select full task-data export only through the declared fallback contract when REST cannot provide complete required evidence and the owning export prerequisites pass. Otherwise stop the dependent check. Do not replay an uncertain write. |
| BOSS definition GET returns 403 | Preserve the denial and use the declared authorized full-data export fallback in ora_reference_lookups.md. A successful full-data export with all expected CSV headers and zero business rows establishes an empty create comparison scope. Failed/error export status blocks import even when CSVs contain headers. |
| Staged request incomplete | Follow the supported explicit parent-only contract in input/design resources when that is the requested scope; report a saved parent and pending ranges only after verification. Otherwise retain incomplete inputs as a project draft and list missing requirements before approval. Never invent a broad condition or claim an unsaved draft exists in Fusion. On continuation, resolve draft versus exact saved identity before choosing create or update. |
| Basic LOV input unresolved | Use Guided LOV choices for missing/uncertain inputs and scoped no-match recovery. Retain the original input and classify API failures as unresolved; require explicit selection and exact revalidation. No full-data export is allowed for choices, and account combinations remain user-provided. |
| Missing reference or incomplete duplicate evidence | Report the exact unresolved business reference and safe next action. Never dispatch a separate ledger, account-combination, rate, source, period or permission creation flow implicitly. Complete supplied gain/loss segment arrays remain in the approved Revaluation FSM import for native validation and supported dynamic insertion; a missing existing account does not authorize a separate account-create skill. |
| Conversion-type lookup failure | Retain the exact query, headers and shared-client failure. A failed q filter, projected request or item URL is inconclusive; it does not establish that the rate type is unavailable. Select resolve_conversion_type by input kind: the documented PrimaryKey finder for explicit User mode or an explicit code, and the declared unprojected display-name query for daily name-only input. These are distinct declared reads, not replay of a failed variant. Require a complete successful exact match before resolving the reference; no guessed code or omitted validation. Preserve every failed diagnostic and the successful resolution separately; do not claim query shape is the proven cause of a server failure or that another shape guarantees recovery. |
| Currency lookup server error | Retain the exact query, headers and response diagnostic, including malformed JSON, and block affected specific-currency inputs until complete current evidence exists. A previous success or partial error payload does not establish validity. The declared resolve_specific_currency route uses the documented PrimaryKey finder without q or fields; it is a distinct supported read, not replay of a failed q/projection request or a guaranteed service repair. Do not automatically retry HTTP 500, treat an unparsable body as records, infer missing/inactive currency, substitute another code or broaden scope to All. A successful finder still must pass exact-code, completeness, enabled and active-date checks. Independent cases not requiring that currency may proceed through their own complete validation and approval. |
| Identical existing definition | Compare parent options and the complete child multiset after normalizing only documented technical representations. Report an idempotent no-op; do not submit another import. |
| Existing identity differs | Show the field-level differences and require an explicit update decision. Preserve unrelated current children and fields; destructive child removal and rename are outside the verified create contract. |
| Local Unicode output failure | A console/preview UnicodeEncodeError before upload is a local encoding failure, not invalid business text. Preserve the UTF-8 archive, invoke the owning core CLI with UTF-8 enabled, and rebuild a failed preview through Task Hook. Never transliterate approved names or bypass a missing envelope. |
| Authentication failure | Delegate the permitted cached-token read refresh and attempt bound to core authentication. Never infer a specific missing role from HTTP 403 alone; an authorization failure requires privilege review rather than repeated token refresh. No token, cookie or credential content in diagnostics. |
| Import accepted | Retain server process/request references and report accepted or in progress. Acceptance is not record verification. Use a separate requested status check through core.data-loader; review actual ProcessLog before assigning a terminal import outcome. |
| Errors or partial success | Preserve successful parents/children and every actionable error with its business key. Use the declared current-state resolvers, obtain a complete comparison source for uncovered fields, and prepare only a reviewed correction. Never replay the entire batch automatically or delete successful rows as rollback. |
| Timeout or unknown write outcome | Report environment, task, process/request reference, last status and elapsed bound. Stop polling at the declared timeout; use the owning shared/core status command when the user asks to check again. Reconcile before retry. |
| Post-import mismatch | Do not report success. Compare parent and every child through the declared read contracts with explicit field coverage. Obtain a complete alternate source for unexposed fields; count-only or identity-only reads do not establish full success. Import success with missing or changed children is a verification failure. |
| GL-781478 | UI rejected negative roll-forward days for a daily conversion type. Correct the number; User disables this control and its saved UI export carries 0. Do not carry daily-mode days into User mode. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid user field or CSV shape | Correct input before preview |
| catalog_or_metadata_mismatch | Wrong task/schema/unsupported contract | Resolve metadata and rebuild |
| auth_expired_or_invalid | Authentication evidence fails | Use core authentication |
| authorization_or_privilege | Access is denied | Preserve the actual diagnostic and confirm required privileges |
| transport_or_environment | Network/response not available | Record bounded read failure |
| fusion_api_error | Server reports a business error | Inspect ProcessLog and exact affected keys |
| process_timeout | Polling bound exhausted | Stop and preserve last status |
| process_failed | Terminal import/export errors | Reconcile partial state |
| artifact_persistence | Evidence or immutable file cannot be saved | Stop before side effects |
| approval_blocker | Required core approval/envelope missing | Complete the owning core workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preflight | Friendly task, target, intended record counts and missing business choices; retain technical digests internally. |
| Ready terminal | READY means task-rule preflight passed. It is not approval, a submitted job or imported-record success. |
| Verification | Actual process-log outcome and independent parent/child comparison; distinguish untested combinations from verified behavior. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RV.GATE | step | 60 | execution_gate | success->RV.READY;failure->RV.RETURN_ISSUES | RV.DESIGN | stop | Always; apply only the source rows whose conditions hold |
| RV.READY | terminal | 70 | terminal | none | RV.GATE | stop | Always; apply only the source rows whose conditions hold |
| RV.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create Revaluation form and a saved synthetic definition re-opened in Manage Revaluations; required-field rejection, negative roll-forward error GL-781478, blank-currency display and account-filter selection were observed. Export evidence: compatible blank template plus before/after FSM package; parent/child paths and serialized fields were inspected. These observations contain no reusable tenant values.

Oracle sources: [26D Revaluation Process](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/revaluation-process.html), [26D income statement basis](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-income-statement-accounts-are-revalued.html), [26D GL_REVALUATIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevaluations-10151.html), [26D GL_REVAL_ACCOUNT_RANGES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevalaccountranges-10143.html), [chart of accounts GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html), [account combinations GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountcombinationslov-get.html), [conversion types GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-currencyconversiontypeslov-get.html). Resolve the latest applicable documentation and actual target release at runtime; REST version 11.13.18.05 is not a quarterly release.

Public ADF GETs for chart and conversion type were live-verified. Account combinations returns dynamic segment attributes and a chart identifier. Public documentation, observed FSM behavior and the specific indexed source conclusions below support these rules. Definition-read coverage is owned by ora_reference_lookups.md. Hierarchy operators, other unverified rate modes, primary-currency revaluation, renames and destructive range edits need additional contract evidence before import.

See the [verified code and runtime evidence](ora_input_validation.md#evidence-and-boundaries) for the task contract and revision limits.
