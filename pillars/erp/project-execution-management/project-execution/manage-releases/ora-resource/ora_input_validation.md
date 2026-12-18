# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task context | Selected project, target environment and approved profile, with the Manage Releases task identity | Hold the request | Resolve the selected context through the owning workflow before continuing | Every export | |
| Export intent | Requested export and resolved mode of template or populated | Hold an unresolved or invalid mode | Confirm the export intent and supported mode | Every export | |
| Existing process | Owning workflow receipt with ProcessId, project, target, task and mode | Hold a continuation or verification request | Recover the existing process identity and its binding | Resuming a process or checking a download | |
| Create values | Text Name and Number. Optional Description | Identify the missing field | Collect explicit Name and Number | Create | |
| Batch create values | A nonempty list of new releases in request order. Each has the same fields as an individual create | Identify the row and missing or invalid field | Correct the row before requesting a baseline | Batch create | |
| Update selector and values | Current saved Name or Number. At least one replacement Number or Description field | Identify the missing selector or change | Ask whether an unlabeled identifier is the saved Name or Number. Collect the requested edit | Update | |
| Assisted rename selector and value | Current saved Name or Number and proposed new Name. Both selectors must identify the same saved row when supplied together | Identify the missing selector or proposed Name | Ask whether an unlabeled identifier is the saved Name or Number. Collect the exact new Name | Assisted rename | find_saved_release |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Task code and mode | Require PJT_MANAGE_RELEASES and one export mode of template or populated | Before handoff and before validating a returned package | |
| ZIP members | Verify ZIP integrity and require exactly three unique regular files at the archive root. The expected members are PJT_PROJECT_RELEASE.csv, PJT_PROJECT_RELEASE_TRANSLATION.csv and ASM_SETUP_CSV_METADATA.xml. Read the members in place with bounded reads as data | FileContent returned from a completed export | |
| FSM metadata | Parse the XML as data. Require one task process row with ObjectType TASK, ObjectShortName PJT_MANAGE_RELEASES, ProcessType EXPORT, ProcessStatus COMPLETED and a populated ProcessEnv. Require both Project Release CSV definitions and check their attribute lists against the native headers. Use the original download receipt to identify the polled process. Match the baseline's native ProcessEnv for the candidate and readback | FileContent returned from a completed export and immutable candidate | |
| Base header | Require the ordered header ReleaseName, ReleaseDesc, ReleaseNum in PJT_PROJECT_RELEASE.csv | Every returned package | |
| Translation header | Require the ordered header PJT_PROJECT_RELEASE.ReleaseName, Language, ReleaseDesc, ReleaseName, SourceLang in PJT_PROJECT_RELEASE_TRANSLATION.csv | Every returned package | |
| Template body | Require zero data rows in both CSV members | The receipt identifies a template export | |
| Base data | Parse UTF-8 comma-separated CSV with quoted text and the fixed header width. Require nonempty text for ReleaseName and ReleaseNum, with limits of 50 and 30 characters respectively. ReleaseDesc can be blank or up to 1,000 characters. Preserve parsed text exactly, including leading zeroes in ReleaseNum | The receipt identifies a populated export | |
| Translation data | Parse UTF-8 comma-separated CSV with quoted text and the fixed header width. Require the qualified parent Name, Language, translated ReleaseName and SourceLang. Language and SourceLang allow up to four characters, names up to 50, and ReleaseDesc can be blank or up to 1,000 characters | The receipt identifies a populated export | |
| Observed row counts | Count the records after CSV validation. Retain zero counts when the returned package has valid headers and no data rows | Every returned package | |
| Release Number | Apply the ReleaseNum input contract below before requesting a baseline | Create and replacement Number | |
| Release Name | Apply the ReleaseName input contract below before requesting a baseline | Create | |
| Description | Apply the ReleaseDesc input contract below before requesting a baseline | Create or update | |
| Saved identity and assisted rename | Require nonblank text. Saved Name selectors and proposed rename Names allow up to 50 characters. Saved Number selectors allow up to 30 characters after Number normalization | Update and assisted rename | |
| Immutable change source | Validate the field lengths and exact planned base rows in request order, the native header-only translation member, and unchanged baseline metadata. Require the same approved profile and baseline digest | Preparation, Task Hook and final submission recheck | |
| Project file I/O | Require a selected project root. Read requests and candidates from its artifacts tree, and export ZIPs from its exports tree. Require regular single-link files and reject symlink components. Create the candidate only at a new path | Every local package command | |
| Submission evidence | Require the original approved request and baseline digest, a distinct fresh populated export with its own completed receipt and digest, and the Loader-verified immutable archive digest | After approval and before upload | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.RELEASES.VALIDATE_REQUEST | decision | 30 | validate_input | valid->PJT.RELEASES.CHECK_READINESS;invalid->RETURN_ISSUES | PJT.RELEASES.DEFAULT_MODE | stop | Validate the required groups and the task code and mode |
| PJT.RELEASES.VERIFY_PACKAGE | decision | 50 | evaluate_result | valid->PJT.RELEASES.VERIFY_TRANSLATIONS;invalid->RETURN_ISSUES | PJT.RELEASES.CHECK_READINESS | stop | Validate the completed export artifact, native metadata, headers and applicable body checks before resolving any translation links |
| PJT.RELEASES.VALIDATE_CHANGE | decision | 100 | validate_input | valid->PJT.RELEASES.RESOLVE_BASELINE;invalid->RETURN_ISSUES | PJT.RELEASES.SELECT_SCOPE | stop | Validate the requested operation, business fields and current selectors before any export or handoff |
| PJT.RELEASES.CHECK_CANDIDATE | decision | 130 | evaluate_result | valid->PJT.RELEASES.CHANGE_READY;invalid->RETURN_ISSUES | PJT.RELEASES.PLAN_CHANGE | stop | Validate the candidate rows in request order against the bound request and baseline. In Task Hook use the Loader's exact final immutable archive |
| PJT.RELEASES.CHECK_SUBMISSION | decision | 155 | evaluate_result | valid->PJT.RELEASES.SUBMISSION_READY;invalid->RETURN_ISSUES | PJT.RELEASES.SELECT_SCOPE | stop | After import approval, compare every approved row with the distinct verified unfiltered export and verify the original archive. Require the same target and approved profile and a valid reserved write window before Data Loader submission. For a create with zero base rows in either export, apply Zero-row populated exports from Dependency Readiness and block submission when that evidence is missing |

## Business inputs and native columns

Validate these limits on new create and update requests before requesting a baseline, including every row of a create batch. Check the same limits on the final immutable candidate. An over-limit value blocks the change before upload.

See the [saved release and translation lookups](ora_reference_lookups.md#local-lookups) for matching rules and the [defaulting rules](ora_defaulting_rules.md) for omitted values. The skill reads exported translation rows to check for occupied translated Names, protect localized Descriptions, and verify saved results. In a create or update ZIP, the translation CSV contains only its native header.

| Business input or value | Native CSV | Native column | Mapping |
|---|---|---|---|
| Current Name (current_name) or current Number (current_number) | — | — | Request-only selectors that identify the saved release in the populated baseline. |
| Proposed rename (new_name) | — | — | Used only by assisted rename and readback. |
| Base release Name | PJT_PROJECT_RELEASE.csv | ReleaseName | Create requires nonblank Name text of at most 50 characters. Preserve exact case and whitespace. Update uses the selected release's exact saved base Name as its match key. |
| Replacement or create Number (number) | PJT_PROJECT_RELEASE.csv | ReleaseNum | Require nonblank text of at most 30 characters after trimming and uppercasing. Retain punctuation and leading zeros. An update with no replacement Number carries the saved Number forward. |
| Base release Description (description) | PJT_PROJECT_RELEASE.csv | ReleaseDesc | Optional text of at most 1,000 characters. Preserve supplied text. Omission gives a blank cell on create and preserves the saved text on update. An explicit empty string clears the Description and produces an empty quoted cell. |
| Translation parent Name | PJT_PROJECT_RELEASE_TRANSLATION.csv | PJT_PROJECT_RELEASE.ReleaseName | Links the translation row to the release by its exact saved base Name. |
| Translated release Name | PJT_PROJECT_RELEASE_TRANSLATION.csv | ReleaseName | The stored Name for the row's `Language`. It can differ from the base Name. |
| Translated Description | PJT_PROJECT_RELEASE_TRANSLATION.csv | ReleaseDesc | The stored Description for the row's `Language`. |
| Language and source language | PJT_PROJECT_RELEASE_TRANSLATION.csv | Language and SourceLang | The language of the translation row and the language of its source row. |
