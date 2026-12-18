# Dependency Readiness

Sources: Oracle, [Set Up Potential Assessment](https://docs.oracle.com/en/cloud/saas/talent-management/fatrr/set-up-potential-assessment.html#3-Set-Up-Potential-Assessment-1); HCM Tool Questionnaires task contract.

## Required Dependency Order

1. Resolve the target Talent Review subscriber from the fixed code `TR`.
2. Confirm the Potential rating model and Potential Assessment rating model.
3. Resolve the Potential Rating Questionnaire Template by its fixed display name to its current template code. When questionnaire content is supplied, confirm its structure. Apply the scoped seeded-template response-format default from `references/seeded-template-capability-default.md` only after exact active seeded TR identity is established; preserve product-default provenance and resolve every requested response-type pair independently.
4. When questionnaire content is supplied, report known review-point mapping concerns as advisory. Missing ranges, unverified coverage, or insufficient coverage are not dependencies for creation or handoff; do not require more questions or confirmation.
5. When absent, resolve the current signed-in user's PersonNumber for OwnerPersonNumber; otherwise preserve the explicitly supplied target PersonNumber.
6. For new direct choice answers, prepare and validate the scoped AnswerCode values using references/answer-code-handoff.md and current target AnswerCode length; verify returned DAT parity before Data Loader handoff.
7. Bind the validated OwnerPersonNumber into every new assessment handoff, root Questionnaire row, and new direct Question row using references/owner-handoff.md, including non-private creation. Hand the resolved subscriber name, owner value, and validated business specification to the HCM Tool Questionnaires skill; verify the returned DAT preserves the owner before Data Loader handoff.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TALENT_REVIEW_SUBSCRIBER | Talent Review Questionnaire subscriber | Yes | Always | Lookup | Authenticated target Questionnaire subscriber catalog | resolve_talent_review_subscriber | Potential Assessment owns the Talent Review context but Questionnaire.dat requires a canonical SubscriberName. | Do not ask the user for a subscriber. Resolve exactly one current target row where SubscriberCode is TR. | Canonical SubscriberName and sanitized match evidence |
| RATING_MODELS | Potential and Potential Assessment rating models | Yes | Always | Verify | Approved request and downstream Questionnaires target validation | | Both models are prerequisites for potential assessment. | Resolve both prerequisites before DAT handoff. | Verified prerequisite evidence |
| QUESTIONNAIRE_TEMPLATE | Potential Rating Questionnaire Template | Yes | Creating or updating a questionnaire | Lookup | Authenticated target Questionnaire Templates LOV plus task-owned current seeded V2 identity readback, then existing Questionnaires local template validation | resolve_potential_rating_questionnaire_template | The assessment questionnaire uses this fixed template. | Resolve its exact display name to QstnrTemplateCode, then normalize one exact active seeded same-subscriber V2 template and supply that current identity evidence downstream; do not require an older questionnaireTemplates lookup when current evidence is already supplied. | Template code and active same-subscriber evidence |
| SEEDED_TEMPLATE_FORMATS | Allowed response formats for the standard seeded TR template | Conditional | Content requests using the exact active seeded Potential Rating Questionnaire Template | Verify | Exact target template identity plus the developer-approved scoped product default; explicit target capability restrictions take precedence | | Missing capability flags alone must not require screenshots for this known template. | Follow references/seeded-template-capability-default.md; pass provenance through approved_business_specification, not HDL columns. | Template-bound capability context and exact target-resolved requested pairs |
| QUESTIONNAIRE_OWNER | Questionnaire owner | Yes | Creating a Potential Assessment; resolve when omitted and otherwise validate the supplied value | Lookup | Authenticated OAuth username claim and target userAccounts readback | resolve_authenticated_owner_person_number | Potential Assessment creation requires a populated owner even when non-private. Carry the exact validated portable PersonNumber into the downstream specification and emitted root, not merely lookup evidence. | Resolve the current signed-in user exactly or provide one explicit target OwnerPersonNumber. | OwnerPersonNumber and sanitized exact-match evidence |
| QUESTIONNAIRE_HANDOFF | HCM Tool Questionnaires HDL workflow | Yes | Questionnaire creation or update is requested | Handoff | Normalized specification and resolved SubscriberName | | The generic Questionnaires skill owns live HDL metadata, serialization, immutable handoff, and Data Loader import. | Pass only portable values and resolved SubscriberName; never pass or embed an FSM ZIP. | Questionnaire handoff specification |

## Dependency Classification

| Condition | Blocked | Guidance |
|---|---|---|
| Talent Review subscriber cannot resolve exactly | Yes | Stop and report target subscriber lookup failure; do not ask the user to provide a subscriber or substitute a display name. |
| Rating model prerequisite cannot be verified | Yes | Stop and correct the prerequisite before Questionnaire.dat preparation. |
| Review-point coverage is insufficient, unverified, or unavailable | No | Continue with an advisory and preserve the supplied questionnaire content. Do not claim verified scoring coverage. |
| Questionnaire template display name resolves to zero or multiple target codes | Yes | Stop and report the exact template-name lookup result; do not infer a template code. |
| New assessment owner is unresolved, blank, omitted from the handoff/DAT, or inconsistent with the validated value | Yes | Stop and request an explicit target OwnerPersonNumber; never use a username, client identity, source/export owner, or PersonId. |
| Questionnaire handoff cannot satisfy the downstream Questionnaires contract | Yes | Stop before DAT generation and return the missing or ambiguous portable business value. |
