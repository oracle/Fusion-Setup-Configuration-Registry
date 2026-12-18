# Evaluation on new Self-Paced Learning

Use this route when a new Self-Paced Learning item of any supported content format
needs an enabled Evaluation. Preserve the chosen main `content` and its format. The
Evaluation is one separate `learnerFeedback` configuration in the same Core
Data Loader load. Existing-item additions use [their separate Data Loader route](existing-item-evaluation.md). Existing feedback editing, questionnaire authoring,
ratings, and learner submissions are outside this create contract.

## Intake and discovery

Retain the title, main content selection, and normal creation choices. Automatically
show available Evaluation questionnaires before asking for selection; do not ask
for a name/code first. For Assessment or Observation Checklist plus Evaluation, show separate labeled
main-content and Evaluation questionnaire tables. Collect the Evaluation selection together with
whether evaluation is required and when it should be available. Retain an already
supplied exact choice and freshly resolve it without repeated selection. Do not reuse the main-content questionnaire or infer
mandatory evaluation from “enabled”. Chat and business workbooks accept:

- Evaluation questionnaire name or Evaluation questionnaire code
- Evaluation questionnaire version, when selected
- Evaluation required: Yes/No (or Y/N)
- Evaluation available when: the selected target condition meaning or code

After the active project/Run Book and identity/access checks, call
`self_paced_references.discover(project, context, kinds=('evaluations', 'evaluation_settings'))`.
The existing Core-backed reader lists active `questionnairesLOV` rows with
`SubscriberCode='WFL' and Status='A'`, using the same complete bounded pagination
and 15-minute identity binding as Assessment discovery. Show Name, Code, Version
and Scored through `self_paced_assessment.render_options`. Also display the returned
`evaluation_settings.conditions` names as availability choices and Yes/No for
required feedback. These choices come from the advertised current lookup. Keep main-content and
Evaluation lists distinct. Use `select_option` for an explicit code/version,
then carry its name/code/version into the Evaluation intake fields, not into
main content or its format. Listing and selection do not authorize creation.

The feedback REST contract writes `questionnaireCode` but has no writable version
field. Fresh preparation fetches all active versions for the exact name/code,
without a version query filter. Require one active WFL row for that code and
agreement with any selected version. Multiple active versions block creation;
never select the highest version or serialize a nonexistent version column.
Selection/readback cannot guarantee a future questionnaire-version freeze.

Evaluation is independent of the main content format. Existing URL, uploaded-file,
Assessment and Observation Checklist qualification gates still apply. This create route
does not enable otherwise unsupported content formats or general existing-item updates.

## Target qualification and preparation

`self_paced_evaluation` is the task-owned evaluator; it adds no transport or
mutation client. Content qualification calls it using current Describe, exact
UCM template, registration and the existing `FoundationReads` adapter. Require:

1. Parent and learnerFeedback Create actions, exact learnerFeedback registration
   beneath learningSelfPacedItems, and MERGE support.
2. Unique matching template/registered columns for feedbackType,
   questionnaireCode, requireFeedback, feedbackCondition, RestAction and the
   approved parent number/import linkage.
3. Current create-writable REST fields and compatible lengths/types.
4. The target's advertised same-origin LOV for feedbackType and feedbackCondition,
   with exact matching enabled/effective Apps Common lookup definitions. Resolve
   Evaluation and the chosen condition; do not invent wire codes or endpoints.
5. Fresh exact active Evaluation questionnaire identity and unambiguous code.

Missing or incompatible mappings are catalog blockers. Preserve both features;
do not silently omit evaluation, create only the main content, or use direct REST.
The loader's existing registration contract qualifies parent import linkage.

Prepare parent, selected content and learnerFeedback rows together; uploaded-file
formats also retain their required file-attachment row and processing checks. The feedback
row contains only approved parent linkage, `RestAction=POST`, resolved feedbackType,
questionnaireCode, requireFeedback and feedbackCondition. Omit feedbackId,
questionnaireName, questionnaireVersion, effective dates and learner submissions.
The current live-session captured-input checker compares all requested rows with
retained intent. Unexpected, changed or omitted evaluation rows block approval.
Historical saved DAT/archive approvals do not gain this new capability.

## Approval and completion

Show the Evaluation questionnaire, version limitation, required choice and
availability condition in the business preview. Core Data Loader owns the single
exact-load approval, submission and receipt; normal conditional ESS approval,
no-replay, monitoring and recovery policies still apply.

Read the exact created parent by authoritative number/ID and follow its returned
learnerFeedback child link. Require complete bounded pages and exactly one
persisted configuration with a feedbackId and all four approved values.
Missing, partial, duplicate or mismatched feedback blocks VERIFIED completion and
indexing even when the main content is correct. Keep the receipt and report
partial effects; never replay creation to repair feedback. Completion uses
`spl.evaluation-create.v1` with the existing publication and search checks.
Learner evaluation launch, answers, scoring and submission remain untested unless
separately exercised through an authorized workflow.

## Source basis

Reviewed against Oracle Learning 26D (latest published release on 2026-11-11)
and the current rolling HCM REST contract. The general self-paced evaluations
feature was introduced in the [26A feature guidance](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26a/lear-26a/26A-learning-wn-f42316.htm);
that older feature note supplies context, while current target metadata governs execution.

[Oracle's current Self-Paced Learning creation contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-post.html)
documents the learnerFeedback child and its feedbackType, questionnaireCode,
requireFeedback and feedbackCondition fields. The
[learner feedback read contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-learningselfpaceditemsuniqid-child-learnerfeedback-get.html)
provides independent configuration readback. Public API support and offline tests
are not live Data Loader acceptance; deployed mappings and LOVs are qualified for
each request.
