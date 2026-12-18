# Accounting Attributes Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Supplemental formula-definition lookup is skipped, unavailable, empty, ambiguous or incomplete | Do not block an independently complete and eligible task-specific source-finder result solely for missing catalog metadata. Retain the lookup limitation and actual failure class when applicable; do not mark requested diagnostics successful. If required source identity, datatype or eligibility remains unproved, block that assignment under its resolver contract |
| Verified formula definition disagrees with the selected source tuple or supplied identifiers | Block selection and report the conflicting fields as catalog mismatch or input validation, as applicable. Do not ignore a confirmed conflict, overwrite the finder tuple or broaden the search |
| Completed conditional review finds no suitable source | Skip only that conditional assignment and retain technical/business exclusion reasons. Do not ask for a source or permission to skip, create a source, or search 602. This does not certify all required accounting setup |
| Multiple suitable sources remain during automatic conditional selection | Record skipped_ambiguous, generate no assignment for that scope, and continue without asking any source-selection question. This applies only to the skill's automatic choice, never to an explicitly requested mapping |
| Executable evidence validation fails | Return the precise policy/event scope or captured-row mismatch; preserve completed reviews. Correct evidence; if prepared archive values must change, cancel and validate a fresh session before approval; no manually fabricated passed receipt or waiver of the evidence contract |
| Missing automatic mapping outcome or captured-row reconciliation | Report the exact event class and policy attribute with missing/conflicting evidence. Stop before preview or Task Hook success; complete all scope outcomes, then cancel and validate a fresh preflight and Task Hook validation when source rows must change. Do not call missing work optional or ask whether to include required automatic policy rows |
| Conditional candidate set includes 602 or another source application | Reject the contaminated candidate set and repeat only the declared owning-application discovery before regeneration. Do not broaden conditional discovery because an explicit 602 mapping was resolved successfully |
| Explicit or ordered-fallback application-source identity/type conflict | Distinguish zero/many exact matches in 602 from an explicit non-Y type or conflicting namespace. Report the actual issue; do not reclassify as an ordinary source, query another namespace silently, or request SourceTypeCode merely because REST hides it |
| Ordinary source type omitted or conflicting | After resolve_assignment_source establishes an exact ordinary-source identity outside 602, derive S without asking. Reject an explicit conflicting type; checks.kind=true cannot override the derivation. Missing hidden SourceTypeCode alone is not a Technical lookup gap |
| Automatic mapping cannot resolve a required fixed source or its eligibility | Identify the missing source or event membership and the owning Manage Sources workflow as the next action. Stop before preview; do not choose another source or invoke source creation automatically |
| Conditional mapping has no eligible sources | Retain the complete zero-eligible receipt and skip that automatic row. Do not ask for a source merely to satisfy this optional policy; do not claim the entire accounting setup is complete |
| Explicit user mapping fails validation | Report that mapping's actual blocker. Do not replace it with the fixed default or an eligible candidate, even if the automatic alternative would pass |
| XLA_AAA_INVALID_APP_ECC | Recheck the event class within the exact owning application |
| XLA_AAA_ASSIGNMENT_EXISTS | Retrieve the full six-field existing assignment; report duplicate/no-op or the requested conflict without changing create to update |
| XLA_AB_DUP_EC_ACCT_ATTR | Inspect all defaults for the owning application/event class/attribute; do not automatically unset another default |
| Additional source for an assigned EVT_CLASS_ONLY attribute | Explain the existing single-source assignment. Exact equivalent input is a no-op; a requested source update uses paired replacement, not a second coexisting Y or fallback N |
| Omitted event class cannot resolve uniquely | With multiple classes, show canonical choices and ask which to use; with zero or incomplete/failed scope, report the lookup gap. Do not select the first class or narrow by source to manufacture uniqueness |
| Default derivation evidence is incomplete or changed | Stop before preview; obtain complete attribute-sibling evidence or cancel and revalidate corrected source data in a fresh preflight and Task Hook validation. Never infer no default from a missing flag or partial response, and never silently update the existing rows |
| XLA_AAA_DEFAULT_NO_UPDATE or XLA_AAA_INVALID_ASSIGN_LEVEL | Explain the EVT_CLASS_ONLY default restriction and preserve the current assignment |
| XLA_AAA_INVALID_ACCTATTRCODE | Explain the standard-application/attribute extensibility restriction; do not convert ownership or bypass application restrictions |
| XLA_AB_FRM_LN_FRM_IN_HDR_RULE | Stop and report the actual server rejection; do not retry the write. For ordinary attributes correct the level mismatch. For EXCHANGE_GAIN_CCID, EXCHANGE_LOSS_CCID or PASSTHRU_OFFSET_CCID, retain the scoped eligibility receipt and report a target-contract disagreement with the declared H/L exception; do not reinterpret a server error as success |
| XLA_AAA_OVERRIDE_XCC_STS | Verify both required budgetary-control assignments before another approved attempt |
| XLA_INVALID_SOURCE_ACCTG_DATE | Use the accounting-date source restriction; do not substitute a different source silently |
| XLA_ACCR_REV_NO_DEFAULT_VAL | Accrual reversal accounting date cannot have a default source assignment |
| UI-only source/delete protection lacks REST evidence | Apply the operation-specific design rule: paired source replacement skips downstream dependency prevalidation and absent hidden UI-only delete protection; standalone delete remains blocked. Never claim universal REST protection |
| Data Loader metadata or generated keys differ | Stop before preview; use the current registration and disclose Unsupported target contract or Technical lookup gap |
| HTTP 400 on a lookup predicate | Retain the sanitized failing resource, predicate and server error; inspect current queryability/finder metadata. A non-queryable exposed field may be matched exactly within a fully paged supported scope. Do not repeat the same invalid query, drop the criterion, or report zero matches |
| Prepared archive data differs from validated rows | Block preview and submission; cancel the pending preflight, correct source data/mappings and validate a fresh core preflight and Task Hook validation. No manually edited approval envelope |
| Replacement DELETE succeeds but POST fails or is not initiated | Record partial replacement and completed stage. Report that the old assignment was removed and the replacement is not yet created; retain core diagnostics and safe continuation context. Do not claim rollback/success or replay either action automatically |
| Accepted load | Return the core Data Loader report immediately; acceptance is not completed import or verified setup |
| Later success receipt does not match this load | Report the receipt/context mismatch; obtain status for the exact accepted artifact, target, BO and operation before semantic verification |
| Failed/partial/uncertain write | Preserve the core diagnostic and affected rows; stop. No automatic replay, cleanup, replacement, or unrelated dependency writes |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing business input, conflicting values, invalid type/shape, or a proven design mismatch | Request only the specific correction |
| Ambiguous identity | Multiple exact candidates in the selected namespace | Ask for distinguishing business context |
| Technical lookup gap | Required runtime key, source kind, eligibility, or protected deletion evidence is unavailable | Identify the missing supported contract; keep any independent read result available |
| Unsupported target contract | Resource, operation, finder, Data Loader registration, or mandatory field is absent on target | Confirm target deployment/registration through the owning workflow; do not invent another route |
| Catalog mismatch | Task identity/hierarchy disagrees with the effective catalog | Correct generated metadata before runtime use |
| Auth/authz | Authentication or privilege failure | Core authentication may refresh once if its workflow permits; stop on the second failure and never disclose credentials |
| Transport/environment | Timeout or unavailable target during read | Report incomplete evidence; a failed read is not zero matches. Retry only under the bounded core read policy |
| Fusion API or process failed | Fusion rejects the request or loader processing fails/partially succeeds | Return complete core diagnostics and correction path; no automatic mutation retry |
| Process timeout | A later explicit status check remains unresolved beyond core polling limits | Report Request ID, target, last status, elapsed wait, and later status-check path |
| Artifact persistence | Required source/archive/preflight/preview/approval or sample/status artifact cannot be retained or verified safely | Report artifact_persistence, stop dependent work and preserve known receipts. Use only core-authorized project storage and original core-generated envelopes. Missing or changed approval-bound artifacts require fresh preflight, Task Hook validation and approval |
| Approval blocker | Data Loader requires approval or the approved session context no longer matches | Use its prescribed approval/integrity flow once; do not duplicate it |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Automatic mappings in mutation preparation | Include generated rows in the same normal semantic preview and prepared archive data as explicit rows, with source-selection provenance and zero-candidate outcomes in the validation evidence. No separate routine inclusion question. Automatic source selection does not mean DefaultFlag Y; preserve the existing flag rules and one core approval flow |
| Read result | Requested scope, bounded versus complete result, natural keys, meaningful returned fields, and unavailable applicability metadata |
| Validation result | Task code/name, current/terminal node, completed path, sanitized proven facts, missing evidence, verified side effects, and one safe next action |
| Before mutation preview | Exact target, requested operation, full semantic assignment key and values, explicit or sole-class event selection with cardinality evidence, generated DefaultFlag and its per-group count/selection receipt, conflicting/default sibling impact, target metadata evidence, and downstream lifecycle impact; Data Loader owns final report formatting |
| Semantic verification | Require terminal success for the exact accepted artifact, target, BO and operation, then compare all reviewed keys/values and preserved PATCH source/owner/origin against exact REST state. DELETE needs complete-scope absence. Flag hidden/unreturned fields as partially verified; a successful process alone is insufficient |
| Protected information | Exclude tokens, authorization material, customer-sensitive payloads, protected IDs, ETags, and opaque navigation from task-node records. Let authorized core artifact/report contracts govern their own necessary execution state |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| No live registration | No claim that source REST registration proves Data Loader registration |
| Source replacement | No business-identity PATCH under task policy; normalize requested source update to the scoped paired DELETE/POST workflow, never an unrequested replacement. Do not describe all source-tuple fields as REST insert-only |
| Hidden protection | No assertion that REST necessarily repeats UI-only deletion checks |
| CCID attribute source eligibility unproved | Use resolve_attribute_ccid_source. A successful exact scoped match is sufficient special-source proof; missing hidden flags or the source's display name cannot independently block or establish it. Complete zero means no eligible match in that context; failed/partial reads are technical lookup failures. Do not reject H/L cross-level assignment for the three declared CCID attributes or ask for SQL/sample CCID proof |
| Unsupported derived/system source or unverified formula selection | No fabricated identity, origin, source type or level. Explicit and omitted-category formula selections require resolve_attribute_formula evidence; ordinary/602 resolution cannot prove formula identity |
| Formula finder returns zero/multiple matches or incomplete evidence | For explicit Formula selection, block preview until one eligible tuple is resolved. For ordered name-only resolution, complete zero eligible same-application formulas permits the 602 stage; multiple eligible formulas require clarification within that stage. Do not run or require a formula lookup when an earlier source stage already selected a unique eligible match. Failed/partial reads or unresolved required evidence block fallback. Never select the first candidate or fill origin C/S |
| Formula finder request fails | Classify the actual failure as auth/authz, transport/environment or Fusion API; retain redacted status and finder-context diagnostics and follow the shared bounded read-only retry policy. Do not substitute accountingSetupSources or retry source-replacement writes |
| Write error or uncertainty | No automatic POST/PATCH/DELETE replay or compensation |
| Authoring or sample-only request | No Fusion setup mutation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AA.RETURN_VALIDATED | terminal | 60 | terminal | none | AA.ENFORCE_DESIGN | continue | Return task-validation success to the caller; not import success, execution approval, or a Fusion write |
| AA.HANDLE_ERROR | step | 70 | error_handler | reported->AA.RETURN_ISSUES | none | stop | Classify and disclose the failed applicable rule or lookup without retrying a mutation |
| AA.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking issues and safe resume context; no mutation readiness claim |
