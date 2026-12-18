# Payables lookup-code imports through FSM

Use task-routed FSM for eligible edits to existing lookup codes in view 200.
Code creation is available in Common Set under eligible User or Extensible seeded Payables types.
[Core Apps Common Lookups](parent-patch.md) handles parent text updates.

## Core Data Loader and approval flow

Use [Core Data Loader](../../../../../../core/data-loader/SKILL.md)
with task code AP_MANAGE_PAYABLES_LOOKUPS for preflight, Task Hook validation,
exact-artifact approval, upload, initiation and requested status/diagnostics.
Follow the mandatory [authenticated-account contract](../../references/authenticated-actor.md).
Invoke each selected Core preflight, validation, approved upload/initiation or
status CLI through [guarded_data_loader.py](../../scripts/guarded_data_loader.py)
in a dedicated single-threaded process. The allowlist is `upload_and_initiate`,
`validate_data_load_file` and `get_data_load_info`; retain each native command's
arguments after the guard's command name. Native Task Hook commands remain in
the Core workflow unchanged.

Use the approval workflow supported by the installed Core Data Loader. Check
the native `upload_and_initiate --help` for `--interactive-session`. Use the
[interactive session](#interactive-session) when available. On Core loaders
with native file preflight, use [file-based approval](#file-based-approval).
The same Payables row and target-release rules apply to both.

## Interactive session

Prepare the exact task ZIP, header-only template, complete row review and
independently verified target context before launch. For a code update, keep
the original task data export with that evidence in the selected project's
artifacts or exports. Use the current generated Run Book task context from that
project. For a create-only ZIP, omit the `--lookup-data-export` line below.

```bash
python3 -B pillars/erp/financials/payables/scripts/guarded_data_loader.py \
  --task-code AP_MANAGE_PAYABLES_LOOKUPS --project-id '<selected-project>' \
  --expected-username '<selected-user>' \
  --lookup-template '<task-template.zip>' --lookup-review '<reviewed-fsm-rows.json>' \
  --lookup-data-export '<original-data-export.zip>' \
  --target-context '<selected-target.json>' \
  upload_and_initiate --interactive-session '<exact-fsm.zip>' \
  --task-context 'project/<selected-project>/artifacts/shared/runbook/current/task-context.json' \
  --task-name 'Manage Payables Lookups' --sequence '<selected-sequence>'
```

The guard checks the selected Fusion account and evaluates the exact FSM ZIP
captured by Core in memory. It verifies the task and target before exposing
a passing package review in the `awaiting_task_rules` event. If a check fails,
report every returned issue and restart with corrected evidence or a revised
ZIP after any approved exclusions.

Follow Core's live Task Hook protocol. Evaluate the selected rules, send
`rules`, then `preview`. Use the captured source and package review from the
event as rule evidence. Pass the user's approval to the same session with the
native preview ID. Core retains the reviewed ZIP and rechecks the Run Book
binding at submission. A lost session or changed request needs a new review
and approval. Standalone validation on this Core route returns a validation
report and does not produce a ZIP.

## File-based approval

```bash
python3 pillars/erp/financials/payables/scripts/guarded_data_loader.py \
  --task-code AP_MANAGE_PAYABLES_LOOKUPS --project-id '<selected-project>' \
  upload_and_initiate '<exact-fsm.zip>' \
  --preflight-envelope-output '<project-artifact-directory>/native-preflight.json'
```

Supply `--expected-username` before the command name when an account has already
been selected; initial discovery may omit it. The guard binds the actor before
the native preflight envelope is retained and verifies every explicit or
refreshed token before a business request. Offline-only file validation does
not acquire a token. Approved submission retains Core's target, artifact and
Run Book checks before its first identity request. Core remains responsible
for all authentication, requests, retry rules, native reports and errors.

The guard adds only `authenticatedUsername` and `selectedTaskCode` to Core's
preflight metadata before Core creates its native fingerprint. All original
fields are preserved. Include the emitted account in the existing approval
preview. For approved initiation, the guard reads that native verified envelope,
requires its FSM/Lookups context, and derives the expected account from it.
It also checks the unchanged native Task Hook envelope's task code; Core still
owns its approval, archive integrity, target and Run Book checks. Do not invent
a TaskCode option for the native CLI or construct a replacement Task Hook record.
An older preflight without the actor binding needs preparation and the existing
approval workflow again. Do not modify a retained approved envelope.

Initiation uses the same guard command with Core's
`--approved-preflight-envelope`, `--task-validation-envelope` and approved
execution flag. This preserves the exact artifact and adds no second approval.
Status uses `get_data_load_info` with the retained request ID and selected actor;
retain the task/request association from initiation. The wrapper does not turn
an arbitrary status identifier into proof that it belongs to this task.
Tokens stay in memory; never put them in command arguments. An in-process
`run_client` call can wrap a native explicit-token session in the same gate.
All wrapped public methods are restored after success or failure.

Select the existing implementation project explicitly for every adapter call.
Native envelope/ZIP destinations and diagnostic directories must stay in that
project's artifacts or exports; traversal, symlinked components, existing final
files and conflicting temporary files stop before authentication. The guard
reserves fresh private directories and invokes Core's public writers from held
directory descriptors. Core retains envelope fingerprinting, ZIP bytes, log
formatting and partial-error reports. Existing evidence is never replaced.
Use the actual `Native preflight envelope` path returned by the adapter for
the subsequent Task Hook and approved upload; it includes a fresh run directory.
ZIP validation and status reports likewise return their actual saved paths.
The native `--project-root`, `--review-output-dir` and deprecated inline-output
overrides are not selected; use the adapter project and contained output options.
An initial supplied ZIP may be outside the project; retained approval envelopes
must be single-link regular files within it. Output containment uses the same
trusted-workspace-owner boundary as guarded exports and does not claim to pin
all later Core input reads against a hostile workspace owner. Preserve partial
outputs and report local persistence failures without retrying a remote action.

Do not directly invoke a Shared import CLI, engine or import endpoint. For
template/spec evidence, current-data baselines or post-import reconciliation,
follow the [guarded export contract](../../references/guarded-task-exports.md)
with the selected environment, `--task-code AP_MANAGE_PAYABLES_LOOKUPS` and
explicit `--project-id`; use `--data` only when current setup data is requested.

This route accepts a validated task CSV ZIP; it does not convert JSON to FSM
CSV. If no suitable ZIP or current task schema is available, request the
package or arrange a separate export or preparation step. Do not manufacture
CSV columns from REST field names or mark an unvalidated package import-ready.

## Target and export evidence

The invoking Core Data Loader workflow owns preflight and delegates this
task-specific review through its Task Hook. Generic ZIP inspection alone does
not perform CSV or evidence qualification.
Record the selected Fusion environment name, trusted HTTPS origin, task code,
and applicable release separately from the authentication profile used to log
in. Compare package/export metadata with that selected context. Do not infer an
environment mapping by stripping a login-profile suffix or let package metadata
choose its own trusted target. The origin contains no path, query or fragment.

For code updates, use a fresh exact-task data export from the selected target
that contains all affected base code rows. Record its export process ID,
successful result, acquisition time and archive SHA-256. A
template-only export supplies structure. If a data export omits the parent,
verify the existing parent through an authoritative target read. The parent
read establishes identity, seeding and configuration for a child-only change.
Match the task, entities, paths, headers, datatypes and relationships required
by the actual export contract. Generated sequence values need only satisfy
their documented constraints; they do not have to match an unrelated export.

Before reviewing the ZIP, obtain the current environment and exact FSM release
from authoritative target evidence. A separate, fresh task data export from
the selected environment can supply the release in `ProcessRelease`. Record
the source in the workflow evidence and stop if the current release cannot
be verified. For this import route, compare the candidate ZIP and header-only
template independently with that context. Cross-environment or cross-release
migration requires a workflow that establishes compatibility.

Bind preflight evidence to the independently selected context, the exact package
and baseline hashes, and the current request. Parse evidence times as
timezone-aware timestamps and compare them in UTC. Reject malformed, timezone-free
or future times. Apply the active workflow's stated freshness policy; if none
qualifies supplied captures, obtain current evidence in the selected run rather
than inventing a time-to-live. Recheck the baseline when intervening changes or
changed request/package bytes invalidate it. Authentication success and an
archive hash alone do not prove environment identity or freshness.

## Check whether FSM can update the existing code

Before collecting CSV values for a code update, find exactly one base code row
in the original Manage Payables Lookups data export for the selected environment
and release. Match the lookup type, view 200, code and reference set. Supply the
exported `LastUpdatedBy` in `currentResource.LastUpdatedBy`. A REST GET or UI read
can supply other current values for a code the export returned.

If `LastUpdatedBy` is `SEED_DATA_FROM_APPLICATION`, block the FSM update at
every configuration level. If the export omits the exact code or its last
updater cannot be verified, report what is missing and block before building
an import row.
For any eligible code-only change, keep both lookup-type CSVs header-only.

Tell the user to open **Setup and Maintenance → Financials → Payables →
Manage Payables Lookups**, find the exact lookup type, code and reference set,
and change the requested field there if it is editable. Explain any locked
field. For a specifically requested translation, use the lookup code table's
translation option if available. This is a manual UI option for eligible
fields.

See Oracle's [FSM CSV import and export documentation](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
and [Overview of Lookups](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/overview-of-lookups.html#configuration-level)
for CSV handling, configuration levels, and translation editing.

## Normalize and check the intended change

Use current, authoritative target evidence. For the parent, supply complete
exact Generic GET pages or an explicitly normalized single parent record from
an authoritative task read/export as a one-row collection. Preserve evidence
provenance separately. The parent record needs LookupType, ViewApplicationId,
ApplicationId, ApplicationShortName, CustomizationLevel and CreatedBy.
The accepted seed marker is `SEED_DATA_FROM_APPLICATION` on the current
parent, independent of the export's LastUpdatedBy. If the supplied source does
not expose a required value, resolve it from an authoritative target source.

Use one preview per intended row. This describes the logical business change,
with field names independent of the actual FSM header names.

- Use `operation` of `create` or `update`, `resource` of `code`,
  and `targetKey` with LookupType and numeric ViewApplicationId 200. Code keys
  also include LookupCode and numeric SetId. Use SetId `0` for a new code
  and reject a different requested set. For edits, use the current SetId
  from authoritative target evidence. Reference Data Set is read-only.
- Put requested business fields in `body`. Use JSON null for an explicit clear
  of a nullable field, YYYY-MM-DD for dates, Y/N for EnabledFlag, and a JSON
  integer or null for DisplaySequence. An existing lookup code's Description
  can also be cleared with an explicit empty string.
- For code edits, `currentResource` holds the same full code identity and each
  requested before-value. Capture both active dates if either changes. For
  Extensible changes to Enabled or an active date, supply `uiAccess` with the
  selected account's current edit controls for the exact code and reference
  set. Each changed field must be editable. A disabled control or missing UI
  evidence blocks the change. Code `CreatedBy` is not required for edit
  eligibility. If the export omits the code, use the UI for a manual edit on
  eligible fields. For an exported code, qualify the exact identity and
  current values and apply the CSV cell preservation rules below.
- For code creation, supply `uniquenessEvidence` with `complete: true`,
  `query` equal to the exact full `targetKey`, and an empty `matches` list.
  Verify that no row matches the lookup type, view, code and reference set
  using a source with complete visibility for that key. A filtered or empty
  Generic child response or an omitted export row is insufficient. Use the
  task UI or another authoritative target read when necessary.
- Run the [local policy checker](../SKILL.md#resolve-evidence-and-validate-the-change).
  Use its explicit create defaults and validated body digest. Apply
  `csv_defaults` to the new code row when building the ZIP. Keep those
  technical values in `retainedCells`. Treat a no-op as no import.
  Do not change or weaken the operation to pass a check.

## Preflight and package review

1. Verify current task CSV import support and the selected project's Run Book.
   Use the current task CSV specification/template for actual CSV names,
   paths, headers, datatypes, parent/child and translation structure,
   audit-field handling, defaults and blank-cell effects.
2. Verify the proposed full-row effects against the live baseline and request.
   A supplied archive has the same requirements. Reject incidental rows,
   duplicate row identities, unrequested differences, updates to codes missing
   from the export, and an existing key on create. Reconcile each logical row with
   its policy receipt and validate every populated member, including
   translations. Preserve each unrequested code value, the reference set and
   module. Use current target values when an export omits a header.
3. Keep every required CSV member and its exact heading row. Keep the
   lookup-type and lookup-type translation CSVs header-only in every FSM ZIP.
   Bind each child row to the verified existing LookupType and view 200 using
   the code CSV's own key columns and the task's set/language contract.
   Reject any populated parent or parent-translation row, including in a
   supplied ZIP. Preserve the candidate until the user approves any exclusions.
   If the task format cannot be verified to accept the child-only package,
   report that specific blocker before approval.
   Safely inspect the ZIP for traversal, absolute paths, duplicate entries
   and corruption. A package with an unknown mapping, row effect, or evidence
   source is blocked before approval.
4. Complete Core Data Loader source/API preflight and the native Task Hook
   review for the final immutable ZIP through the installed approval workflow.
   In the Task Hook design rule, compare all final row effects with the
   validated operations and bind the evidence
   to the exact ZIP digest. Present the task, environment, identities,
   before-values, changes and artifact SHA-256 for Core's exact-artifact approval.

## Check the final ZIP and report every blocked record

Use [check_fsm_package.py](../scripts/check_fsm_package.py) as part of the
Task Hook design rule. The interactive adapter runs it on Core's captured ZIP.
On the file-based route, run it after Core produces the final immutable ZIP.
Use the selected task's header-only template and an
unfiltered review of the requested rows. Use the authoritative target
and importer evidence already qualified for that exact task and account.
For a create-only ZIP, omit the `--data-export` line below.

```bash
python3 pillars/erp/financials/payables/manage-payables-lookups/scripts/check_fsm_package.py \
  --archive '<final-fsm.zip>' --template '<task-template.zip>' \
  --data-export '<original-data-export.zip>' \
  --review '<reviewed-fsm-rows.json>' --target-context '<selected-target.json>'
```

The review JSON has a `rows` array. The separate target context JSON has
`environment` and `release` from the verified current Fusion target.
For code updates, use the completed task data export from the selected
environment and release. The review records its SHA-256 separately from the
candidate and template.
The template and candidate must identify `AP_MANAGE_PAYABLES_LOOKUPS` as the
native FSM task. Each must match the verified `ProcessEnv` and
`ProcessRelease`. If either ZIP differs, obtain a current template from the
selected environment and rebuild the candidate before approval.
For each intended CSV row provide `file`
and `record` (a one-based data record number, excluding the header). Each
primary row also provides the normalized `preview`, `parentPages` and
`uiAccess` with `operationAllowed` and `editableFields` qualified from
current Manage Payables Lookups controls and the selected account's privileges.
Use the UI evidence for the exact code and reference set in this review row.
For code rows provide the exact `setCode` in the review. Use `COMMON` for new
codes and existing codes whose current SetId is `0`. For existing codes in
another set, obtain the exact code for that set from authoritative target
evidence and supply it as `currentResource.SetCode`. The row and any translation
must carry the same set code. Block a mismatch and report the affected records.
Changing SetCode can insert a second row and leave the existing Common Set row
in place.
For changes to Meaning or Description on an existing code, use the original
data export's translation CSV to find the saved languages for the exact type,
view, code, and set. If you cannot verify them, ask for a fresh export.

When there are several saved languages, ask which language the user wants to
change or whether they want a shared change across all languages. Record the
choice as the exact Fusion language code in `textLanguage`. Use `all` only
when the user explicitly requests a shared change. The legacy
`meaningLanguage` field is also accepted. Record the reviewed language in
`language`. This field identifies the row context. It does not establish the
user's choice. When there is only one saved language and the request omits
the language, use the verified saved language.

FSM can overwrite a translation that the ZIP omits. For an edit to one
language, identify the unique exported row whose Language matches SourceLang
and whose text matches the exported base code. If the user selected that
source language, review the current code in that language, apply only the
requested fields in the base code and selected translation rows, and copy
all other rows for the same code and set from
`FUN_APP_GENERIC_LOOKUP_TRANSLATION.csv` unchanged. Include blank cells and
SourceLang. Keep both parent CSVs header-only. Show the selected language and
which translations will be preserved. Stop before approval and request a
fresh export if the source or any saved translation cannot be verified.

For a language other than the verified source, direct the user to the
translation option in the Manage Payables Lookups UI if they can edit it.
For a shared change, show the affected languages and verify them after import.

Use `scripts/prepare_meaning_translations.py` to build the translation CSV
for one code. Pass `--data-export`, `--target-context`, `--lookup-type`,
`--lookup-code`, `--set-code`, and the selected `--language`. Pass
`--meaning`, `--description`, or both, according to the requested fields.
Pass an empty string for `--description` to clear it. For a batch, combine
the generated data rows under one translation CSV header. Review the complete
base and translation CSVs before approval.

For each translation row, include its CSV row number and related primary
row number in the review as `record` and `primaryRecord`. For a change
to one language, the checker compares the edited row and all preserved
rows with the original export. Other translation reviews use the primary
row's operation, intended text, and language.

### Verified Payables modules

Use only these exact module key and type pairs.

- **Payables** (`AP`, `APPLICATION`)
- **Invoices** (`FinApInvCore`, `LBA`)
- **Invoice Setup** (`FinApInvSetupCore`, `LBA`)
- **Payments** (`FinApPmtCore`, `LBA`)
- **Payment Setup** (`FinApPmtSetupCore`, `LBA`)
- **Reports** (`FinApReportsCore`, `LBA`)
- **Shared** (`FinApSharedCore`, `LBA`)
- **Shared Setup** (`FinApSharedSetupCore`, `LBA`)

Resolve the ID using the verified key and type in the target environment's
taxonomy. Retain the current module and compare the resolved ID with the
current parent or code module evidence. Use the verified parent module for
new codes and when an existing code does not expose a separate module ID.
When an existing code has a distinct module ID, verify that it also matches
an allowed module. For each primary CSV row, supply `moduleEvidence` with
`ModuleKey`, `ModuleType`, `ModuleId`, and a nonblank `source` reference
to the exact current taxonomy record. Qualify that evidence against the
selected target before using it in the package review. Compare every
populated review row's module key, type and ID with that evidence. Code
translation records inherit the primary record's verified module. Module
changes and module types such as `PAGE` are outside this task.

For code and translation rows, supply `retainedCells` with the explicit
serialized values of every CSV field outside the requested change. On updates,
populate `currentResource` separately from the proposed CSV using the
authoritative current code. Include each unrequested non-audit content column,
including Tag, the descriptive flexfield category and attributes, and the code
flags present in the task template. Normalize an explicit current null to JSON
null or the known empty CSV string. The checker requires each value and compares
it independently of the proposed `retainedCells`. Unknown values block the row
and are reported by field. Audit values use the verified import contract.
Identity and module continue to use their dedicated checks.

For a populated translation CSV row outside the single-language lookup text flow, include the
authoritative `currentTranslation` with the same LookupType, ViewApplicationId, LookupCode,
numeric SetId and Language. Include the current values of all untouched
non-audit content fields, including SourceLang. The base code's text is
insufficient evidence for a separate translation. On creates, use verified
importer/default values for omitted fields. Write `ChangeSinceLastRefresh=N`
in `FUN_APP_GENERIC_LOOKUP.csv` for every new code. The checker rejects a
supplied create ZIP whose value is blank or differs from `N`. For an
existing code, preserve the current flag. Write an empty CSV cell for a
requested Description clear. The standard field and
UI validations apply. Use `verifiedClearFields` for other requested clears
with confirmed importer semantics. If the request omits Description, preserve
its current value. The Payables export uses YYYY/MM/DD in the CSV active
date columns.

Present every blocked record with its lookup type, code and set when available,
the field or operation it attempted, and an explanation of what the user can
change. For a mixed request, show both the eligible and blocked records and
pause the whole import. Keep the original request and archive intact. Ask
which specific blocked records the user authorizes excluding. After explicit
approval, record the excluded identities and reasons, make a separate revised
candidate, and run the full review again. Approval to exclude rows does not
approve importing the revised ZIP. This rule applies to no-op, ambiguous,
unsupported, and invalid rows, to supplied archives, and to scope changes.
Do not use a rule waiver to let a blocked row or a shortened candidate proceed.

For file-based approval, include the passing checker receipt as
`finalData.payablesPackageReview` and the same independently verified target
context as `finalData.payablesTargetContext` in the native Task Hook preview.
The guarded Data Loader checks the receipt format and exact archive hash. It
also checks the release against the approved context and the environment
against Core's approved preflight target. Earlier receipts require a fresh
review and approval. Return the sanitized findings in the user's terms and
keep protected evidence in the selected workflow's evidence storage.

## Submit once, then reconcile

For an interactive load, submit through the same Core session that displayed
the approved preview. For a file-based load, use Core's Task Hook
approval/archive-verification outputs and approved-preflight entry point.
Verify only approval-bound artifact integrity, environment, Run Book
context and Task Hook envelope. Do not rebuild, reconvert, refresh live metadata,
repeat reference checks or rerun task rules after approval. Changed bytes or
context require fresh validation and approval before any upload.

Core owns upload, initiation, its permitted recovery behavior and the returned
content/request identifiers. Preserve its native result and report. Never repeat
an uncertain submission; reconcile the original request through Core before
proposing another approved action. Accepted initiation ends that load request.

When the user or active workflow separately selects status or verification, use
Core's status/diagnostic route for the retained Data Loader request. Bind its
returned FSM process identity before any further declared process-log helper.
Do not confuse a Data Loader request ID with an FSM process ID, or resubmit to
resume polling. On a polling timeout, retain the last status, elapsed wait,
environment, task and request/process IDs and report the owner's resume path.

Retrieve ProcessLog on success or failure, inspect row errors/warnings and
partial effects, and verify each exact affected row and its requested values through an
authoritative post-import source. Use an explicitly requested fresh task data
export when Generic GET visibility cannot establish the saved rows; a successful
import status or an empty REST collection alone is not saved-value verification.
Do not repeat the import just because Generic GET still shows no codes.

After a single-language lookup text import completes, get a fresh Manage Payables Lookups
data export. Run the same `check_fsm_package.py` command with the approved ZIP,
template, review, target context and original data export, plus
`--readback '<post-import-data-export.zip>'`. Use `readbackStatus` to report
whether the saved text and every other language's business fields matched.
Report the languages and fields if anything differs or cannot be verified.

Evaluate the documented process status and object/row diagnostics separately
from a status-only request's HTTP success or exit code. For persistence evidence,
require the independent readback request/export to begin after the successful
import completed. Bind import completion, readback completion and acquisition
times to their process/request IDs, selected target/task and artifact hashes;
invalid chronology cannot establish persistence. Compare every requested value
with both the approved ZIP and fresh saved state, plus all unrequested business
values that the submitted full rows must preserve. Report mismatches and partial
results explicitly. A fresh authoritative GET can supply readback when it exposes
the exact rows and fields; otherwise use the fresh task export selected above.
Document which source was used and do not present a GET as an exported archive.

For a requested Description clear, confirm that the approved CSV cell is
empty and that the exact saved code and language have a present Description
field that is null in GET or empty in GET or the export. A populated saved
Description means the clear did not take effect. If the row or Description
field is missing, report the clear as unverified. Report this separately from
FSM process success.

Persist the route, catalog/package validation, approved archive hash, sanitized
process/status identifiers, errors, verification and safe resume stage in the
project. Keep credentials, encoded archives and protected server bodies out of
durable reports. Use the retained import result and verification evidence to resolve failures.
