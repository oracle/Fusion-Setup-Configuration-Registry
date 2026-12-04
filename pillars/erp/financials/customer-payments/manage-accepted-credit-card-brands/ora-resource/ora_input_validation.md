# Input validation


Reject unknown fields, writable audit inputs, independent key changes and physical deletion. Match existing rows by exact immutable identity. Brand code, name and Accepted are required on create; DigitCheckFlag defaults only when omitted.

| Input | Constraint |
| --- | --- |
| Brand code | Nonblank, at most 30 UTF-16 code units; immutable for updates |
| Brand or translated name | Required where emitted, at most 100 UTF-16 code units |
| Description | Optional, at most 240 UTF-16 code units |
| Accepted / DigitCheckFlag | Y or N; accept documented business labels through the declared normalization |
| Language / SourceLang | Valid evidenced Oracle language code, at most 4 UTF-16 code units |
| Authorization validity period | Optional; enforce the typed numeric contract without inventing additional business bounds |

Reject unpaired surrogates and XML-invalid characters. Use the executable contract for all serialized field types and constraints, including preserved fields. Omitted business input preserves baseline values; included blank CSV cells clear them.

Issuer-range records are reference-only. Validate their identity and preserve their values without offering range edits. Direct translation text requires installed/session language evidence. Session-language text must agree with the explicit root after-state. Parent-qualified CSV columns are derived context, not writable translation fields. Reject ambiguous raw parent signatures. See ../references/translation-parent-context.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCB_INPUT | step | 10 | validate_input | success->CCB_DEPENDENCY | none | stop | true |
