# Profile Rating Model FSM preparation and submission

Use this contract for implementing Profile Rating Models. It connects the
existing business intake, native template export, local builder and Core import
routes. It introduces no new Fusion endpoint or submission authority.

## Select the source branch

The task metadata selects `dataloader_import_mode: FSM`, TaskCode
`HRT_MANAGE_PROFILE_RATING_MODELS`. Resolve the project task and its registered
rules before validation or execution. Retain the selected target origin, task,
source branch and source hashes in the project run.

| Source | Preparation and validation |
|---|---|
| Business prompt | Produce a reviewed proposal and normalized requirements JSON through the business-first contract; use the generated-configuration branch. |
| Completed skill intake XLSX or normalized JSON | Validate with `profile_rating_model_requirements.py`; use the generated-configuration branch and FSM builder. The intake XLSX is not an import workbook. |
| Customer spreadsheet | Run `inspect-mapping`, review non-exact mappings, and normalize into the same requirements contract. The helper proposes mappings; it does not automatically convert arbitrary layouts. |
| Native task FSM ZIP containing setup data | Use the shared native-source route and Core's SOURCE_MODE/native_source branch. Preserve server-supported records and explicit update scope; do not rebuild it with the create-only intake builder. |
| Header-only native task ZIP | Use as structural input to the builder with reviewed business requirements; it is not a populated submission. |
| ZIP containing business spreadsheets or other inputs | Inspect members safely and apply the corresponding intake branch. The `.zip` extension alone does not establish native FSM format. |

Inspect archives without executing their contents or accepting unsafe paths.
Unsupported or ambiguous contents require a specific mapping resolution, not
an automatic switch to another loader. Never relabel a failed generated package as native.

Validate `ASM_SETUP_CSV_METADATA.xml`, task identity, native CSV members,
headers, relationships and supported field mapping. This skill has one import
route: native FSM task CSV ZIP through Core Data Loader. Business-object loader
metadata, generic XLSX conversion and alternative import formats are outside
this skill's contract, including for supplied files.

## Resolve the native structural template

This step applies to generated packages. A supplied populated native ZIP follows
its own validation route and does not require an empty-template export.

1. Inspect the selected project's export artifacts for a reusable native task
   template. Require verified provenance for the intended environment, ZIP
   integrity, exactly one native metadata marker identifying this task, the
   builder-supported member/header/XML contract and zero CSV data rows. Record
   its SHA-256. A hash proves identity, not environment provenance. A header-only
   template is expected and is not evidence of missing metadata.
2. If no valid structural source exists, select
   `shared.setup-export.task-level-export`. Complete its catalog support and
   target checks, including `CSVExportImportSupportedFlag=Y` or its declared
   catalog fallback. Carry any recorded readiness override only within its
   original target and scope; do not invent a new waiver.
3. Before export creation, present the exact target, template-only operation and
   request payload under the repository's export approval rule. Reuse existing
   authorization only when it covers this exact operation. Export approval does
   not authorize import. Invoke the shared orchestration once after approval:

   ```sh
   python3 shared/setup-export/task-level-export/scripts/export_setup_task_csv.py \
     --task-code HRT_MANAGE_PROFILE_RATING_MODELS \
     --offering-name "HCM Tool" \
     --functional-area-name "Profile Rating Model Configuration" \
     --project-id <selected-project-id> \
     --template-only --token-cache auto \
     --wait-seconds 300 --poll-interval 15
   ```

   Run from the repository root with the selected environment bound through the
   declared Core authentication context; the project ID alone does not select
   an environment. Exports belong under the selected project's `exports/`.
   Do not use `--data`, export current records for duplicate detection, or call
   the Profile Types skill's task-restricted export wrapper for this task.
4. Let the shared skill create, poll and download the template. Retain its
   ProcessId, result, provenance and hash. Validate the downloaded native XML
   and CSV structure before building. A transport/receipt error is not proof
   that no process was created: reconcile a returned ProcessId through the
   shared result helper with `--template-only`; never replay creation on an
   uncertain result. Preserve nonzero results and diagnostics.

## Normalize and map the business values

Use the normalized requirements contract documented in
[the requirements workbook reference](profile-rating-model-requirements-workbook.md).
Preserve explicit user values and previously approved decisions. Record each
supplied setting's source location and destination field, or its explicit
exclusion with a reason. Resolve material ambiguities before preview. Record
user-skipped business questions as unspecified; do not fabricate answers.

For a completed intake workbook or normalized JSON:

```sh
python3 scripts/profile_rating_model_requirements.py validate \
  --input <reviewed-input.xlsx-or-json> \
  --output <new-validation.json> \
  --normalized-output <new-normalized-requirements.json>
```

Run skill-local commands from this skill directory. For a customer workbook,
first use `inspect-mapping --input <file> --output <new-mapping-review.json>`.
Normalize the confirmed mappings; do not claim the inspector performs that
conversion. Validate the resulting JSON with the same command above.

Then use [intake-to-FSM mapping](fsm-intake-mapping.md) and
`profile_rating_model_fsm.py build --dry-run` with the verified template and its
hash. Only after a successful dry-run, build a new ZIP and mapping report at new
paths. The existing mapping defines grouping keys, parent keys, inherited level
dates, translations and blank surrogate IDs. Preserve native metadata bytes and
empty optional CSV members. Do not hand-guess missing technical fields or copy
another environment's IDs.

The builder supports a defined subset, not arbitrary FSM configuration. Report
unsupported categories, languages, translations, dates or unknown template
shapes as specific mapping limitations; use a separately verified owning-skill
mapping if available. Never silently omit supplied settings, relax validation,
or tell the user to repair Fusion because the local builder lacks support.
Bind source, normalized requirements, template and output hashes in the run
and mapping evidence; record derivations, exclusions and row counts.

## Validate, approve and submit

Continue through `shared.validation.setup-data-validator`, the selected task's
`generated_configuration` rules and Core live preparation. Keep design,
dependency, consumer and supported existing-record checks. Supplied native
sources retain their separate rules. Local builder success does not establish
server acceptance or import permission.

Pass the immutable native ZIP, exact target/task and task context to
`core.data-loader`'s FSM workflow. Core owns live validation, the persistent
session preview, human approval and submission. Do not upload the intake XLSX,
call UCM/import endpoints independently, or add another approval for the same
Core import. Changes to target, scope or bytes require a fresh preview.

Implementation defaults to end-to-end completion. Preparation-only stops at
the reviewed package; explicit submission-only stops after the accepted
receipt. Otherwise return Core's receipt and monitor the same request every
30 seconds for up to 1800 seconds under the skill's status-continuation policy.
Inspect FSM ProcessLog and errors, then perform the declared structured
read-back. Never resubmit to obtain status or repair an uncertain result.

Report template acquisition, local preparation, import acceptance, terminal load
result and saved-value verification separately. Identify the actual failing
stage and route in diagnostics. A successful load with incomplete read-back
coverage is load success with incomplete verification; do not claim all values
or ordering were verified when the read API does not expose them.
