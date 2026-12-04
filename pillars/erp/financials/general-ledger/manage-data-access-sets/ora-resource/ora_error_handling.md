# Manage Data Access Sets Execution Gates and Errors

Authoring source: the derived Manage Data Access Sets FSCR resource analysis workbook, FSCRDecision!A9:C16, ExportFiles!A7:E12 and TBDRegister!A6:E15. The workbook supplies authoring evidence; these canonical tables own runtime rules.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Requested operation | Operation validate returns the validation result through the enclosing workflow without importing. A verified no-op requires neither a new package nor a replay. The remaining mutation gates apply only when a create delta remains. |
| Before export | Exact environment/task, branch-selected source mode (implicit-only template or explicit populated), identity/privilege checks and project export destination. Use the shared exporter. |
| New-row selection | Record explicit-new or implicit_create_requested groups, excluded verified matches, known conflicts/uncertain prior imports and per-file counts. No global implicit-absence assertion is required. All verified-identical groups return NO_CHANGE without import. |
| Before loader validation | verify_new_das_rows_only must pass. Complete validated delta ZIP; active Run Book/task context; task catalog flags Y; environment-matched source export/evidence; business scope showing all ledgers, restrictions, privileges and optional default. No unresolved row errors. |
| Loader preview | Follow core.data-loader's exact immutable-artifact preview/approval protocol. It owns approval; do not add a second approval gate. Approvals already given in the active conversation remain subject to that protocol. |
| Runtime boundary | All lookups and verification use declared FSCR REST/FSM services. No task UI or database route, including delegated assistance. |
| Captured sources | Task Hook evaluates captured immutable CSV/ZIP values. A rule result cannot modify an already captured FSM ZIP. If values need correction, rebuild and restart validation and approval; never claim defaults changed bytes in memory. |
| Graph completion | DAS.READY means pre-import validation is ready or no change is needed, not that a remote import occurred. The enclosing SKILL workflow owns submission and verification. |
| Verification | Explicit uses saved/effective readback. Implicit uses verify_implicit_import_log and returns to the parent after terminal success with exact count and zero errors/warnings. Ledger linkage, effective access and user assignments remain separate outcomes. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing/invalid scope, privilege, restriction, date, duplicate or conflicting headers | Return source row and exact correction |
| catalog mismatch | Task flags, CSV headers/types/hierarchy, resolver or release contract differs | Stop before upload; refresh the catalog/template and requalify |
| auth/authz | Authentication fails or authorized identity cannot read/export/import | Use core auth policy; one eligible GET refresh only; never infer absence |
| transport/environment | Wrong host, network/TLS, malformed response or inconsistent environment evidence | Correct environment/transport; bounded reads only |
| Fusion API | Server rejects read, upload or execution request | Preserve returned status/message and affected stage; no speculative mutation retry |
| process timeout | Export/import/flattening has not reached a known terminal state within bound | Retain TaskCode, request/process ID, environment, last status, elapsed time and next-check command; stop resubmission |
| process failed | Terminal FSM/ESS error or unexplained warning | Retrieve ProcessLog, preserve partial success and errors; reconcile rows before a separately approved retry |
| artifact persistence | Export, package, manifest or diagnostics cannot be safely saved | Stop before the next side effect; recover the same accepted process, not a duplicate export |
| approval blocker | Required workflow selection, Run Book, current preview or loader approval is missing | Stop at that gate while independent authoring/research may continue |
| verification pending | Explicit effective assignments remain unresolved, or implicit creation is verified while later linkage is pending | Return the actual verified level. A successful implicit import-log result releases the parent to its ledger re-import; do not wait for that later step |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing read source | Do not invent a REST endpoint, use source code as current customer state or use task UI, browser inspection, SQL or database access. Report the exact missing FSCR fact/contract. Core OAuth is authentication only |
| Implicit definition imported | Do not re-export/re-import Primary Ledger here, fabricate ImplicitAccessSetId or claim complete effective access |
| Uncertain write | Do not replay POST/import/ESS or attempt a destructive rollback; inspect the same request first |
| Existing or unrelated rows in the proposed or captured ZIP | Do not submit the mixed package, copy existing WHO/lifecycle values, or append new children to an existing DAS through create. Regenerate from the preserved populated source export and restart validation and approval if already captured |
| Unsupported update/deletion | Do not copy StatusCode D, overwrite existing assignments or convert explicit to implicit |
| Sensitive evidence | No credentials, tokens or private keys in project/repository files. Keep environment-specific setup evidence untracked under the current project. |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Any blocked rule | Return MISSING, UNSUPPORTED or FAILED with exact task identity, current Rule ID, completed path, row issues, verified side effects and one safe next action |
| Multiple sets partially imported | Preserve each set's verified state, errors array and nonzero overall status; never claim batch atomicity |
| Incorrect CoA request shape | Use the qualified quoted StructureInstanceNumber q literal, limit=100, offset=0, onlyData=true and REST-Framework-Version=9. Preserve any HTTP 400; correct only to the declared request contract. Do not drop filters or classify the error as not found |
| Incorrect calendar request shape | Use the qualified quoted PeriodSetName q literal, limit=500, offset=0, onlyData=true and REST-Framework-Version=9. This target returned HTTP 400 with limit=100 and HTTP 200 with 500; do not generalize the CoA page size. Preserve failures and never interpret HTTP 400 as absence |
| Missing ledger completion field | Use resolve_boss_ledger through FSCR boss-rest_client.py and boss_scope. Never request CompleteFlag from ledgersLOV or ask for task UI/DB access |
| Empty secured lookup | Never call it global absence proof. For explicit creation, retain the existing-state evidence gate. For a fresh implicit request, continue the declared header-only creation workflow; do not invent a missing-unlinked-definition blocker. |
| Export artifact and process disagree | A readable ZIP or completed metadata alone cannot settle an unknown API terminal result. Follow the Task Export Receipts section in ora_reference_lookups.md to read the exact accepted result through the existing core REST client. Preserve both observations and reconcile the same process before using the ZIP. Do not create a replacement export or patch the framework. |
| Server exception without row validation detail | Classify a terminal HelperContext/SDO or other internal service exception as process failed, not as proof of invalid user data. Preserve ProcessLog, reconcile current parent/children, and request product-side diagnosis. A generic loader suggestion to correct data is not evidence of which field is wrong; do not broaden restrictions, omit a verified dependency or replay the import speculatively. |
| Release/source qualification | Current target schema and required runtime evidence control release-sensitive behavior. Indexed older source does not prove target parity; M, populated DFF, future-date and implicit-linkage paths retain their conditional verification requirements. |
| Polling | Default bound 300 seconds and interval 15 seconds unless selected core workflow specifies otherwise; wait in increments that allow progress reporting |
| Durable records | Store sanitized execution/verification records under project/{project_id}/state/runs and task artifacts; register outputs and append token usage |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DAS.EXECUTION_GATE | decision | 60 | execution_gate | ready->DAS.READY;blocked->DAS.RETURN_ISSUES | DAS.DESIGN | stop | Validate package readiness or verified no-op; loader owns the live approval boundary |
| DAS.READY | terminal | 80 | terminal | none | DAS.EXECUTION_GATE | stop | Pre-import validation is ready or existing configuration is a verified no-op |
| DAS.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Any reached blocking outcome |
