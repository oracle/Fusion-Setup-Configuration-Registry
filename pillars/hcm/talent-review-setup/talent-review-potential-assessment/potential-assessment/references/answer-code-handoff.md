# Potential Assessment direct-answer identities

Request 105264 failed with `A record with the value A2 already exists.` The
candidate reused A1/A2/A3 for all three direct questions. Current target metadata
lists AnswerCode as part of a question-scoped compound key, so that failure does
not establish a universal subscriber-wide uniqueness rule. This task adopts a
conservative generated-code policy to avoid repeating bare answer codes across
new direct answers. It is a caller policy, not a changed Questionnaire contract
or proof that the live failure has been fixed.

## Preparation before Questionnaires rendering

1. For create intent, normalize the approved business requirements into the
   existing canonical `records` hierarchy with complete portable questionnaire,
   section and question keys and positive explicit answer sequences. Preserve
   labels, scores, order, required flags and owner handling.
2. Read the current target AnswerCode `DataLength` through the existing declared
   Questionnaire HDL metadata resolver. Pass its positive integer value as
   `max_code_length` to `scripts/answer_code_handoff.py::prepare_answer_codes`.
   Do not use a guessed maximum or add a new metadata/API route.
3. The helper fills only omitted AnswerCode values. Generated codes combine a
   readable QuestionCode prefix, a deterministic 24-hex SHA-256 identity suffix,
   and answer sequence. The identity includes SubscriberName, QuestionnaireCode,
   QstnrVersionNum, SectionSeqNum, QuestionCode, QstnVersionNum and answer sequence.
   The same approved hierarchy produces the same codes; text and score edits do
   not change identity. Generation is bounded by the live length and uses only
   letters, digits and underscores. Duplicate codes, including case variants,
   across new direct answers block even when they belong to different questions.
4. Preserve explicitly supplied codes exactly. Reject duplicate, unsafe or
   overlength explicit codes rather than silently renaming/truncating them.
   Existing update keys and reusable-question answer overrides are not rewritten.
   For an earlier caller-generated A1/A2/A3 candidate, rebuild from the original
   approved answer text/score specification, which omitted AnswerCode; never
   classify an explicit user code as generated or edit the failed DAT.
5. Carry the resulting AnswerCode values in the unchanged existing
   `records[0].sections[*].questions[*].answers[*].attributes.AnswerCode` input.
   Apply the owner binder as well, then let Questionnaires normalize its existing
   `render_sections` and serialize. No Questionnaire source or schema change is
   required. Preserve generated-code provenance separately from live evidence.
6. Run `verify_candidate_answer_codes` against the returned DAT bytes and the
   prepared canonical specification before immutable Data Loader handoff. It
   compares every direct answer's parent keys, sequence and exact code and
   rejects dropped/changed codes or duplicate rows. It supplements the unchanged
   Questionnaire parent/child and reference validation. Regenerate through the
   serializer on failure; never patch a DAT, receipt or immutable artifact.

## Retry and reconciliation

This helper checks the submitted candidate, not all existing target answers.
Before another live attempt, rerun the declared current-target create identity
and new-question collision checks. If an object exists after a failed load,
resolve its complete hierarchy through the declared returned-link workflow;
stop on collisions or uncertain partial state. Do not assume a failed load
rolled everything back, silently change create to update, rename existing
records, delete test data, invent an answer-search endpoint, or automatically
resubmit. New submission must cross Core Data Loader's fresh approval gate.

The helper performs no I/O, Fusion calls, DAT generation or import. It copies
the specification and returns only counts in post-generation diagnostics.
