# Transaction Account Definitions Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| FSM artifact evidence is missing or the final upload ZIP fails validation | Report input_validation with the missing evidence, digest mismatch or package discrepancy and stop before preview or approval. Reprepare or select the correct native ZIP in the active project and repeat Data Loader preflight and Task Hook validation |
| Invalid code, missing required tuple or duplicate input slot | Report exact definition/detail identity, field and failed shape requirement before submission |
| Missing/ambiguous application, COA, account type or rule | Return the owning resolver's precise gap; never choose the first match, copy source IDs or infer absence from failed evidence |
| Missing required runtime lookup evidence | Keep the exact unresolved-contract blocker visible; stop before reporting readiness. New custom TAD owner C is a confirmed rule, not a missing owner lookup; actual operation privileges remain enforced by core/FSM |
| Source eligibility mismatch | Report account type, rule/detail, operand role and exact canonical source tuple missing from its inventory. A matching source code under another application/type is not sufficient |
| Unsupported source value branch | Return unsupported_eligibility_contract for an unimplemented mapping-set, referenced-rule, formula or other value/dependency branch. Do not turn all-null direct-source fields into a pass or claim the ordinary-source verification covered that branch |
| Root describe succeeds but a data operation fails | Record the exact operation and response separately; do not generalize an older 401 or a current failed variant to all reads. Describe success does not prove collection access or write support |
| Application lookup variant fails | Preserve failed name/ID/PrimaryKey/item-GET outcomes. Use the proven exact short-name contract when a short name is available; reconcile supplied identifiers with its canonical row. A failed variant is not proof the application is absent or the whole LOV is unavailable |
| Compound q expression rejected | Report the exact predicate contract; verification rejected semicolon-combined predicates with 400/29140 and accepted and-combined predicates under framework 9. Do not drop scope terms to hide a conflict |
| Update of a seeded TAD or its owned rows requested | Report input_validation with the exact saved TAD identity and owner. Stop before preview or submission and preserve the header, assignments and translations |
| Locked definition or incompatible rule/ledger | Refuse the affected mutation and preserve saved state. Do not implicitly unlock the definition, substitute a rule or adjust the COA |
| FSM mapping failure | Retain actual object/row errors and verify saved application, COA and rule-application mappings. Do not infer correct remapping solely from successful submission or a terminal process status |
| FSM importer processing exception | Reconcile actual import result, row diagnostics and saved state. Do not claim task-wide atomicity or replay successful rows without runtime evidence |
| Partial parent/detail success | Read back exact parent and slots, preserve successful assignments, and identify only missing/failed work before any separately authorized retry |
| Existing-key update baseline or qualification is incomplete | Report the exact missing export, parent or slot, update-operation or preservation evidence as a scoped blocker before preview |
| Deletion of a TAD or any of its assignment rows requested | Report input_validation with the unsupported operation and affected scope. Stop before preview or load. Do not interpret an omitted row or blank rule tuple as deletion |
| Unverified REST write route or registration draft | These are not prerequisites for the selected FSM import. Do not install the draft, construct DAT/item-key controls or substitute direct REST writes; retain the FSM package contract |
| FSM task search omits offering/functional-area fields | Do not treat context-filtered empty results as proof the task is absent when an exact task-only search succeeds. Reconcile exact task code and support flags with separately validated catalog context; report the known authored-folder/catalog-context mismatch without silently relocating the skill |
| FSM artifact cannot be saved after process completion | Preserve process ID and original environment/task/mode binding. Validate a shorter safe filename in the original bound export directory and use the declared result-retrieval helper; do not submit another export to recover a download. Verification observed an overlong default Windows path fail and same-process shorter-filename recovery succeed |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required field/shape or scoped identifier conflict | Return exact correction needed before preparation |
| catalog_or_metadata_mismatch | Missing target authority, registration, field, finder or supported route | Resolve the exact contract gap; no automatic route substitution |
| auth_authz | Collection or lookup access denied | Return selected route's authentication/access diagnostic; denial is not record absence |
| fusion_api_or_process_failed | Actual mutation/import error reported by enclosing workflow | Preserve object/row details and reconcile saved state before a retry request |
| partial_result | Some parent/detail work saved and some failed | Retain successful identities and report remaining work explicitly |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Authoring readiness | Resource graph is incomplete while canonical runtime lookup/authority contracts remain unresolved; examples are not successful runtime evidence. Internal implementation files are not runtime prerequisites |
| Validation success | TAD.RETURN_READY means applicable task rules passed, not approval, submission, import success or accounting execution |
| Post-load verification by enclosing workflow | Reconcile exact header identity, DEFAULT context, intended COA, translations, assignment slots/rule tuples, row errors and saved status |
| Verified existing-key update | A controlled nonproduction FSM load updated Description and replaced one rule on its existing segment slot in the same package. Terminal success, exact saved parent/detail reads and a fresh native export verified the changed values and preservation of the other assignments and unrelated translation fields. This evidence covers that scoped update shape |
| Verified blank-to-populated COA update | A controlled native FSM load added an enabled COA to a saved custom generic TAD with no ledger assignments and five generic whole-account rules. Terminal success, exact REST readback and a fresh native export verified that the COA was the only business value that changed. Replacing or clearing a populated COA and changing a ledger-assigned TAD were outside the observed shape |
| Pending rehearsal | Other fields and slot-key changes still require their own task-specific evidence. A template export alone does not qualify an operation |
| Template export completion | Verify actual ZIP integrity, task/mode identity, header/translation/detail CSVs and package metadata; retain separate process-result signals. A valid template is not a populated import result |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Partial or uncertain mutation result | Do not replay successful rows or automatically resubmit; reconcile exact saved state before separately authorized missing/failed work |
| Validation/resource authoring | Resource edits do not authorize authentication, Fusion writes or registration changes. Use the selected runtime workflow for any separately authorized operation; do not require a development source tree to use the task |
| Draft routing information | Do not infer deployed REST Data Loader support from a registration JSON or silently replace the enclosing task's FSM mode |
| Runtime target values | Do not hardcode development-pod application/COA IDs, saved definition names or process IDs into reusable task resources; resolve target identities for each run |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAD.RETURN_READY | terminal | 60 | terminal | none | TAD.ENFORCE_DESIGN | stop | All applicable validation checks passed; return accumulated rule results without requiring later load approval or completion |
| TAD.HANDLE_ISSUES | step | 70 | error_handler | reported->TAD.RETURN_ISSUES | none | stop | A reached validation node reports invalid, unresolved or blocked evidence; disclose exact owning rule/resolver and safe next action |
| TAD.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking validation issues and preserved evidence; never claim readiness or attempt a write |
