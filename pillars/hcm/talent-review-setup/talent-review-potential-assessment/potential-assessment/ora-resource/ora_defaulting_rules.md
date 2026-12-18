# Defaulting Rules

Sources: Oracle, [Set Up Potential Assessment](https://docs.oracle.com/en/cloud/saas/talent-management/fatrr/set-up-potential-assessment.html#3-Set-Up-Potential-Assessment-1); developer-provided Talent Review subscriber requirement.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| SubscriberCode | TR | Always | Yes. Ignore user-supplied subscriber code or name; Potential Assessment is always created in the Talent Review subscriber context. | resolve_talent_review_subscriber |
| SubscriberName | Resolved canonical target value for SubscriberCode TR | Always | Yes. Do not hardcode a display name. | resolve_talent_review_subscriber |
| QuestionnaireCode | Target-valid candidate derived from the QuestionnaireName | A new Potential Assessment omits code | No. The downstream Questionnaires workflow validates target character, length, and collision constraints before rendering. | |
| QstnrVersionNum | 1 | A new Potential Assessment omits version | No | |
| Questionnaire status | Active | A new Potential Assessment omits status | No | |
| QuestionnaireTemplateName | Potential Rating Questionnaire Template | A new Potential Assessment omits template selection | No. Resolve its current QstnrTemplateCode before the downstream handoff. | resolve_potential_rating_questionnaire_template |
| OwnerPersonNumber | PersonNumber resolved from the authenticated user's username | A new Potential Assessment omits OwnerPersonNumber, regardless of PrivacyFlag or generic metadata optionality | No. Preserve an explicitly supplied target OwnerPersonNumber. | resolve_authenticated_owner_person_number |
| Seeded template allowed response formats | All target-registered response formats; bind only the requested exact target-resolved pairs | Exact active seeded Potential Rating Questionnaire Template in subscriber TR; capability field omitted and no incompatible target evidence | No. Explicit target restrictions block the default. Apply only after template identity resolution; carry product-default provenance into the handoff. | |
| New direct AnswerCode | Deterministic portable questionnaire/question identity plus answer sequence, bounded by current target metadata | Create intent and AnswerCode is omitted | No. Preserve explicit user codes; reject collisions rather than silently renaming them. Follow ../references/answer-code-handoff.md. | |
| Consumer association | None | Always | Yes. Talent Review template or meeting association is outside this workflow. | |

## Seeded template response-format default

After exact active seeded Talent Review template identity is established, apply
the developer-approved product default in
[seeded-template capability default](../references/seeded-template-capability-default.md):
the standard Potential Rating Questionnaire Template permits all target-registered
response formats. This includes Radio Button List when its exact QuestionType and
ResponseTypeName pair resolves in the current target. Do not default format IDs,
question content, scores, or any other template. Explicit incompatible target
capability evidence blocks the default. Preserve the source as `product_default`,
not a successful REST lookup.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| POTENTIAL_ASSESSMENT.APPLY_TALENT_REVIEW_DEFAULTS | step | 2 | apply_default | applied->POTENTIAL_ASSESSMENT.RESOLVE_TALENT_REVIEW_SUBSCRIBER | POTENTIAL_ASSESSMENT.VALIDATE_INPUT | stop | A Potential Assessment questionnaire request is normalized. |
