# Add Evaluation to an existing Self-Paced Learning item

Use this bounded Data Loader route to add one Evaluation to an existing internal,
Active/published self-paced item with no pending Draft, no configured feedback,
no pending messages/change requests, and verified zero learner usage. Preserve
the complete parent, main content, assets and related materials. Other lifecycle
states, replacement, deletion, existing Evaluation edits and learner submissions
remain outside this route. An existing Evaluation is an explicit conflict, never
permission to overwrite it or replay parent creation.

After the active project/Run Book and identity/access checks, discover Evaluation
questionnaires and availability through `self_paced_references.discover` with
`kinds=('evaluations', 'evaluation_settings')`. Present all Name, Code, Version,
Scored rows; collect one explicit selection, required Yes/No and availability.
Preserve existing business answers on authentication or evidence expiry.

`self_paced_existing_evaluation.py` owns qualification, exact existing-parent
resolution, preservation fingerprints, current registration/Describe checks and
receipt-bound readback. `self_paced_evaluation_session.py` owns the retained
Core Data Loader session. No parent/content POST or PATCH is selected. The only
populated section is `learnerFeedback`, with one row linked by the verified
`learningItemNumber`. Qualify its current PARENT surrogate mapping, parent root
number key, registered/template columns, advertised child operation and business
field types, lengths, LOVs and unique active WFL questionnaire. An empty feedback collection selects POST. A single independently read
`ORA_NONE` row with null questionnaire/availability and requireFeedback=N is
unconfigured feedback, not an existing Evaluation. It selects PATCH to its
exact current feedbackId; never POST another row to bypass a PATCH key gap.
Configured, duplicate or ambiguous feedback blocks replacement.

A numeric feedbackId can route PATCH only when it exactly equals the returned
item key. Composite keys require a separately qualified published optional String
`FeedbackRestKey` and `/learningSelfPacedItems/<learningItemNumber>/child/learnerFeedback/<FeedbackRestKey>`
PATCH override, with numeric feedbackId retained, feedbackId/helper excluded from
the REST body, and a verified effective-date header mapping. Use authoritative current component MetadataOverride when exposed. When the
public BO projection omits it, the explicitly selected source/publication route
uses `--mapping-source` plus `--publication-confirmation`: verify the complete
backup/candidate/saved-source hashes, exact semantic approved delta, same target
BO/component IDs and hierarchy, user confirmation that this exact source was
published and Update Attributes completed, target registration newer than the
source save, and the current complete template/helper/key semantics. The adapter
`self_paced_evaluation_mapping` owns these checks; it never accepts a partial
hand-authored override dictionary in place of the complete source. Persist this
qualification basis and state that deployed URL/exclusion flags were not
independently exposed. A helper column alone is insufficient. One exact approved
load and independent protected readback are still required for runtime acceptance.
An absent helper DataLength is no advertised limit; enforce any supplied length
and a conservative local 2000-character bound, without claiming a deployed length. Use the returned self key, never concatenate guessed IDs/dates. Decode
only validated same-origin returned key components for the ADF batch path.
Missing mappings are catalog blockers; do not change BO registration automatically.

Run the session with `--help` for inputs. `--dry-run` validates local input only;
it performs no Fusion calls. A new attempt directory and journal are required.
Before a live preview, persist sanitized qualification and preservation evidence
in the selected project. Never persist tokens, raw remote bodies, Core preview
IDs or approval state. Exact captured rows, empty unrelated sections and absent
SET/native sources must agree with the qualified workbook. Core may omit only the
empty root header section for a child-only load; no parent row or other missing
section is permitted. Ordinary parent-create
rules do not apply to this standalone feedback capture.

Show the existing item, Evaluation selection, version limitation, required and
availability values with Core's unchanged validation preview. Core's one current
approval authorizes this load only. No indexing job is implied by this route.
Recheck authenticated identity, complete preservation baseline, questionnaire,
Describe and registration immediately before approval. Changed/expired evidence
requires a fresh preview. Reserve a durable journal before the first possible
write; uncertain/accepted same-item journals block another attempt. Never retry
an upload/import to recover a timeout or authentication error.

Monitor the original receipt through Core at 30-second intervals for at most
30 minutes. Preserve statuses/counts and Core diagnostic references. On timeout,
report environment, RequestId, ContentId, last status and elapsed wait. Resume
only that journal with `--verify-journal`; it never submits. A successful import
alone is insufficient: independently read exactly one Evaluation, its feedbackId
and all four approved values, and compare the protected parent/content/assets/
related-material fingerprints. Unexpected Draft/publication or content changes
are partial effects requiring reconciliation, never automatic repair/rollback.
Learner Evaluation launch and submission remain untested.

Failures are classified as input validation, catalog mismatch, auth/authz,
transport/environment, Fusion API, process failed/timeout, persistence or approval
blocker. Retain sanitized diagnostics, immutable request/source fingerprints,
receipt and no-replay journal in the project and append token usage. Stop on
ambiguous identity, incomplete pagination, denied access or unsafe paths.

Source: Oracle Learning 26D is the latest published release checked on
2026-11-17. The current rolling [Learner Feedback REST contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-learning-self-paced-items-learner-feedback.html)
advertises child creation on an existing item. Public REST support does not prove
the deployed Data Loader mapping or grant approval for a direct REST write.
