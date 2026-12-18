# Input Validation

Sources: Oracle, [Set Up Potential Assessment](https://docs.oracle.com/en/cloud/saas/talent-management/fatrr/set-up-potential-assessment.html#3-Set-Up-Potential-Assessment-1); HCM Tool Questionnaires task contract.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request context | Target environment, create or explicit update intent, and approved Potential Assessment questionnaire requirements | Block handoff preparation | Supply the target context, intent, and business requirements in plain English or a structured specification. | Always | |
| Application release label | Verified current release when already available; otherwise null | Continue without a user prompt; missing label alone is not blocking | Apply ../references/release-label-policy.md and carry its task-specific exception to Questionnaires. Current live metadata, reference and operation validation remain mandatory. | Always | |
| Questionnaire identity | Questionnaire name and status; questionnaire code and version may be omitted for a new assessment | Block handoff preparation | Derive a candidate code from the name and default version to 1 when omitted, then validate the final portable business key against the downstream target contract. Default status to Active only for a new assessment when status is omitted. | Creating or updating a questionnaire | |
| Questionnaire structure | Sections; questions; response types; answer choices where applicable; comments behavior | Block handoff preparation | Supply the complete structure for the selected Questionnaires contract. | Sections or questions are supplied | |
| Rating-model prerequisites | Potential rating model; Potential Assessment rating model | Block handoff preparation | Verify both prerequisites using the selected downstream Questionnaires validation flow. | Always | |
| Review-point coverage | Potential Assessment review points mapped to the Potential model range | Continue with advisory; not a required creation input | Report known coverage concerns or unavailable range evidence without requiring more questions or confirmation. Do not claim verified coverage without evidence. | Sections or questions are supplied | |

## Field Validation

| Field / Constraint | Rule | Blocking | Resolution |
|---|---|---|---|
| Subscriber input | Do not accept or require a user-supplied subscriber code or subscriber name. | Yes | Apply `SubscriberCode=TR` only as the internal Potential Assessment default, then resolve the current target `SubscriberName`. |
| Questionnaire template | Use the Potential Rating Questionnaire Template. | Yes | Default the exact display name to Potential Rating Questionnaire Template, resolve its current code and the task-owned current seeded V2 identity, and pass the normalized reference evidence to the existing downstream local template validator. |
| Seeded template response capability | For the exact active seeded TR template, an omitted format-capability field may use the scoped product default. | Yes, outside the scoped default or on conflicting evidence | Apply the seeded-template capability reference only after identity resolution; resolve requested QuestionType/ResponseTypeName pairs from the current target. Do not require manual radio-button screenshots solely because this template omits the capability flag. |
| Questionnaire code | A code is optional for a new assessment. | Yes | When omitted, derive a candidate from the questionnaire name; the downstream Questionnaires workflow validates character, length, and collision constraints against the current target before rendering. |
| Questionnaire version | A version is optional for a new assessment. | Yes | Default QstnrVersionNum to 1 when omitted. |
| Questionnaire status | A new Potential Assessment questionnaire defaults to Active. | Yes | The downstream Questionnaires skill must validate the final status against the live target contract. |
| Questionnaire owner | OwnerPersonNumber may be omitted by the user but is required in every new Potential Assessment handoff and root DAT row. | Yes, for create intent even when PrivacyFlag is N | Preserve an explicitly supplied, target-validated PersonNumber; otherwise resolve the current signed-in user exactly. Bind the value through references/owner-handoff.md and reject a blank or mismatched candidate owner before Data Loader handoff. Updates retain the downstream ownership/mutability contract. |
| Direct answer identity | Prepare omitted AnswerCode values through ../references/answer-code-handoff.md; require distinct codes across new direct answers and unchanged parent/sequence/code values in the returned DAT. | Yes, for new direct choice answers | Use current target AnswerCode length, preserve explicit codes, reject duplicates and verify downstream parity before Data Loader handoff. |
| Association cardinality | Association with a Talent Review template or meeting is out of scope. | No | Do not create, validate, or infer an association in this workflow. |
| Comments | The choice to allow additional comments must be explicit. | Yes | Pass the explicit choice to the downstream Questionnaires skill when questionnaire content is supplied. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| POTENTIAL_ASSESSMENT.VALIDATE_INPUT | step | 1 | validate_input | valid->POTENTIAL_ASSESSMENT.APPLY_TALENT_REVIEW_DEFAULTS;invalid->POTENTIAL_ASSESSMENT.BLOCKED | none | stop | Validate a Potential Assessment questionnaire request without accepting subscriber input or an association request. |
