# Benefit Groups Design Enforcement

Name uniqueness is an advisory best practice. A failure does not block the load
after an explicit user decision and acceptance of the displayed warning.
Schema, current-record user-key validation, legal-employer verification, artifact
integrity, and Core Data Loader approval remain separate requirements. Edit
means Update. Check names on Create or when an edit explicitly changes
BenefitGroupName; skip unchanged-name edits, Delete, and Read/verify.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Restrict the request to the benefitGroups HDL business object |
| 2 | Schema | Validate the single benefitGroups section and its current live HDL attributes through core.data-loader |
| 2a | LegalEmployer reference | Record an exact-match result for each supplied LegalEmployer; a 403 is unverified_forbidden, not an invalid value |
| 2b | Name recommendation | Check uniqueness within submitted rows and through resolve_benefit_group_name; present any recommendation and record Apply, Keep as configured, or Skip |
| 2c | Revalidate and acknowledge | Apply only exact displayed selected values; revalidate changed values and refresh affected name evidence; accept any unacknowledged final warning before loader preview |
| 3 | Loader handoff | Pass the exact final artifact, target, and operation to core.data-loader for preview and its separate approval, including explicit delete review |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocking |  | The request names another business object or an undocumented substitute | Keep the object as benefitGroups | Yes |
| Create, Update, or Delete | Blocking |  | The artifact has not passed core.data-loader live-schema validation | Validate the exact immutable artifact before approval | Yes |
| Create | Blocking |  | BenefitGroupName is empty or longer than the live 240-character limit | Supply a valid BenefitGroupName; do not synthesize a surrogate BenefitGroupId | Yes |
| Create | Blocking |  | RestAction is missing or is not POST | Use POST in the validated create artifact | Yes |
| Create or Update | Blocking |  | A supplied BenefitGroupDescription, LegalEmployer, or LegalEntityId exceeds its live metadata length | Correct the supplied value; do not truncate it automatically | Yes |
| A supplied LegalEmployer has zero or multiple distinct exact matches | Blocking | resolve_legal_employer | The supplied name is invalid or ambiguous | Correct the name or resolve its identity; do not select a candidate | Yes |
| A supplied LegalEmployer is unverified_forbidden | Load readiness blocker only; field validation continues | resolve_legal_employer | The name remains unverified after a 403 | Resolve access or use another workflow-approved authoritative check before live load | Yes |
| Update or Delete | Blocking |  | The supplied user key is missing, does not match the current record, is ambiguous, or cannot be verified under the live HDL schema; this is separate from advisory proposed-name duplication | Correct or verify the user key using workflow-approved current-record evidence; do not infer a target or require a separate exact record identity when the user key is sufficient | Yes |
| Delete | Blocking for live submission |  | The operation or target effect is not explicitly approved by the loader workflow | Hand off the exact delete artifact for core.data-loader preview and approval before submission | Yes |
| Every request | Blocking |  | CSV export/import is proposed | Use HDL only; CSV support is not catalog-supported | Yes |
| Create, or edit explicitly changes BenefitGroupName | Advisory warning | resolve_benefit_group_name | Only a missing decision or unacknowledged final warning pauses handoff; duplicate names within user input or against application records are overridable | Suggest a unique name using user-supplied alternatives or an explicitly supplied naming convention; show the exact proposed value and supporting checks; never invent a naming pattern or business value | Apply only the exact displayed proposal selected by the user; Keep as configured and Skip retain submitted values |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_legal_employer | An included row supplies LegalEmployer | Exact Name match validation status | ora_reference_lookups.md |
| resolve_benefit_group_name | Create, or edit explicitly changes BenefitGroupName; refresh after Apply changes the name or evidence becomes stale | Name match evidence, validated current-record user key, selected environment, and lookup completeness | ora_reference_lookups.md |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Identify Benefit Groups, the operation, affected row, and BenefitGroupName using supplied or verified values. |
| Current state | Show the submitted name and, for edit, verified current and resulting names; identify conflicting submitted rows and application records with safe references. |
| Why the recommendation is shown | Explain the uniqueness best practice and show duplicate-name evidence; distinguish a confirmed conflict from an unavailable check. |
| Resolved context | Show the selected environment, current-record context validated against the user key when applicable, input comparison result, application lookup status, completeness, and sanitized evidence reference. Do not invent names, IDs, naming patterns, or business values. |
| Exact recommended changes | Show each affected row's original and proposed BenefitGroupName and its uniqueness evidence. Use only user-supplied alternatives or an explicitly supplied naming convention. If no supported value is available, ask for a candidate and check it before offering Apply; Keep as configured and Skip remain available. |
| No change has been made | State exactly: No change has been made. Show this before the initial decision; after Apply distinguish staged input changes from application changes, which still require loader approval. |
| Decision choices | Present Apply, Keep as configured, and Skip. Explain that Apply changes only the exact proposal shown and rechecks it; Keep as configured and Skip retain submitted values and allow acceptance of the displayed warning before loader preview. |

## Evaluation and Resume Rules

| Situation | What Happens |
|---|---|
| Input uniqueness | Compare resulting BenefitGroupName values across all submitted rows, including unchanged rows that could conflict with an applicable create or rename. Report all conflicting row references. Do not trim, case-fold, rename, or otherwise rewrite submitted values silently. |
| Edit scope and user key | Compare an explicitly submitted name with the verified current name to establish a rename. Exclude the current application record from its own matches only after validating that it satisfies the original user key; do not require a separate exact record identity. Unresolved current-record evidence means unverified, never an assumed rename or a unique result. Missing, mismatched, ambiguous, or unverified user keys remain a separate validation gate. |
| Supported proposal | Check a user-supported candidate against the submitted resulting names and application through resolve_benefit_group_name before presenting it as unique. An unavailable check must be disclosed; never claim unverified uniqueness or offer an unspecified Apply. |
| Persisted decision | Record the displayed recommendation, exact proposed changes, original and resulting values, selected decision, rule, affected row, environment, sanitized evidence references, and explicit warning acknowledgement in the invoking project's decision/run record. Respect project data-redaction rules; never persist protected application payloads or secrets. |
| Apply | Stage only the exact displayed and selected BenefitGroupName changes. Revalidate changed input shape, length, live-schema keys and artifact integrity; recheck input and application uniqueness. Do not change descriptions, employer values, other rows, or other fields. A new proposal requires a new decision; never auto-adjust again. |
| Keep as configured or Skip | Retain submitted values and record the choice. Allow explicit acceptance of the displayed warning before loader preview. A decision counts as acknowledgement only when the exact warning was displayed and acceptance was explicit. |
| Final review or resume | Refresh changed or stale evidence. Compare the final warning's rule, row, operation, resulting names across the input, validated current-record user key, environment, conflicting record references, and lookup status/completeness with the acknowledged evidence. Reuse acknowledgement only when these match; do not prompt again for unchanged acknowledged evidence. Show a fresh warning and obtain explicit acknowledgement only for new or changed final evidence. |
| Still failing after Apply | Permit acceptance of the final duplicate or unverified warning without blocking the load for this best practice. If another Apply is requested, persist a new proposal and start a new validation pass before handoff. |
| Lookup unavailable | Record an explicit unverified warning with the safe failure class and next action, never a unique result. Permit a decision and acknowledgement for this best practice while retaining independent workflow, user-key validation, legal-employer, and loader gates. |
| Core Data Loader handoff | Finish recommendations, decisions, revalidation, and final warning acknowledgement before core.data-loader preview. Pass final values and safe decision/evidence references; regenerate and validate any changed immutable HDL artifact. These choices authorize no upload or initiation and never replace or duplicate Core Data Loader's separate approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_GRP.ENFORCE_DESIGN | decision | 40 | design_enforcement | compliant->BEN_GRP.LOOKUP_NAME;blocked->BEN_GRP.HANDLE_ISSUE | BEN_GRP.LOOKUP_LEGAL_EMPLOYER | stop | Enforce Benefit Groups scope, live-schema validation, current-record user-key satisfaction, and the HDL-only route; leave name uniqueness advisory and mutation approval to core.data-loader |
| BEN_GRP.REVIEW_NAME | decision | 42 | design_enforcement | clear->BEN_GRP.RECHECK_DECISION;apply->BEN_GRP.RECHECK_DECISION;keep->BEN_GRP.RECHECK_DECISION;skip->BEN_GRP.RECHECK_DECISION;pending->BEN_GRP.HANDLE_ISSUE | BEN_GRP.LOOKUP_NAME | stop | Evaluate input and application name uniqueness for Create or explicit rename; display the Recommendation Presentation Contract and record the exact proposal and decision; clear only when no recommendation applies or fails |
| BEN_GRP.FINAL_WARNINGS | decision | 46 | design_enforcement | clear->BEN_GRP.GATE_EXECUTION;acknowledged->BEN_GRP.GATE_EXECUTION;pending->BEN_GRP.HANDLE_ISSUE | BEN_GRP.REFRESH_NAME | stop | Evaluate final input and application uniqueness after revalidation; show only unacknowledged final warning evidence and accept explicit acknowledgement of remaining best-practice failures before loader preview; another Apply starts a new persisted validation pass |
