# Configure Plan Type Groups Dependency Readiness

Source: developer-defined language validations and repository loader workflow.
Reuse lookup results; this task does not create prerequisite setup.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| BEN_PTG.LANGUAGE_READY | Validated translation language | Conditional | translations.LanguageName supplied | Verify | Completed declared live resolver result | validate_translation_language_name | Prevent unverified language values | Correct invalid input or resolve failed retrieval before preview | Validation evidence only |
| BEN_PTG.SOURCE_LANGUAGE_READY | Validated source language | Conditional | translations.SourceLanguageName supplied | Verify | Completed declared live resolver result | validate_translation_source_language_name | Validate the source field independently | Correct invalid input or resolve failed retrieval before preview | Validation evidence only |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every applicable reference check passed and core.data-loader accepted section relationships | Reuse completed lookups; no setup creation |
| Skipped | A reference field is omitted and metadata permits omission | No lookup or inferred value |
| Blocked | Reference failed, is invalid or unverified, or metadata relationships are unresolved | Stop; never create missing languages or bypass child validation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PTG.DEPENDENCIES | step | 50 | resolve_dependency | satisfied->BEN_PTG.DESIGN;blocked->BEN_PTG.HANDLE_ERROR | BEN_PTG.SOURCE_LANGUAGE | stop | Reuse both completed language results and metadata-validated parent/child relationships; skipped fields are subject to loader requiredness; do not create prerequisite setup |
