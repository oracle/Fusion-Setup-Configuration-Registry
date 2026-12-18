# Evaluation on a new Learning Path

Use this contract when a new Learning Path optionally needs an Evaluation
questionnaire. Evaluation is separate learner feedback on the path, not a
Course/Self-Paced activity, Assessment content or learner questionnaire submission.
Existing-path feedback updates and deletion, questionnaire authoring,
ratings and learner answers are outside this create contract. Retain existing
creation, graph, access, duplicate-title, DFF and Data Loader gates.

## Intake and discovery

After the active project/Run Book and current identity/read-access checks, use
`learning_path_evaluation.discover(request, reads)` with the existing
`FoundationReads` adapter. List the returned Evaluation questionnaires with
`self_paced_assessment.render_options`; require a complete current observation.
Offer the returned evaluation availability meanings and Yes/No for required
feedback. Discovery uses active WFL `questionnairesLOV` GETs and the current
Learning Path Describe's advertised lookup GET routes, through Core. It never
submits an evaluation or creates a questionnaire. Do not assume Self-Paced
availability codes or metadata apply to Learning Paths.

Show available questionnaires before asking for selection. Preserve a previously
supplied exact selection and resolve it freshly without asking again. Use the
shared `self_paced_assessment.select_option` with purpose Evaluation to retain
explicit code/version choice. Do not infer that enabling evaluation makes it
required. Chat and the editable creation workbook accept these business inputs
per Path Key:

| Business input | Retained intent |
| --- | --- |
| Evaluation questionnaire name | `inputs.evaluation.questionnaire_selection.questionnaire_name` |
| Evaluation questionnaire code | `inputs.evaluation.questionnaire_selection.questionnaire_number` |
| Evaluation questionnaire version | `inputs.evaluation.questionnaire_selection.questionnaire_version` |
| Evaluation required | `inputs.evaluation.requireFeedback`, explicitly normalized Yes/No to Y/N |
| Evaluation available when | `inputs.evaluation.condition`, selected target meaning or code |

For workbook intake, retain these optional selections in a companion Evaluation
sheet keyed by the existing Path Key; the supplied base workbook does not yet
contain this optional sheet. Do not treat business column names as loader fields.
Retain `inputs.learning_path.PathImportKey` for the exact selected root, including
single-path loads, before qualification. Omitted evaluation means no feedback row;
incomplete requested evaluation blocks preparation rather than being discarded.

## Qualification and loader preparation

`catalog_foundations.collect` selects `learning_path_evaluation.collect` whenever
`inputs.evaluation` is present. It reuses Self-Paced evaluation checks, with a
Learning Path owner, binding, import key and Describe. Require:

- New-path `create` or existing-path `update` with `evaluation_action=add`, through Data Loader only.
- Parent and learnerFeedback Create actions in the current Learning Path Describe.
- Current UCM template and registered MERGE-capable `learnerFeedback` directly
  beneath `learningPaths`, with uniquely matching template/registered columns
  for PathImportKey, RestAction, feedbackType, questionnaireCode, requireFeedback
  and feedbackCondition.
- The existing loader registration owner must separately establish that the
  child PathImportKey resolves to the generated path ID, is removed from the
  REST payload, and addresses the correct parent child collection. Mere column
  presence does not prove correlation. Preserve normal full registration checks.
- All four feedback fields create-writable with compatible types and lengths.
- Exact enabled/effective feedback type Evaluation and chosen availability,
  resolved through the child's advertised same-origin LOVs and Apps Common
  lookup definitions. Do not hardcode wire codes or guess fallback routes.
- One active WFL questionnaire for the exact selected code, agreeing with any
  supplied name/version. Fetch all active versions without filtering by version.
  The feedback row writes a code only; multiple active versions block preparation.
  Never choose the latest version automatically or invent a version write field.

Use `learning_path_evaluation.row(request, fact)` only after qualification.
Combine its one `learnerFeedback` row with the parent and requested sections and
activities in Core's existing input source. The row contains only PathImportKey,
RestAction=POST and the four qualified feedback fields. Do not add feedbackId,
questionnaire name/version, learner answers or effective dates. For complete-load
planning, pass `evaluation=True` to `learning_path_single_dat.assess` so missing
feedback coverage blocks preparation. Never omit requested feedback to load a
partial path or substitute a direct REST write.

At `awaiting_task_rules`, bind the request to the complete live capture before
collecting fresh facts. Final `catalog_preflight.assess` automatically compares
feedback with the qualified intent through `validate_records`, including absent,
duplicate, changed, unexpected and incorrectly linked feedback. Bulk requests
retain one independent evaluation fact per PathImportKey and use assess_batch;
all captured roots and feedback must be covered. A changed capture invalidates
facts and requires fresh internal validation.

## Approval and completion

Include questionnaire name/code, selected version and its code-only limitation,
required choice and availability condition in the existing business preview.
Core Data Loader owns the single exact-load approval and all writes. Preserve
conditional ESS follow-ups, automatic monitoring and no-replay recovery rules.

After successful loading, obtain the created path's authoritative number/ID from
the normal load reconciliation, then call
`learning_path_evaluation.collect_readback(reads, {'parent': parent})`. It resolves
that exact number/ID and follows the returned same-origin learnerFeedback child
link with complete bounded paging. Call `verify(request, fact, observation)` and
require exactly one persisted feedbackId and all four approved field values.
Use fresh request-bound qualification if the original fact expired; do not
reconstruct execution approval. Missing/partial/mismatched feedback prevents
VERIFIED completion and downstream indexing, even when the path and activities
loaded. Report partial effects with the original receipt and diagnostics; do not
replay path creation to repair feedback. Learner launch and submission are not
verified by configuration readback.

## Evidence and failure boundaries

The shared implementation is based on the existing
[Self-Paced evaluation contract](../../manage-self-paced-learning/references/evaluation-questionnaires.md).
Oracle's [catalog guidance](https://docs.oracle.com/en/cloud/saas/talent-management/falct/create-learning-for-your-oracle-learning-catalog.html)
describes evaluations as learner feedback. This does not establish a particular
Learning Path loader mapping. Public Learning Path feedback API documentation
was not retrievable during authoring; target Describe, current registration and
actual load/readback remain mandatory acceptance evidence. Offline synthetic
tests are not live Fusion qualification.

Missing/ambiguous registration or metadata is a catalog mismatch; missing choices
are input validation failures; denied reads are auth/authz; failed reads retain
Core transport/Fusion API diagnostics. Persist redacted failures through the
existing project diagnostic route. No new write transport, authentication,
retry, approval or recovery mechanism is introduced here.

## Add evaluation to an existing path

Route an explicit request to `update` with `evaluation_action=add`; do not recreate the path. First
use the existing `learning_path_identity.resolve` title workflow under the active
project/Run Book and its Core read-access gates. Retain its authoritative number
and ID in inputs.learning_path. Discover Evaluation choices as above, and collect
required Yes/No and availability. The evaluator reads complete current feedback
and blocks an existing Evaluation rather than duplicating or replacing it.
Require the child learningItemNumber registration to map an ORA_PARENT_SURROGATE_KEY
with PARENT reference, plus the loader owner's independently verified child URL
and existing-parent correlation. Missing registration is a catalog blocker.
Prepare only the qualified learnerFeedback row keyed by learningItemNumber;
final capture allows exactly that child, with no parent, section or activity
mutation. Use Core's one exact approval and independent feedback readback.
Do not include a parent mutation in this child-only update or bypass metadata gaps.

## Live qualification finding (2026-11-05)

The selected test target’s learningPaths Describe did not advertise learnerFeedback,
and the resolved existing item did not return a learnerFeedback child link.
The conditional implementation is therefore blocked on that target. Do not
claim existing-path or new-path evaluation is live-supported from synthetic
tests or Self-Paced parity. Establish the correct Oracle-supported resource
and loader registration before submission; no alternate endpoint is declared.
