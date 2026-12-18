---
task_code: "CUSTOM_MANAGE_USER_GROUPS"
task_name: "Manage User Groups"
parent_skill_id: "hcm.learning-management.learning-audience"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Audience"
functional_area_code: "ORA_LEARNING_AUDIENCE"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "learningOrganizations"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage User Groups

## FA pod release support

User-supplied release/build remains optional intake context. Before pod-specific
guidance or live work, apply the owning skill's automatic Environment Information
lookup and canonical REST/release map. Optional release/build wording below refers to business intake; the technical
support check still precedes pod-specific guidance and live operations.

## Creation choices and processing follow-up

Follow [User Group decisions and processing](references/user-group-decisions-and-processing.md) for explicit empty-participant choices, product-rule title uniqueness and approved Reconcile User Groups processing after verified successful creation/update. Include the conditional ESS job in the original approval preview, then automatically submit once after successful setup with manager or participant criteria. Use the established parameter-free EarHcmEss payload and default scope; preserve the request ID for polling.

## Setup Task Metadata

- Task name: `Manage User Groups`
- Task code: `CUSTOM_MANAGE_USER_GROUPS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `learningOrganizations`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review.

## Post-upload navigation

After a Manage User Groups upload and initiation succeed, append this clickable
link after the unchanged core Data Loader initiation report. This user-requested
task-specific addition supplements core's report-only output. Include it again
after the final successful-load report:

Use link label **Open Manage User Groups** with target
`{restBaseUrl}/fscmUI/redwood/learning-resources/main/manage-user-groups`.

Resolve `{restBaseUrl}` from the active Fusion target bound to that submission
and remove any trailing slash. Use that same target if configuration changes
while monitoring; never hardcode a tenant hostname. This opens the User Groups
list page. Tell the user to search for the submitted group title; for multiple
groups, show the submitted titles with one link per target.

The list link needs no generated Group ID or Group Number. Keep the reported
load status accurate while processing continues, and distinguish loader success
from independent membership verification. Provide a record-specific link only
when its navigation contract and generated identity are verified. Displaying
the link does not require opening a browser or making another Fusion request.

## Redwood creation UI

The New User Group form has the following fields and sections. Validate
payload mappings against the declared contract and current resource metadata.

| UI field or section | Skill handling |
|---|---|
| Title | Marked Required; collect a title for PM creation intake and map it to `title` |
| Description | No Required marker is shown; map a supplied value to `description` |
| Administrator Visibility | Marked Required; maps to `visibilityAdministrator`. Apply the PM-requested Open default when unspecified; the screenshot itself shows no selected default |
| User group manager | Separate manager table and Add action; preserve explicitly supplied entries under `managerCriteria`. Always include the verified logged-in creator alongside supplied managers |
| Participant selection rule | Optional, separate participant rule table and Add menu; preserve supplied entries under `participantCriteria`. Rule choices use the supplied LOV contract in reference lookups |

This creation view shows one visibility control. Keep `visibilityESS` internal
and exclude response-only Meaning fields from PM intake. The participant Add
menu is closed, so the screenshot does not enumerate its choices. A displayed
Person Number is identity context: resolve it through the person-number branch
before mapping the returned PersonId to `sourceId`. Always include the verified logged-in creator alongside supplied managers through the
[manager default policy](ora-resource/ora_defaulting_rules.md). Preserve explicitly
supplied managers and show derived managers in the load preview.

## Download a fill-in spreadsheet

The template also includes a Changes tab for existing groups. Choose Add or
Remove, Manager or Participant, and the existing Group Number or Group ID.
Add manager rows identify one person; Participant Add also supports Selection
Method and Details for lists and Analysis. Use the
[Changes workbook mapping](references/changes-workbook-mapping.md) after resolution.
Remove rows identify either one person or the
exact Criterion ID. Use a separate workbook submission for creation and changes.
`read` returns `requires_live_resolution` and `change_requests` for maintenance;
route these through the existing add/removal workflow and manager safeguards
before the exact Data Loader preview. Blank Changes tabs preserve creation intake.

### Participant rule options from Fusion

When the user explicitly asks to populate spreadsheet choices from the
Participant Selection Rule LOV, select a read-only option-discovery operation
for `ORA_WLF_ORG_PER_CRITERIA_TYPE`. Use the user-supplied target's observed
`/hcmRestApi/rest/{observedRuntimeContext}/learningLookupsLOV` route and exact
`findByLookupTypeAndContext;lookupType=ORA_WLF_ORG_PER_CRITERIA_TYPE` finder
through `core.fusion-api.rest-api-client`, with `REST-Framework-Version: 9`.
Before the call, verify the supplied HTTPS origin against the configured target,
retain the selected task context, and prepare private response storage plus a
sanitized read-operation audit. The shared client owns authentication and
privilege enforcement. Follow only same-resource, same-target pagination.
Complete and inspect the response before constructing the dropdown; a denied,
partial or malformed response is not an empty option list. Retain exact returned
codes and display labels as private, target-bound template evidence. Do not
infer a non-person identity provider or final sourceId from an LOV label.

The bundled template's standard Oracle choices are recorded in
[`scripts/participant_options.json`](scripts/participant_options.json), verified
from a complete six-item response . This reference contains only
standard lookup codes, labels and descriptions; tenant links and response
identities remain in private evidence. The workbook builder and reader share
this reference. A refresh that changes choices must update both the reference
and bundled template, using the complete response rather than guessed options.

This user-requested lookup is the independent GET route described by
`core/data-loader/references/task-rule-registry-execution.md`, not task-validation
or permission to create groups. Existing create readiness, reference resolution,
defaulting and submission gates still apply to a completed workbook.

For a request to download a spreadsheet to fill in Manage User Groups data,
publish the bundled Excel intake template through
[`scripts/user_group_intake.py`](scripts/user_group_intake.py):

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/user_group_intake.py \
  write-spreadsheet --output-dir "<new-private-download-directory>" --dry-run
```

Review the local path preflight, then repeat without `--dry-run` and return a
clickable link to the resulting `manage-user-groups-template.xlsx`. Choose a new
directory under the user's Downloads automatically when available. Never
overwrite an existing filled workbook. Blank-template publication is local and
does not require Fusion login, live loader metadata or a creation-ready registry.

| Sheet | Fields and use |
|---|---|
| Groups | Group Key, Title, Description, Administrator Visibility. One group per row; key and title required. Blank visibility defaults to Open |
| Manager | Group Key, Person ID, Name, Person Number, Work Email, Username. One manager per row; fill one or more identity columns. Optional additional managers; always include the verified logged-in creator |
| Participant | Group Key, Selection Method, Details. Optional participant people or rules; Selection Method retains the six verified LOV choices |
| Examples | Synthetic worked examples with the same headers as each input sheet; reference only, never imported |
| Instructions | Field guidance, identity resolution, defaults and return instructions |

Group Key links Groups, Manager and Participant. It is a user-chosen text label,
not a Fusion ID. Keep it with each row when sorting. Role comes from the sheet;
there is no Role dropdown and no Manager Selection Method or Details column.

A manager can have one or more populated identity columns. Preserve identifiers
as text, including leading zeros and long IDs. Require at least one per populated
row. Intake retains multiple values in `member["person"]["alternatives"]`, ordered
Person ID, Name, Person Number, Work Email, Username. Pass the entire `person`
object to `scripts/person_lookup.py`, not just its first alternative.
The adapter skips blanks and advances only after a complete no-match result.
Stop at the first verified match; later columns are not queried or cross-checked.
Name uses partial_name discovery and explicit candidate selection even for one
candidate; pause for selection rather than falling through. Ambiguity, invalid
input, incomplete reads, authentication/service errors and failed identity
reverification stop resolution. If every alternative has no match, report the
original Manager sheet and row. Email still requires PersonId reverification.
For example, an unmatched Person ID followed by a matching Work Email resolves
by email and does not query the populated Username. Lookup attempts identify
which column resolved the manager; only the verified PersonId reaches the loader.

The Examples tab demonstrates each manager identity column, a sample group,
and the six participant methods.
Copy only desired example rows into the matching input sheets and replace all
synthetic values. Editing Examples alone does not request a load. The reader
ignores Examples and Instructions as intake, while retaining workbook safety
checks. Actual input sheets start empty.

Previously downloaded Groups/Members workbooks remain readable with their
original Role, identifier and rule semantics. Do not combine legacy Members
with Manager/Participant sheets in one workbook. The following participant
Details rules apply on Participant in the new layout and Members in legacy files.

| Participant Selection Method | What to fill in |
|---|---|
| Person | Details: one person's name, ID, person number, work email or Username. Confirm the identifier type before lookup if it is not already explicit |
| Person number list | Details: person numbers separated by newlines, commas or semicolons, or `file:<exact filename>` for a chat attachment. Resolve each as person_number and create a separate Person participant criterion |
| Person work email list | Details: work email addresses separated by newlines, commas or semicolons, or `file:<exact filename>` for a chat attachment. Resolve each as email and create a separate Person participant criterion |
| Worker assignments filtered list (`ORA_HCM_LIST`) | Details: one or more existing filtered list names separated by commas. Each matched Name also becomes that rule's Rule Name |
| Learning assignments filtered list (`ORA_LEARNING_RECORD_LIST`) | Details: one or more existing filtered list names separated by commas. Each matched Name also becomes that rule's Rule Name |
| Analysis report criteria | Details: exact report name. It maps to reportName with sourceType ORA_ANALYSIS |

These details capture the user's intended rule. A lookup choice does not
establish the rule's final identity or payload. Managers use the explicit identity columns above. Participant Details applies
to the selected method. For the current Participant sheet, derive each filtered-list
Rule Name from that list's matched Name; there is no separate input field.
Previously downloaded workbooks with an explicit Rule Name retain their original
input semantics. Do not use either name as `sourceId`.

For either filtered-list method, split Details on commas, trim each name, and
reject empty entries, trailing commas, or controls. Each
name becomes a separate participant criterion input with its own derived Rule Name,
Group Key, Selection Method, and Participant sheet/row provenance plus a one-based entry
index. Do not silently merge or deduplicate names. After the workbook is
submitted, validate each expanded name against the matching target hcmLists
finder described in ora_reference_lookups.md. Require complete pagination,
exact one-name match in the correct Subscriber/ObjectName scope, Active `Y`,
and a valid ListId. Retain ListId as lookup evidence; map it to criterion `sourceId` through the v1 source-backed helper,
then validate the current loader schema. A missing, inactive, duplicate, denied, or incomplete match blocks
preparation of the affected filtered-list criteria. For a name absent from a
complete successful response, notify the user and offer **Correct the name**,
**Exclude this name**, or **Stop** as described in
[Missing filtered-list names](ora-resource/ora_reference_lookups.md#missing-filtered-list-names).
Exclude only explicitly authorized entries, retain other entries in the same
cell, and show the exclusions in the revised load preview.

A supplied `participantCriteria` read-back example from another environment
shows a Learning assignments filtered list criterion with
`sourceType: ORA_LEARNING_RECORD_LIST`, decimal-string `sourceId`, and
`sourceDisplayName`. Treat its IDs and display name as examples only. The
example alone does not establish the mapping. The v1 source contract now
establishes sourceId=ListId; use fresh target-bound identity evidence
and the live loader contract before constructing a load row. Do not include
returned `criteriaId`, creator fields, meanings, or `@context` in a create row.

### Expand person lists from inline values or chat files

For Participant **Person number list** (`ORA_PERSON_LIST`) and **Person work
email list** (`ORA_PERSON_EMAIL_LIST`), Details supports two input modes:

- Inline values: split on newline (including CRLF), comma or semicolon and trim
  surrounding whitespace. Do not split on spaces, drop blank entries or guess
  a different identifier type. Empty, repeated or trailing separators require
  correction.
- Chat file: enter `file:<exact filename>`, for example `file:people.csv`, and
  attach that file in chat. Register its private local path with the reader's
  repeatable `--attachment` option. The filename must match exactly one
  registered basename. Missing or ambiguous names block intake. Do not accept
  paths or URLs in Details, search directories, or read an unregistered file.

Use one mode per cell; different Participant rows may use different modes. Both
routes preserve leading zeros and exact email letter case. Attachment formats
are UTF-8 `.txt` with one value per line, or one-column `.csv` / `.xlsx` with
the required header `Person Number` for person numbers or `Work Email` for work
emails. An XLSX attachment must contain exactly one worksheet and store its
identifiers as text. Reject formulas, extra columns/sheets, wrong headers,
invalid values and blank entries; a final TXT newline is only a line terminator.
Do not try to recover digits from numeric XLSX cells. Enforce 10 MiB per file,
at most 100 registered attachments and 50 MiB total registered file bytes,
and the cumulative limit of 10,000 expanded person references.

Each entry becomes a typed `members` record with the original group and
participant role. Retain workbook checksum, original sheet and row, selected list method,
attachment filename and checksum when applicable, file sheet/row or line,
and one-based entry index in provenance. Each entry has a distinct row reference,
even when repeated; never silently deduplicate or skip an input. Attachment
content changes invalidate its prior resolution references. Resolve every entry
individually through the declared Audience person workflow on the active target.
Work-email resolution retains its exact match and fresh PersonId verification
requirements.

After complete resolution and duplicate correction, use the native
[participant person attachments](references/participant-person-attachments.md)
flow. Keep one `participantCriteria` row with the selected `ORA_PERSON_LIST` or
`ORA_PERSON_EMAIL_LIST` and one FILE attachment beneath it, in the same Data
Loader source as the group and managers. Do not expand a selected list into
individual ORA_PERSON rules. New attachment rows omit `AttachedDocumentId` so
Fusion generates it; retain `criteriaId` on both rows for loader linkage.
The parser's expanded members are identity-validation
inputs; preserve their original grouping and provenance. Missing native attachment
metadata blocks this flow rather than changing the user's selection method.
Duplicate final group/role/PersonId tuples across inline and file inputs, including
number/email aliases, require correction before preparation. This does not change
filtered-list or Analysis handling.

### Analysis report criteria

The payload establishes this participant shape:

```json
{"sourceType":"ORA_ANALYSIS","reportName":"example_report"}
```

Enter the exact report name in Details. Preserve its case and text; do not
combine a report name with a catalog path, explanatory prose or additional
selection conditions. Reject blank names, control characters and values over
the recorded 255-character field precision. No `sourceId`
is supplied for this type, and neither report-ID discovery nor person resolution
is needed to construct its payload. This mapping does not claim that the report
exists or that the caller can execute it.

The reader places each report in `analysis_criteria`, retaining its group,
participant role, row reference and workbook provenance. Preparation produces
one `participantCriteria` child per entry with `sourceType: ORA_ANALYSIS`,
`reportName: <exact input>` and the loader's `RestAction: POST`. Reject duplicate
exact report names within the same group. Do not convert reports into Person
criteria. The final live loader schema must expose `reportName`; missing schema
support blocks publication rather than dropping the report or replacing it
with a fabricated `sourceId`.

Participants may be left blank. Require at least one manager for each new
group; always include the verified logged-in creator alongside supplied managers. Resolve
every supplied manager on the selected target. Preserve explicit manager choices. The template
does not add a participant.
Only Administrator Visibility is exposed; keep internal ESS and Meaning fields
out of the workbook.

Read the filled workbook from private storage outside the repository:

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/user_group_intake.py \
  read --input "<private-download-directory>/manage-user-groups-template.xlsx"
```

If Details contains file references, explicitly register the supplied chat
attachments in the same read; repeat `--attachment` for each file:

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/user_group_intake.py \
  read --input "<private-download-directory>/manage-user-groups-template.xlsx" \
  --attachment "<private-chat-attachment-directory>/people.csv" \
  --attachment "<private-chat-attachment-directory>/work-emails.txt"
```

Keep filled workbooks, attachments and identity evidence in private storage
outside the repository and project workspace. A source-format read does not
validate people on Fusion or authorize submission.

When either filtered-list method is present, run the declared read-only
validation after confirming the active environment, privileges, and the
target's observed hcmLists runtime path. Use the shared Fusion REST client
through the task adapter; never reuse the example environment's host or
revision prefix:

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/filtered_list_lookup.py \
  --input "<private-download-directory>/manage-user-groups-template.xlsx" \
  --properties core/auth/fusionEnv.properties \
  --origin "<active-target-restBaseUrl>" --environment "<active-target-environment>" \
  --collection-path "/hcmRestApi/rest/<observed-target-runtime-context>/hcmLists"
```

This returns one target-bound name validation record for each expanded input.
For a mixed workbook that also names person-list chat files, pass the same
repeatable `--attachment <private-path>` registrations to this helper so it can
validate the complete workbook intake.
Keep the workbook, response evidence, and any diagnostics in private run storage.
Name validation is required before proposing a filtered-list payload but does
not by itself establish the ListId-to-sourceId loader mapping. No separate
provider-health lookup is required.

Keep the sheet names, header names and header order unchanged. The reader
validates workbook structure and group keys, preserves each person's role and
identifier, and reuses the CSV intake validation below. Earlier four-column
identifier, five-column Details plus Rule Name, six-, seven-, and eight-column
Members formats remain readable under their existing contracts.
For filtered lists, use the current Participant sheet with Selection Method and Details.
A missing or blank
Details (filtered list name) is an input-validation error identifying the
original sheet and row. It returns private `roots`, unresolved
person `members`, directly mapped `analysis_criteria` and
`unresolved_participant_criteria`, plus workbook provenance and original
sheet/row locations. Person-list entries expand into typed members as described
above; Analysis report rows retain the exact report name; filtered-list rows retain their exact lookup
code, entered details and any required filtered-list and rule names; they are
not converted into invented `sourceId` values or expanded into a different rule
type. Before final loader preparation,
account for every supplied row and expanded entry. Use the direct report-name
mapping for Analysis and the documented provider for other participant rules.
If a rule's provider or field mapping is unavailable,
report that rule as unresolved and retain its details; do not submit a partial
group that silently omits it. In the current format, Participant Person rows
also remain in `unresolved_participant_criteria`, retaining raw `person_input`
with `sourceType: ORA_PERSON` and status `identifier_kind_required`. Determine
the identifier kind from explicit user context or clarification before calling
the unchanged typed person resolver; do not infer PersonId versus PersonNumber
from length, or Username versus name from a first match. Legacy typed person
rows retain their original kinds. Formulas,
numeric identity cells, unknown group keys and duplicate keys require correction;
they must not silently change ownership or lose identifier precision. Consume
the JSON privately. The workbook is intake for the skill; it is not an approved
Fusion upload. Continue through person resolution, defaults, final loader
artifact preparation and the selected Data Loader validation/approval workflow.

Local reader bounds are 10 MiB per XLSX, 50 MiB expanded, 128 ZIP entries,
10,001 rows and 16 columns per sheet, 100,000 cells total, and 10,000 expanded
person-list references and 10,000 expanded filtered-list references per workbook.
These protect local parsing and are not
Fusion business limits. Split larger intake files
into smaller workbooks while retaining each group's members with that group.

## PM group intake CSV

When CSV is explicitly requested, use
[`scripts/user_group_intake.py`](scripts/user_group_intake.py). This local
source CSV has one visibility column, **Administrator Visibility**, matching
the supplied UI label. It is preparation input for the skill; the catalog's
unsupported Fusion CSV import flag remains unchanged.

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/user_group_intake.py \
  write-template --output-dir "<new-private-runtime-directory>" --dry-run
```

After reviewing the dry-run result, use the same command without `--dry-run`
to create `user-groups-intake.csv`. Keep the filled file in private runtime storage
outside the repository and project workspace. Read it with:

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/user_group_intake.py \
  read --input "<private-runtime-directory>/user-groups-intake.csv"
```

| PM column | Preparation mapping |
|---|---|
| Title | Required for each populated PM record; maps to `title` |
| Description | `description`, when supplied |
| Administrator Visibility | `visibilityAdministrator`; Open maps to `ORA_OPEN`, Private to `ORA_PRIVATE`, and blank remains omitted until the preparation workflow applies the new-group Open default |

### Additional managers and participants

Use the companion `user-group-members.csv` for one or more managers
and optional participants, one person per row. Generate it in the same private
directory, reviewing the dry run before repeating without `--dry-run`:

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/user_group_intake.py \
  write-members-template --output-dir "<private-runtime-directory>" --dry-run
```

| People column | Accepted input |
|---|---|
| Group Row | Record number in `user-groups-intake.csv`, starting at 2 for the first data record. A quoted multiline cell is still one CSV record. It must point to a populated group, never a group title |
| Role | Manager or Participant |
| Identifier Type | Name (full or partial), Person ID, Person Number, Work Email or Username. Legacy Full Name and Partial Name inputs remain accepted |
| Person | One value of the selected identifier type; preserve leading zeros in person numbers |

For example, `2,Manager,Work Email,alex@example.invalid` adds a manager to the
first group. `2,Participant,Person Number,001234` adds a participant to that
same group. These are synthetic examples, not prefilled template rows. Store
person numbers as text when editing in a spreadsheet application. Do not combine
several people in a comma- or semicolon-delimited cell.

Read both sources together:

```bash
python3 pillars/hcm/learning-management/learning-audience/scripts/user_group_intake.py \
  read --input "<private-runtime-directory>/user-groups-intake.csv" \
  --members-input "<private-runtime-directory>/user-group-members.csv"
```

The result's `members` are unresolved identity inputs with a `row_ref`,
`parent_ref`, `role` and `person`, not ready-to-load children. Resolve every
person through the workflow below. The people file can be omitted or left
header-only. For every new group, include the verified logged-in creator;
manager rows or chat-supplied managers are additions to that creator. No participant
row is required, and a manager is never automatically added as a participant.

The reader generates local row references from the source checksum and CSV
record positions; these are
preparation identities, never Oracle IDs or extra PM columns. This template
contains group roots only. Preserve separately collected manager and participant
references and their explicit intended group, associate them with the generated
root references, then use the person-resolution workflow below. If the source
changes, re-associate the retained member inputs with the new root references;
never reuse the prior file's references. Recheck Group Row mappings when groups
are reordered and reread both files together. Ask for the
intended group when ownership is unclear. Existing-group updates use the existing
identity and PATCH workflow. Consume the reader's JSON privately, for example by
redirecting it to a private runtime file; do not print customer rows in chat or
logs. Retain only sanitized counts or artifact references in project diagnostics.

Exclude `visibilityESS`, `visibilityESSMeaning` and
`visibilityAdministratorMeaning` from PM intake. The `*Meaning` fields are
response-only display text. The technical ESS value remains the implementation
workflow's responsibility: default omitted, null or blank ESS to `ORA_NONE` on
new POSTs on every target under the user's standing instruction in
[defaulting rules](ora-resource/ora_defaulting_rules.md). Validate that code
against the selected target lookup before preparing the final loader artifact;
do not ask for default authorization again. Do not add these technical fields back as customer
questions or editable PM columns when a gate is unresolved.

### Resolve member references before workbook preparation

Keep each separately collected member's input reference, intended root
reference and role (`managerCriteria` or `participantCriteria`). Run the
selected person lookup through the authorized read workflow. Only a result
with `status: resolved` supplies a person for workbook preparation; finish
candidate selection or resolve a blocked lookup first.

For a new person criterion, pass `result["person"]` to
`user_group_validation.resolved_criterion(..., role=role)`. Use the returned
values in a child record with this structure:

```text
{row_ref: member_input_ref, parent_ref: intended_root_ref,
 section: role, values: resolved_criterion_values}
```

For typed intake members, including every expanded number/email-list entry,
use `user_group_person_attachment.prepare_children(intake, resolved_members,
target=selected_target, schema=current_core_schema)`
to construct the native list rules and attachments along with direct people and
Analysis rows. For intake with no list rows, the original
`user_group_validation.prepare_intake_children` helper remains applicable. Run
the existing authorized person lookup separately for every member, retaining
private evidence keyed by that member's exact row reference:

```text
resolved_members[member.row_ref] = {
  target: selected_target,
  input: member.person,
  result: individual_person_lookup_result
}
```

`selected_target` carries the workflow's `origin` and `environment`. Supply the
unchanged result from the complete lookup or explicit candidate-selection
workflow; do not manufacture a resolved status. The local helper verifies exact
input/target association, complete row coverage and unique final identities,
and returns `children` with direct ORA_PERSON criteria, one native criterion/file
pair per list source row and one ORA_ANALYSIS/reportName criterion per report. Report
rows do not belong in `resolved_members` and do not trigger a person lookup.
`member_count` counts typed people, `analysis_criterion_count` counts reports,
and `criterion_count` includes both. It performs
no network calls, creates no Fusion records and does not grant submission
approval. Missing, failed, ambiguous, mismatched or duplicate results block the
whole conversion. Preserve successful lookup evidence privately while correcting
the affected entries; do not submit a group with only its successful subset.
Outstanding unclassified Person inputs or other unresolved participant rules
must also be resolved before this typed-member helper is used.

Pass resolved child records with the parsed roots. For every create,
also pass verified target-bound current_user_person evidence following
ora-resource/ora_defaulting_rules.md. Each new group must contain at least one
resolved manager create row; unrelated PATCH requests preserve membership. Preserve
all supplied roles and reject duplicate criteria rather than silently merging
them.

Names, person numbers, work emails and Usernames
remain lookup inputs; only the resolved PersonId becomes `sourceId`. Never
discard retained members because the root CSV has no member columns. The
`resolved_criterion` helper produces POST values for a new criterion; preserve
the separate existing-criterion identity and PATCH workflow for updates.
Resolution and file preparation do not approve submission.


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and the implementation
workflow needs technical Data Loader metadata for the task's business object.
The raw core sample and attribute/key workbooks are technical references for
building the final import artifact. Give PMs the fill-in spreadsheet above when
asking them to supply group details.

1. Confirm that `learningOrganizations` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "learningOrganizations" \
     --output-dir "<private-runtime-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Map the PM source into the generated workbook through the preparation workflow. Preserve live loader headers and satisfy required technical fields before validation and approval; the intake CSV is never submitted directly to Data Loader.

## Create, update and duplicate review

A new root POST omits `learningOrganizationId`,
`learningOrganizationNumber` and `status`; do not ask for generated values or
an existing-parent no-match result. The automatic accessible-title duplicate check is required
for creation or a title change. The existing optional title-candidate hint does
not satisfy it; apply the evidence gate in the decisions-and-processing reference. Never silently switch POST to upsert or replay an uncertain load.

For existing groups, resolve the supplied ID or number and retain the returned
opaque parent item key. Child reads and duplicate checks use that exact key,
not the numeric ID. Loader linkage remains governed by live loader metadata.

For managers and participants, accept person ID, person number, exact work
email, exact Username, full name or partial name. Preserve the input kind;
names and email addresses are not usernames.
Use this skill's person adapter, which calls the unchanged core REST client, described in
[reference lookups](ora-resource/ora_reference_lookups.md). Partial names and
ambiguous full names require explicit selection from a complete candidate set,
then a fresh ID lookup. Never pick the first candidate. If multiple identifiers
were independently supplied without a selection, ask which to use; a resolved
PersonId is output, not another user input. Show the resolved identity and
`ORA_PERSON` in preview, retaining manager versus participant roles. Do not
apply instructor-only ACTIVE eligibility, instructor-existence checks or require
an account for ID/name/person-number/email input. No match, incomplete reads
and access denial are distinct.

The spreadsheet's combined Name (full or partial) choice maps to `partial_name`
and always follows candidate selection, including for full-name text or a
single result. The old explicit `full_name` branch remains available for
previously downloaded templates and typed requests; do not silently change
their exact-match semantics.

Names, person numbers, direct IDs and fresh candidate verification use this
Audience-specific `workersLov` finder: `findByWord`, `AssignmentType=E C N`,
`PrimaryAssignmentOnly=true`, `AssignmentStatusType=ACTIVE SUSPENDED`,
`DataSecurityPrivilege=WlfLearningAssigneeByAdmin`, and
`FilterAttributes=DisplayName JobName WorkEmailAddress PersonNumber`. It retains
accessible name, person number, work email, department, job, location, business
unit and assignment status for identity confirmation. A SUSPENDED result is
not rejected by instructor-specific policy. The core versioned REST client
remains the execution route; the supplied UI runtime path is contract evidence,
not a hardcoded tenant endpoint or independent execution route.

Use input kind `email` for an exact work address. The same `workersLov` finder
receives `SearchTerms=<exact email>` and returns `WorkEmailAddress` (the field
spelling in the supplied URL). After complete pagination, filter by literal
`WorkEmailAddress` equality and require one distinct person. The broad finder
may also return unrelated name/job/number matches; rows with an unrelated or
blank email do not match. Missing or malformed email evidence makes the read
incomplete. Multiple exact matching people require a corrected reference or
explicit person ID/number. A fresh ID lookup in the same scope must still
return the exact email, and person-number evidence must agree when available.
No match is not proof that a person does not exist. Do not fall back to
`PublicPerson`, `publicWorkers`, personal-email search or email-as-Username
guessing. This change applies only to Learning Audience / Manage User Groups;
Learning Resources and CAP are unchanged.

After the selected workflow reaches its authorized person-read step, invoke
`scripts/person_lookup.py --input-stdin --expected-origin <origin>
--expected-environment <environment>` from this skill. Private stdin accepts
`{"person":{"kind":"person_number","value":"001234"}}` or
`{"person":{"kind":"email","value":"alex@example.invalid"}}`, with the other
documented identifier kinds, or `{"selection":{"candidates":<retained-result>,
"version":"<version>","label":"C1"}}`. Keep identity inputs and results in
private runtime evidence, not tracked files. Lookup does not approve a create.

## Visibility intake

Ask once: “Administrator Visibility: Open or Private? I’ll use Open if you leave it
unspecified.” Do not wait repeatedly for an omitted answer. Apply the
[create-only defaulting rules](ora-resource/ora_defaulting_rules.md); honor
explicit Private and preserve current values on an omitted PATCH field.

Do not ask “What self-service visibility do you want?” as routine intake.
The supplied UI shows Administrator Visibility; no separate visible ESS control
has been established. `visibilityESS` is a technical API field whose storage
description concerns self-service selection of the group. Its presence in a
schema or UI network payload does not establish another customer-facing choice.
For a new POST, use `ORA_NONE` when ESS is missing, null or blank. The skill
authorizes this default on every target; do not
ask for environment-specific default confirmation. Validate `ORA_NONE` as
enabled and effective through `resolve_learning_organization_ess_visibility`
on the selected target. If that evidence is missing, complete the declared
lookup; if validation fails, report the lookup blocker. Preserve explicitly
provided ESS values and validate them independently. Omitted PATCH fields
preserve current state. Never copy Open into both visibility fields. The
standing user instruction supplies default authority; the example request
does not assert an Oracle service default.

## Explicit create values

For a new group, default an omitted, null or blank `reconcileStartDate` to the
current UTC preparation time through `prepare_groups`. Preserve an explicit
start date, end date and priority. Leave omitted PATCH dates unchanged. Include
the derived start in the immutable source before approval; do not repair an
existing group's missing date without a separately validated Data Loader update.

Preserve independent administrator and ESS visibility values. The same resolved
person may be both manager and participant; this is not a duplicate within one
role. Validate each field through the selected loader contract and resolve
explicit ESS codes through the current lookup. Apply the declared default policy
only when ESS is omitted. Search visibility does not replace authoritative group
and role-specific child readback.

## Automatic single-group file preparation

For current registrations exposing `LearningOrganizationImportKey`, use the live
attribute mapping as the linkage authority. The root surrogate
(`learningOrganizationId` or `learningOrganizationItemKey`) must declare this
LOCAL user key, and each populated criterion section must declare the same
surrogate as a PARENT reference. Require one unambiguous root mapping. Generate one
nonblank import key per new group when omitted and copy it to all of that group's
manager and participant rows using their existing `parent_ref` association.
Reject conflicting child keys or missing mapping evidence. Omit child `title`
when that section does not expose it. Existing-parent updates retain their
ID-based route. The import key is a loader field, not a direct child REST field.

The title-linkage instructions below apply only to older registrations without
the import-key field and with verified child `title` columns. Do not require
child `title` for the current import-key registration. Task Hook evaluates the conditional rules without a blanket readiness waiver;
source/schema and load approval gates remain mandatory.

When loader metadata cannot encode several new parents together, prepare one
XLSX per group automatically after each child's intended group is known. Say
“I’ll prepare a separate file for each group to keep its members linked
correctly.” Do not ask permission for this internal file-layout decision.
If ownership is unclear, ask which group owns the affected member rows.

Use `scripts/user_group_validation.py`'s `prepare_group_workbooks` adapter with
core's live-derived `BusinessObjectSchema`. Inputs are root records
`{row_ref, values}` and child records `{row_ref, parent_ref, section, values}`;
these local references never become loader columns or fabricated Oracle IDs.
Resolve all person inputs and duplicate decisions first. `dry_run=True` returns
the partition references and record counts without writing. Normal preparation
uses the shared core workbook writer and a new private runtime directory
outside the repository. It returns per-file hashes, original row references
and default decisions, not a validation or approval envelope.

For every supplied criterion, copy the parent’s literal `title`
to **every** `managerCriteria` and `participantCriteria` row. This includes
managers, native Person-list criteria, Analysis reports and any
other supported participant criterion; it is independent of `sourceType`.
Use each child’s existing `parent_ref` association to select its parent before
partitioning into separate files. Title is a loader linkage value, not the
input grouping key, and equal titles never merge groups.

A new parent with children requires a nonblank text title. Fill absent, null
or blank child titles from that parent; preserve an identical explicit title
and reject a conflicting value. Keep the title exactly as supplied, including
case and surrounding spaces. For a parent PATCH with children, propagate its
title only when explicitly supplied; otherwise preserve the existing ID-based
update path. A supplied blank parent title cannot supply child linkage.
For an older title-linked registration, require the selected live loader schema
to contain `title` on each populated child section before writing. Never
fabricate that header. Record derived values in preparation evidence.

This preparation rule is supported by the observed loader
user-key mapping. It does not establish title uniqueness, successful Fusion
creation, or authorization. Keep loader-only title linkage out of direct child
REST payloads unless that separate REST contract supports it.

Keep every row and role in the proposal. Each same-business-object workbook is
a **separate load**; do not combine them into one ZIP or one multi-XLSX call.
Validate the whole proposal, then route each artifact through core.data-loader
and its Task Hook and submission approval gates. A file split never authorizes
submission, skipping a failed group, replaying a partial load or bypassing an
incomplete task registry.

Use [request-specific readiness](ora-resource/ora_input_validation.md#request-specific-readiness)
and the [live Learning import route](../learning-management-common/references/interactive-import.md).
The registry is complete; evaluate its captured records normally, without
--waive-task-readiness. Unsupported conditional operations return blocked results,
not passing results or readiness overrides. Person/Analysis requests skip only
inapplicable rules. Data Loader source checks and load approval still run.

Check proposed criteria within the request and, for existing parents, against
all returned child pages. Duplicate identity is the same parent, child role,
sourceType and sourceId for ID-based criteria, or the exact reportName for
ORA_ANALYSIS participant criteria. Manager and participant roles remain distinct; PATCH
excludes only its own criteriaId. New parents require no pre-create child GET;
verify the returned parent and children after the approved load. These checks
do not provide a server-side uniqueness constraint against concurrent writes.
Release/build is optional, not an intake gate.

## Existing-Parent Criteria Loads

Use `core.data-loader` first. Resolve the existing parent and retain its exact
returned `@context.key`; never assume that the numeric
`learningOrganizationId` is the complete item key.

A numeric ID finder and an item URL are different contracts. Read the target's
describe metadata for the public finder parameter names; an internal VO bind
variable is not necessarily a REST finder parameter. A successful numeric-ID
finder does not establish that the same number works in an item or child URL.
Preserve the returned key, including any effective-date component, without
constructing it from today's date or changing the numeric surrogate datatype.

Before generating a criterion workbook, call
`scripts/user_group_registration.py::validate_criteria_registration` with the
fresh target-bound Core `BusinessObjectSchema`, exact child role, REST operation,
and the saved/reloaded registered URL and payload exclusions. Use the POST
collection override for additions and the PATCH item override for PATCH/DELETE.
The helper checks template fields, String transport datatype, advertised loader
actions, exact role URL and payload exclusion. Obtain URL/exclusion evidence
through the declared registration workflow; do not infer it from a successful
save or cached template. Missing evidence blocks preparation. Its result is only
registration preflight: still verify parent linkage, creation correlation,
criterion identity, business rules and Core's final live approval. It neither
executes a load nor authorizes manager replacement through PATCH.

After a registration change, refresh metadata through core Data Loader's live
business-object lookup before preparing a retry. When the live template exposes
`learningOrganizationItemKey` with LOCAL root and PARENT child mappings, supply
the exact returned `@context.key` in that field for existing-parent loads. Keep
the numeric ID separate; never reconstruct or numerically coerce the composite
key. Do not introduce the new column on environments whose live template lacks
it. Preserve the loader's schema checks and fresh approval boundary. A new
registration permits a new validation attempt; it does not prove a successful
load. A registration save alone is not evidence of deployment or refreshed Fusion metadata.

Registration persistence and Data Loader attribute exposure are separate checks. The
registration-owner workaround is to mark `learningOrganizationItemKey` as
Mandatory on Create so Update Attributes exposes it in the template, while
retaining Exclude in Payload and the existing surrogate/user keys. Do not apply
this registration workaround automatically on other pods or select the field as
a Surrogate User Key merely to expose it. After publication and Update Attributes,
verify the String field in each affected component's live metadata and template.
For a new parent, leave the URL key blank; never fabricate a key before creation.
If target validation requires a value, report a registration mismatch rather than
bypassing validation. Requiredness must be established on the current target.

When configuring a separate URL-only attribute, preserve `criteriaId` as the
child surrogate. Verify the correct child resource in published metadata, including the
attribute's String type, original surrogate and payload exclusion. If the
attribute is missing, report the registration mismatch before preparing the load.
Do not select the parent URL key as the child surrogate or add a dummy user-key
query solely to force persistence. Preserve the new-parent creation correlation contract when URL mappings change.
Revalidate published metadata and generated parent-child linkage before use.

The reviewed Data Loader `DataLoaderAMImpl` implementation substitutes configured
URL placeholders from the current row's `stageValues`; it does not fetch a
parent REST item to discover `@context.key`. Its parent-ID resolver skips a
nonblank supplied parent ID. Therefore, numeric linkage and a separate URL key
must both have valid live schema mappings. Treat this source behavior as
build-specific evidence and verify the target metadata; a URL reconstructed
from source and input is not an observed outgoing request trace.

If both a child-only load and a parent-PATCH-plus-child load fail with
object-level `Not Found`, and read-only verification proves that the numeric
item route fails while the returned composite item route succeeds, classify
the result as a Data Loader registration mismatch. Do not retry another loader
artifact with the same key registration.

All four existing-group criterion operations use core.data-loader only: add a
participant, add a manager, delete a participant, and guarded manager removal.
A registration mismatch blocks the affected operation until corrected and
revalidated. Do not fall back to direct REST POST, PATCH or DELETE. Resolve
existing criteria by exact criteriaId and role; remove the criterion relationship,
not the person or a materialized membership row. Manager removals additionally
follow the manager-maintenance workflow below. All criteria additions, updates
and removals must continue from accepted initiation through
[automatic monitoring, readback and approved reconciliation](references/user-group-decisions-and-processing.md#post-save-execution).
Include the conditional job in the final load review; a successful load count
alone does not complete the Learning task.



## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage User Groups` under `Learning Audience`.

## Maintain existing managers

For explicit manager replacement or removal, follow [manager maintenance](references/manager-maintenance.md). Validate the final set, add and verify replacements first, and block only removals that leave zero managers. Use only the guarded Data Loader managerCriteria DELETE workflow, with fresh manager readback before each separate removal load. Generic manager membership-changing PATCH/DELETE workbook rows must not bypass that guard.

## Names for managers and participants

Accept a person's full or partial name for either role, including the plain
`Name` label and `kind: name` alias. Search with the existing name resolver,
select the matching candidate and freshly verify PersonId before adding the
resolved person to the requested role. Resolve ambiguity with candidate selection;
report no match or invalid identity rather than requesting a different identifier
as routine intake. For untyped Person Details, offer Name as an identifier choice.


## Existing filtered-list mapping (v1)

Apply the [source-backed filtered-list contract](references/filtered-list-source-contract.md). It supersedes
older statements below or above that ListId-to-sourceId equivalence is unknown
or requires independent per-run proof. Resolve the unique active list on the
selected target, then map sourceId=ListId through the shared preparation helper.
Use the target-observed versioned resources or runtime hcmLists collection.
Preserve all live schema, registration, duplicate, approval and readback checks.
