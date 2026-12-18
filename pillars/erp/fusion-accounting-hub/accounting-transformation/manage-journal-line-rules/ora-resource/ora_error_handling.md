# Journal Line Rule Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Incomplete registry or named TBD resolver | Return authoring blockers and exact missing contract. Do not delete nodes, silently substitute a source-table query, or request load approval |
| XLA_COMMON_DUP_CODE or XLA_COMMON_DUP_NAME | Reconcile the complete scoped existing identity and batch; explicit create never silently becomes PATCH |
| XLA_JLT_NT_SIDE_CODE_INVALID, XLA_JLT_ACCTCLASS_INVALID or XLA_JLT_ROUNDINGCLASS_INVALID | Check exact lookup type/code and target enablement rather than guessing a display label |
| XLA_JLT_ERR3 / XLA_JLT_ERR4 / XLA_JLT_ERR5 / XLA_JLT_ERR6 | Recheck prior-entry business class, gain/loss/business-flow combination, side/balance combination and exact class capability respectively |
| XLA_AB_MPA_CLASS_MISSING or XLA_AB_MPA_SIDE_INVALID | Correct MPA class and side/mode compatibility without silently disabling the user's requested option |
| XLA_AB_JLR_UPD_SIDE_DR_CR or XLA_AB_JLR_UPD_SIDE_DISALLOW | Only existing C/D sides can switch between C and D; other side changes are unsupported |
| XLA_AB_LINE_TYPE_IN_USE or XLA_JLR_NO_DELETE | Report JLR REST usage/protection rejection and stop. Do not turn unavailable JERS REST into a prerequisite retry loop. No automatic unlink, disable, ownership conversion or cascade cleanup |
| XLA_JLT_ENABLEDFLAG_ERR1 or XLA_JLT_ENABLEDFLAG_ERR2 | Enabled JLR needs enabled event class; disabling is blocked by any usage, not only active JERS |
| XLA_JLT_ATTR_SOURCE_NOMAPPED / XLA_JLT_ATTR_SOURCE_INVALID | Recheck exact event-class attribute tuple or JLT_ONLY membership. Do not substitute upstream assignment creation or a guessed source type |
| XLA_JLT_ATTR_NOT_UNIQUE | Retrieve complete generated child set; no child insertion retry |
| Formula display name unresolved | Use resolve_jlr_assignment_source with the dedicated JLR attribute finder. An ordinary-source no-match is not formula absence and an upstream code-only tuple is not display-name proof. Missing/ambiguous/conflicting required name evidence blocks preview; no code-from-spelling or generic finder substitution |
| Formula definition inspection unavailable | Report the supplemental metadata limitation. A complete eligible JLR source-finder tuple remains sufficient; do not add a mandatory accountingFormulas lookup or claim its diagnostic succeeded. A verified definition/source identity conflict still blocks |
| XLA_AB_CONDITION_FAIL | Preserve exact failed expression and sanitized error. Recheck token roles: source display names are double-quoted, logical connectors are quoted, and ordinary values such as Fee and Charge are unquoted. Resolve the operand/parser issue; never retry blank/unconditional |
| XLA_AB_COND_MAX_LIMIT_ERROR | Shared Conditions validation allows at most 200 predicates. Do not split into separate writes or silently remove predicates |
| PRIOR_ENTRY protected child PATCH | Reject the six protected attribute codes through design enforcement before preview; explain the prior-entry inherited-source restriction. Do not propose changing only SourceOriginCode or toggling the parent method as a bypass |
| Omitted BalanceType cannot survive loader conversion | Report the specific registered mandatory/null/omission mapping gap. Do not claim REST requires user-supplied BalanceType or manufacture A/E |
| Backend requires an omitted BalanceType | Source defaulting is not live POST proof; target describe marks inputRequired=true. Stop with the actual rejection and ask for a supported explicit value or registration correction. No automatic retry with A/E |
| Empty or unpublished lookup-code catalog | Use the declared packaged resolver for a known label, including MPA class; otherwise an explicit technical code may proceed under the approved policy. Disclose seed_mapped versus caller_supplied_code and backend-enforced target validity/enablement. Unknown/custom labels still need clarification; known disabled/expired/conflicting evidence is not waived |
| Offset insert or explicit Budget selection | Report the exact unsupported choice under the current skill policy. Do not silently omit the row, substitute another side/balance, or use backend-validation deferral to bypass the restriction |
| Packaged mapping failure | Missing/corrupt catalog, ambiguous meaning or code/label conflict blocks that resolution. Do not access internal source code, derive a code from spelling or treat auth/transport failure as empty-catalog permission |
| Unexposed mode/source/Conditions eligibility | Nonblocking only under the named approved resolver policy with complete technical inputs and successful available checks. Record the deferred check and honor any backend rejection; do not label it validated |
| Existing G side with null SwitchSideFlag | Live state conflicts with the task's gain/loss restriction. Preserve null and report the discrepancy; stop affected mutations for explicit resolution, not automatic correction or an assumed valid default |
| JERS REST unavailable | Nonblocking precheck limitation by developer policy; record backend-enforced usage/locks. Never claim the rule is unused/unlocked. Actual JLR rejection remains a failure |
| 400 on GET/filter/finder | Retain safe endpoint/predicate/error evidence. Use AND within a resource q predicate, correctly encoded; do not use semicolons as conjunctions. Follow published finder binds. A fully paged supported fallback must preserve exact criteria. Not zero rows |
| Source canonical item GET returns 404 | Not proof of absence: item navigation may differ from collection visibility. Use the supported exact collection query or findBySource with expand=EventSources; require complete matching source and nested membership pages. No source-write workaround |
| 401/403 | Core auth/authz policy only; no repeated sign-in loop, credentials in chat or interpretation as absence |
| Contract/loader disagreement | Stop before preview. REST exposure does not establish writable fields, registered loader action or child support |
| Partial/failed/uncertain mutation | Return full core diagnostics, retain authorized reconciliation state and stop; no automatic retry, compensation or cleanup |
| Accepted load initiation | Return core's complete Data Load In Progress report immediately; no status polling or semantic GET in that request |
| Later receipt mismatch | Obtain status for exact accepted artifact/environment/BO/operation before semantic verification |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing business intent or proven field/final-state mismatch | Ask for only the necessary correction |
| Ambiguous identity | More than one exact scoped candidate | Ask for distinguishing name/code/context |
| Technical lookup gap | Required identity, technical selector/classification, action or mapping missing; failed supported read or contradictory evidence | Resolve before preview. A supported seed-mapped label is not missing a code; unknown/custom labels still need clarification. Named approved capability/advanced-eligibility/code-validity deferrals remain distinct |
| Backend-enforced check | Unavailable evidence covered by the explicit JERS, mode, advanced source/Conditions or seed-mapped/supplied-code policy | Disclose exact check, reason and available evidence; proceed through ordinary core validation/preview gates, never claim it passed |
| Unsupported target contract | Missing REST operation, Data Loader registration/child route or required field | Confirm deployment/registration with owner; do not bypass core |
| Auth/authz | Authentication or privilege rejection | Follow bounded core authentication flow; redact secrets |
| Transport/environment | Failed/incomplete read | Report incomplete evidence; no absence/uniqueness claim |
| Fusion API or process failed | Rejected/failed/partial load | Core diagnostic report and safe reconciliation step |
| Artifact or approval blocker | Immutable bytes/context/envelope disagree | New preflight/Task Hook/approval cycle as required by core |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation handoff | Exact task code/name, current or terminal Rule ID, path/outcomes, sanitized facts, missing evidence, verified effects and one safe next action; validation is not execution approval |
| Read result | Scope, bounded versus complete evidence, meaningful fields and remaining continuation; no false UI/eligibility certification |
| Preview | Target, operation, exact semantic parent/child key, supplied/generated/preserved/deferred server values, sole-class provenance, Conditions clear versus omit, mode/source resets, generated-child effects and JERS impact. List every backend-enforced mode/source/Conditions/technical-code/JERS check with its reason, and unenumerated line-rule removal effects; core owns report formatting |
| Later verification | Matching terminal-success receipt, parent/children/Conditions comparison, preserved values and exact DELETE absence. Report loader completion separately from business verification and any unproved child-only JERS lifecycle behavior |
| Protected data | No token, OAuth URL/code, secret, raw sensitive response, opaque navigation, ETag or protected identifier in task-node records. Necessary core artifact state follows its own protected contract |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Authoring/sample request | No Fusion setup write or upload |
| Child POST/DELETE | No invented CRUD, nested create, direct REST workaround or upstream default change |
| Missing usage/mode evidence | No assumption that a rule is unused/unlocked or that identity implies eligibility. Apply only named approved backend-enforced policies; do not convert missing inputs, known incompatibility or auth/transport failure into a deferral |
| Inherited default marker | No PATCH EventClassDefaultFlag and no transfer of the Accounting Attributes first-source policy |
| Source/condition change | No fabricated source kind/origin/grammar and no loss of omitted existing values |
| Uncertain completion | No automatic replay or compensation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JLR.RETURN_VALIDATED | terminal | 60 | terminal | none | JLR.ENFORCE_DESIGN | continue | Return validated facts to caller only; not execution approval or completed Fusion mutation |
| JLR.HANDLE_ERROR | step | 70 | error_handler | reported->JLR.RETURN_ISSUES | none | stop | Classify failed applicable rule or lookup and retain safe resume context |
| JLR.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return issues without mutation readiness or success claim |
