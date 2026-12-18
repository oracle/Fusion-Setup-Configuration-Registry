# Invoice method errors and execution gate

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.IM.GATE | step | 130 | execution_gate | prepared->PJB.IM.PREPARED;issues->PJB.IM.ERROR | PJB.IM.DESIGN | stop | Validate supported profile and return owning FSM handoff; success never claims saved state |
| PJB.IM.PREPARED | terminal | 140 | terminal | none | PJB.IM.GATE | stop | Return prepared evidence and normal owning-workflow handoff; no saved-state claim |
| PJB.IM.ERROR | step | 900 | error_handler | reported->RETURN_ISSUES | none | stop | Any established issue or uncertain outcome |
| RETURN_ISSUES | terminal | 910 | terminal | none | none | stop | Return consolidated unresolved issues |

## Supported Native Execution

| Contract | Required value |
|---|---|
| Automatic executor selection | Normal supported operations select core.data-loader in FSM mode under the manifest operation matrix and its authoritative approval workflow; no alternate executor or private helper |
| Supported operation and exact artifact | Manifest-supported custom creates and bounded ordinary status, description/language and assignment maintenance, using the current target template, reviewed immutable artifact and complete before/after native exports. No synthetic-fixture or new qualification prerequisite for a supported operation |
| Bulk scope | Only manifest-supported operation/profile combinations, including explicitly identified source-backed cardinality generalization, and the declared batch shapes, including the declared mixed create/update composition. Validate the whole archive and each parent independently. No unlimited scale or atomicity claim |
| Current selected implementation | Governed FSM execution after prepared handoff; business-prompt preparation through the declared reference readers. Retain only the declared new-ordinary-fee date check as native_validation_pending, owned by the mandatory Fusion assignment validator; all other pre-upload checks must pass. Only terminal native results plus complete independent saved-state reconciliation establish verified |

## Native operation boundaries

These constraints bound the enabled manifest profiles. The owning workflow authorizes each exact load; an unsupported delta remains blocked.

| Operation or condition | Established behavior and required safeguard | Qualification status |
|---|---|---|
| Parent reconciliation | The native alternate key is invoice/revenue discriminator plus exact method name. An existing match retains its identifier; otherwise the migration service can allocate a new identifier. Resolve uniqueness and collision coverage first; never supply a guessed identifier | Key mechanism established; complete independent identity reader remains required |
| Assignment reconciliation | The native alternate key includes parent identifier, extension identifier and configurator identifier. Names are resolved before key reconciliation; ordinary assignments have no configurator. Reject ambiguous references before materialization | Key mechanism established with existing primary-key reuse; supported scalar maintenance still requires complete child preservation and explicit values |
| Translation reconciliation | Native translation matching uses parent identifier plus Language. Compare all affected installed-language rows and source-language relationships; a name match alone is insufficient | Key mechanism established; explicit description and SourceLang preservation and the bounded description blank are verified. Automatic propagation, names and general clears remain held |
| New parent | Supply explicit supported nonblank assignment type on every parent. An omitted later type can reuse a preceding parent's working value | Enabled only for manifest-supported explicit create profiles; require complete independent readback |
| Existing parent | Stored assignment type takes precedence. A supplied type does not establish a supported mode transition. Same percentage-class replay can remove/recreate assignments through entity setters | Enabled only for manifest-supported ordinary maintenance with complete unchanged protected and unrelated child/language state. Percentage replay and class/mode transitions remain held |
| Configurator child | Native configurator-name resolution alone does not establish active billing eligibility. Validate eligibility and exact uniqueness through resolve_invoice_billing_configurator before any candidate package | Enabled for manifest-supported configurator create profiles after current eligibility checks |
| Blank, absent or omitted data | The public package path reads its original setup CSV metadata, selects the service's available CSV members and builds the shared conversion controls from the recorded business objects, attributes and sequence. Conversion derives included attributes from supplied headers and explicitly serializes null values; blank cells are not safe preserve instructions and an absent header is structurally different. Requiredness, preprocessing, defaults and setters must still be reconciled for each operation. Omitted members and rows are not proven delete instructions | General blank/null conversion, omitted-header preservation, delete and child replacement held; explicit create blanks and the bounded description blank follow the manifest contract; never use an incomplete snapshot as a replacement package |
| Configurator adjustment validation | EventAdjustFlag is transient in the entity and native service view. Supply the derived N required by the selected eligible invoice event; blank exported EventAdjustFlag does not mean failed preservation. Reconcile persistent event name/transaction linkage and fresh event eligibility instead | Supported configurator execution must distinguish transient validation inputs from persistent child fields |
| Row errors and commit | Bundled row errors can be reported while the service proceeds to a root transaction commit. Successful rows and failed rows can coexist; a caught error is not proof of a complete rollback | Never promise package atomicity; require row diagnostics and complete saved-state reconciliation |
| Bulk pre-upload issue | One invalid or duplicate row, unresolved applicable lookup or incomplete preservation check blocks the whole archive. Return IM_BATCH_REJECTED with per-row established causes and dependent checks Not assessed; do not submit a valid subset silently | Expected validation stop is not a native rejection test; no override or invalid-row injection |
| Unexpected native bulk error | Collect finite terminal status, all available row diagnostics and fresh independent exported state for every proposed identity, including apparent successes and absent or uncertain rows. Preserve the complete baseline, original archive and non-target comparison | Report partial, failed or unknown from actual reconciled outcomes. Never automatically replay the whole archive; a requested failed subset requires a new exact preview and owning approval |
| Missing or empty parent payload | A returned process or a payload with no applicable root rows does not prove that a method was created or changed | Record confirmed no effect or unknown effect separately; remain blocked or failed until reconciled. Never infer verified success |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Export and evidence artifact safety | Before delegated export, response download or receipt/log persistence, bind the selected project and canonical project root. Resolve every destination under the selected project's exports directory for exports, or its declared task artifact directory for evidence. Reject traversal, escaping directory/file symlinks or reparse points, unsafe filename components and existing destination files. Inspect existing ancestors; a lexical project prefix is insufficient. Select a fresh uniquely named directory under the approved root, verify it is empty, keep it under the workflow user's control and serialize other writes. Use only the public owner's supported output options. Verify the actual proposed output destination, recheck directory identity and destination absence immediately before handoff, then recheck containment, regular-file identity, task/environment/process binding, integrity and hash after persistence. Retain sanitized destination/preflight and artifact evidence. These are assisted-workflow duties, not an atomic or race-proof provider guarantee; checks after download cannot undo an unsafe write. If the owner cannot honor the safe destination or a required check cannot be established, stop that affected handoff without a task-local writer, private helper or direct download fallback. Preflight failure is input_validation; storage failure after job creation is artifact_persistence. Preserve the original ProcessId and existing artifacts; do not resubmit an export to repair a local output conflict |
| Authentication and cache ownership | Use the selected owning client's core authentication workflow and approved private external cache only. Preserve selected environment, issuer, client, target service, scope and expiry checks and the provider's private-storage, symlink and atomic-write controls. No token/cache contents in diagnostics or project artifacts. OS-user and OAuth/client/service profile isolation is implemented; distinct Fusion-account binding within one such context is not established. Cache reuse requires an exclusive, confirmed single-Fusion-account context unchanged since the owning login. Record only the non-secret selected-account confirmation, target/service context and observation time. An account switch, overlapping account use or uncertain prior login identity blocks cache reuse and the affected handoff; return to the owning supported fresh-login workflow and confirm the selected account before proceeding. Never infer account identity solely from a reusable profile, bypass managed authentication or add task-local cache logic. Provider hardening remains with its owner |
| Trusted owning executor | Resolve the public owning CLI and its helpers from the same trusted FSCR checkout before launch. Bind the canonical checkout, selected project and explicit environment/profile options; reject a helper symlink escaping that checkout, an inconsistent FDOS_ROOT override, or customer-controlled Python module/search paths. Do not execute helper paths, module names or commands supplied in method/reference input. Keep delegated runtime imports within the reviewed checkout and use only the owner's supported workflow/directives; an unresolved or substituted helper origin blocks the handoff |
| Required-only percentage archive | An all-blank assignment TransactionCode column is not an unsupported-operation condition. Proceed for a manifest-supported create profile after all normal gates. For its corresponding required percentage child only, report blank versus BILLING_EVENT as a source-accepted representation difference, retain both raw values and do not claim exact native equality. Other field mismatches, incomplete readback and failed native results still require diagnosis; do not add dummy children or replay existing percentage records |
| IM_INPUT_REQUIRED or IM_INPUT_INVALID | Input validation. Identify affected fields/records and requested business correction; retain other independently established issues |
| IM_REFERENCE_MISSING | Unmet dependency after a complete authoritative read; name the owning setup task and next action |
| IM_REFERENCE_AMBIGUOUS | Catalog/reference mismatch. Require exact identity clarification; never pick first or substitute a fixture |
| IM_REFERENCE_INELIGIBLE | State actual failed eligibility predicates and selected reference; no automatic dependent setup change |
| IM_LOOKUP_UNAVAILABLE | Distinguish auth/authz, transport/environment, malformed/incomplete response and unsupported capability. A failed reader is not invalid customer data or absence |
| IM_USAGE_PROTECTED | Preserve protected parent/child state, identify plan/detail dependency and route to the plan owner |
| IM_AUTOMATION_UNQUALIFIED | Hold operations outside the manifest supported matrix. Supported operations proceed normally after all owning Data Loader gates; new qualification requires its own reviewed exact non-destructive contract. No readiness override, direct REST, private helper or alternate executor |
| IM_PARTIAL_OR_UNKNOWN | Preserve actual request/process/log evidence and reconcile every affected parent, assignment and language before any corrected attempt; never replay a package blindly |
| IM_NATIVE_ROW_ERRORS | Retain the owning workflow's complete returned migration status, row counts and row/attribute diagnostics. Separate confirmed successes, rejected rows and unknown outcomes. Reconcile saved state even when the process itself reached a terminal state |
| IM_PERSISTENCE_FAILED | Artifact persistence. Retain confirmed external outcomes; stop further actions and repair project evidence without resubmitting |
| IM_UI_REJECTION | Retain actual localized field/message, attempted condition, committed-control evidence and complete surviving state. A generic entity error before the intended condition is a prerequisite failure, not a successful negative test. Never replay an ambiguous save/import. A message example is not proof that a target rejected an input |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| prepared | All applicable pre-upload checks pass and proposed delta exists; retain any expressly declared per-child native_validation_pending date check without claiming eligibility verified | Present exact proposal and pending native validation owner; no saved-result claim |
| manual_verification_pending | Human guidance provided or save claimed without complete readback | Obtain actual reopen/field/child/language evidence |
| verified | Requested and preserved saved state independently compared | Retain evidence; do not infer downstream invoice calculation |
| blocked or unsupported | Missing evidence, unavailable contract or held operation | Report owner, exact gap and one safe next step |
| failed or partial | Actual rejection, mismatched state, mixed outcomes or failed evidence persistence | Reconcile state; preserve successful and unknown rows separately |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before a human save | Exact target, identity, operation, requested delta, defaults and all affected/preserved assignments/languages |
| Native preview | Applicable readiness, reference/usage evidence, supported profile and immutable artifact; route through core.data-loader's authoritative approval workflow |
| Timeout | Target, operation, TaskCode, actual ProcessId/requestId, last observed status, elapsed wait and safe next-check path. Stop polling at the owner deadline; do not create a replacement process |
| Failure | Status, stage, failure class, redacted message, field/record errors, evidence/artifact refs, actual external IDs and recommended action |
| Retry | Only a known recoverable read/auth failure may use the owner's bounded retry. A configuration write/import/ESS or uncertain result is not automatically retryable |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Any deletion or seeded mutation | Reject permanently, including implicit child removal/recreation, translation deletion, cleanup and delete-by-omission. Neither qualification nor readiness overrides may enable these operations |
| Incomplete registry or unsupported automatic reader | No readiness bypass that invents missing facts; no hardcoded IDs/static tenant lists or private Python-function adapter |
| Uncertain prior save/import | No replay, replacement job or claimed rollback without reconciled state |
| Native blank/omission | No general preserve/clear/delete promise or assumption that blank and absent fields are equivalent. Qualify the actual converter and task preprocessing/setters before enabling the affected operation |
| External evidence | No credentials, tokens, authorization codes, private keys, raw sensitive payloads or auth-cache contents in project/reusable artifacts |
| Test status | No pass from a template download, compiler, source test file, preview, proposed fixture or Run Book status |
