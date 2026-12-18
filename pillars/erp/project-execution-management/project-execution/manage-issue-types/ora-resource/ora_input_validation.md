# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Requested action | Validation, template export, create or supported update preparation or import, or independent readback | Report missing intent | Ask which supported action is intended | Every request | |
| Proposed issue type | Name and From Date, with optional Description and To Date | Report each missing required field | Ask for the intended effective start date and suggest today's date without assuming it | Proposed create | |
| Native template | One task-level FSM CSV template ZIP | Report missing artifact | Use the selected project's existing template or the explicit template export route | Template inspection | |
| Import baseline | Complete, fresh, populated export for this task, target and intended language | Block preparation and import | Use Task Level Export on the exact task and retain the receipt | Package preparation, import or readback | |
| Import source | One issue type from JSON or a native task ZIP | Report the missing business values or source | Supply a single intended issue type | Package preparation or import | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Name | Require nonblank text valid for native FSM XML. Preserve spelling and whitespace. | Proposed create | |
| Description | If supplied, require nonblank text valid for native FSM XML. Preserve the original text. | Proposed create | |
| Effective dates | Require a real calendar date in YYYY-MM-DD form for each supplied date. | Proposed create | |
| Update | Require the exact saved Name and exactly one change to Description, From Date, or To Date. Use text for a Description replacement, a calendar date in YYYY-MM-DD form for a date change, or an empty string for an explicit Description or To Date clear. | Proposed update | |
| Request shape | Require exactly one record in the issue_types array for preparation. Report unknown fields and scope-changing values. | Business-input validation | |
| Native ZIP inventory | Require the task metadata and two exact root CSV members listed below. Reject duplicate or surplus members and populated templates. | Template inspection | |
| Import ZIP inventory | Require the same three regular files at the ZIP root, populated base and translation members, and completed native task export metadata for the selected target and release. Ignore macOS archive metadata as Data Loader does. Verify the exact ordered field mapping and headers. | Package preparation, preflight and independent readback | |
| Translation rows | Language identifies the language of the row. SourceLang identifies its source language. For a new create ZIP, require one display-language row with an exact parent reference and XML-safe values. Reject the ZIP if SourceLang differs from the verified display-language code. | New create ZIP preflight | |

Before publishing a prepared ZIP, parse both generated CSV members with the
same local reader used at preflight. Fusion FSM determines business field
length limits, date ordering, and acceptance of the supplied translation values.

| Member | Exact CSV headers or metadata content |
| --- | --- |
| `ASM_SETUP_CSV_METADATA.xml` | Completed export metadata for exact object type `TASK` and code `PJE_MANAGE_ISSUE_TYPES`, with the Project Issue Type base and translation structures |
| `PJE_PROJECT_ISSUE_TYPE.csv` | `Name,Description,EndDateActive,StartDateActive,EnterpriseId` |
| `PJE_PROJECT_ISSUE_TYPE_TRANSLATION.csv` | `PJE_PROJECT_ISSUE_TYPE.Name,Description,Language,Name,SourceLang` |

For a template, the CSVs contain only the headers above. For an import, both
CSVs contain data rows after those headers.

## Local validation commands

Use the task-local [validator](../scripts/validate_issue_types.py) from the skill
folder. Pass one UTF-8 JSON object on standard input to the request check. Use
the active project directory for `$project_root` in file commands. Stage any
ZIP from outside that project inside it before passing the path to the tool.

```sh
python3 scripts/validate_issue_types.py request < "$request_json"
python3 scripts/validate_issue_types.py template --project-root "$project_root" "$template_zip"
```

Example create request:

```json
{"operation":"validate-create","name":"Delivery Risk","from_date":"2027-01-15"}
```

## Native import package

Run the task-local [FSM tool](../scripts/prepare_fsm_import.py) using the
verified baseline, environment short name and release from Task Level Export.
Use `--language` when needed to identify the already verified display language.
Pass the active project root to all three commands. Choose a new output ZIP
path in an existing directory inside that project.

```sh
python3 scripts/prepare_fsm_import.py --project-root "$project_root" --baseline "$baseline_zip" --target "$target" --release "$release" prepare --output "$import_zip" < "$request_json"
python3 scripts/prepare_fsm_import.py --project-root "$project_root" --baseline "$baseline_zip" --target "$target" --release "$release" check "$import_zip"
python3 scripts/prepare_fsm_import.py --project-root "$project_root" --baseline "$baseline_zip" --target "$target" --release "$release" readback "$import_zip" "$readback_zip"
```

For `prepare`, use one record in `issue_types`. Use calendar dates
in YYYY-MM-DD form. The tool serializes native dates as YYYY/MM/DD and preserves
the export metadata bytes. For a create, omit unused optional fields. An
import ZIP carries only the required display-language
row. The readback command can still compare retained historical packages
against their saved exports.

```json
{"issue_types":[{"name":"Delivery Risk","from_date":"2027-01-15","description":"Delivery requires review."}]}
```

For a supported update, use `validate-update` for the business request check
and add `--operation update` before `prepare`, `check`, or `readback`. Use the
exact saved name, one changed field, and the same baseline throughout. Omitted
fields preserve saved values. Use an empty string for an explicit Description or
To Date clear. A From Date change always requires a date.

```json
{"issue_types":[{"name":"Delivery Risk","to_date":""}]}
```

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJE.IT.CHECK_INPUT | decision | 30 | validate_input | valid->PJE.IT.CHECK_OMISSIONS;invalid->PJE.IT.RETURN_ISSUES | PJE.IT.CHECK_CONTEXT | stop | Run the applicable task-local command. During preparation, verify that the local CSV reader can parse the generated members before publication. At the Data Loader Task Hook, run check on the exact final artifact against the same verified baseline and confirm its digest. Return each row finding before approval. |
