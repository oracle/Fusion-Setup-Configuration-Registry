# Person-file preparation, mapping and verification

Read-only source inspection on 28 October 2026 used HCM Bronze, indexed
26 October 2026 at 12:26:40 UTC. Exact build and correspondence to the target
deployment remain unverified. The preparation adapter below implements the
source-backed format and the user-confirmed registered attachment child. The administrator voluntary once/file create path has since passed live load and complete learner-outcome readback with three Active assignments and one explicit duplicate error; it does not authorize another load or qualify unrelated operations.

## Implemented create workflow

Use [person_list_attachment.py](../scripts/person_list_attachment.py) for local
preparation. Its CLI only parses the file and reports counts:

```bash
python3 pillars/hcm/learning-management/learning-assignment/scripts/person_list_attachment.py \
  /absolute/path/person-list.csv --identifier-kind person_id --dry-run
```

1. Capture the original file in memory once before preparation. Select
   `person_id` or `person_number` explicitly from the user's meaning; numeric
   length cannot distinguish them. Accept a single comma-separated row (the
   supplied sample's shape) or one identifier per line, with no header, quotes,
   empty entries or two-dimensional CSV. UTF-8 BOM and CRLF are accepted.
   XLS/XLSX, inline-email criteria and arbitrary CSV layouts are separate routes.
   The 1 MiB helper ceiling is a local resource guard, not a tenant upload limit.
2. Call `prepare_person_attachment(captured_bytes, identifier_kind=...,
   resolve_person=reader, filename='person-list.txt')`. The callback delegates
   to Learning Audience `person_lookup.lookup(selected_reads.get, ref, context)`
   under the selected target/principal. Its existing `workersLov` finder retains
   `WlfLearningAssigneeByAdmin`, complete bounded pagination and exact matching.
   A person ID uses the owner's exact `PersonId` branch and must return a
   current `PersonNumber`. A number must match literally and receive a fresh
   same-scope person-ID validation. Do not fall back to another identifier kind
   after denial or no match. Preserve every failed source position; no partial
   file is returned if any entry fails. Keep owner failure diagnostics private.
3. The private result includes `attachment`, `expected_people`, content digests,
   `conversion_required` and a redacted `summary`. It retains source order and
   duplicates, resolves IDs to numbers, and emits ASCII person numbers separated
   by LF with a final newline. Preview ID conversion, format changes and duplicate
   counts before using the derivative. Keep the user's original unchanged.
   Do not print the returned object or persist it under `project/`.
4. Call `build_create_population(profile_row, prepared, schema=current_schema,
   username=current_principal)`.
   Pass current Core metadata. The helper generates one nonnumeric text staging
   key for the criterion and attachment parent. Retain it through capture. Numeric
   keys are rejected even with historical or deployment evidence. The helper checks exact ADF_REST section ancestry,
   criterion/attachment LOCAL mappings and attachment PARENT reference, copies the
   root import key to the criterion, and returns three native population sections
   without writing a file. No server/destination identity is generated. Pass this
   dictionary to Core's existing populated-source workflow; the other profile
   business checks remain required. Keep
   real learner values, base64, source DAT/XLSX/ZIP and any population JSON only
   in active memory or the explicitly selected Core source location outside
   `project/` and tracked files. Retain a private `CapturedPersonFile(prepared)` in memory through Core capture, load completion and business readback. Do not release it at accepted initiation or reload the roster from disk to reconstruct expectations. Close it on final readback, explicit stop or expiry.
5. Start the existing Core persistent load session for
   `CUSTOM_LEARNING_ASSIGNMENT_PROFILES`. At `awaiting_task_rules`, validate
   Core's captured attachment rows against the retained preparation with
   `validate_audience('uploaded_person_lists', captured_criterion,
   attachments=captured_children, prepared_person_file=prepared,
   file_schema=current_schema)`, then
   bind those exact rows with `CapturedPersonFile.bind_capture(...,
   schema=current_schema)`. Check native
   component/key linkage with current metadata. Do not parse the
   source again, convert files inside a Task Node, accept a readiness flag as
   evidence, or construct a direct attachment POST. Core captures and approves
   the populated source; changed bytes require a new capture and preview.

### Native section mapping

| Section | Create values and linkage |
| --- | --- |
| `learningAssignmentProfiles` | User-selected profile fields and current `AssignmentProfileImportKey`; retain actor, Assign As, processing/withdrawal policy, catalog item, dates and duplicate checks. |
| `learningAssignmentProfileCriteria` | `assignmentProfileCriteriaType=ORA_DEST_PERSON_FILE`; current supported parent/import-key linkage to the root. Leave `assignmentProfileCriteriaTypeId`, `assignmentProfileCriteriaTypeNumber` and `reportName` unset: the service creates the file destination. |
| `personAttachment` | Copy the helper's `DatatypeCode=FILE`, plain `FileName` and base64 `FileContents` exactly once. Bind `assignmentProfileCriteriaId` to this criterion through Core's current supported native surrogate/key mapping. Supply other required fields such as `UserName` only from the selected current schema/principal. |

The current registered hierarchy is root -> criterion -> attachment. A native
source surrogate is not a server destination ID. Do not guess generated keys,
copy IDs from another profile, add an unadvertised `ParentIdentifier` or
`AssignmentProfileImportKey` to the attachment, or assume nesting alone supplies
loader linkage. If the selected schema cannot bind a new criterion to its
attachment, return `LAP-PERSON-LIST-LINKAGE` with the exact missing contract;
do not create a root-only profile as a substitute.

The inspected registered attribute details identify
`learningAssignmentProfileCriteria.assignmentProfileCriteriaId` and
`personAttachment.AttachedDocumentId` as LOCAL source surrogates, and
`personAttachment.assignmentProfileCriteriaId` as PARENT. The builder preserves
that exact relationship, with the criterion's staging source key repeated in
the attachment parent field. This is source linkage; actual generated keys and
attachment persistence must be checked in independent post-load readback.

### Collision protection and evidence reuse

All profile creation uses Core Data Loader. No direct business-creation REST
client is selected. The source retains root, criterion and attachment sections
and Core owns generation, capture, immutable preview, one approval and execution.

The confirmed failure used numeric staging key `1`, which reached Learning as
its permanent criterion ID. For every new FILE criterion use
`profile_loader_keys.new_file_source_key(current_schema)`, or let
`build_create_population` allocate it once. The shape is `F` followed by 16
lowercase hexadecimal characters (17 characters total). This is an import-only
token, never an allocated business ID. Keep the same token in the criterion
LOCAL and attachment PARENT fields; keep the leaf AttachedDocumentId blank.
Mixed and batch checks retain exact tokens and prevent duplicate local keys
within one captured load; conflicting profiles are assigned separate batches.
Numeric source keys are rejected, including ones accompanied by exclusion proof.
Both linked source rows must retain explicit `RestAction=POST` at capture. Core
DAT's `MERGE` staging directive does not change that business create operation;
do not omit RestAction and let the server infer an update from a supplied key.

`validate_file_staging_key(schema, source_key, key_mappings=None)` requires exact
ADF_REST ancestry, ORA_SURROGATE_KEY LOCAL and ORA_PARENT_SURROGATE_KEY PARENT
links, ORA_VARCHAR storage and DataLength of at least 17 on both links. Current
registered fields have DataLength 18. Unsupported mappings block before upload;
do not truncate a token or silently fall back to a number.

The registration must keep both links out of the nested Learning payload for
successful creation:

| Component | Attribute | Reference type | INCLUDE_IN_PAYLOAD |
| --- | --- | --- | --- |
| learningAssignmentProfileCriteria | assignmentProfileCriteriaId | LOCAL | N |
| personAttachment | assignmentProfileCriteriaId | PARENT | N |

When the declared current metadata reader exposes these flags, check them and
stop on a contradiction. The public API currently omits them. That omission
alone does not require history, a deployment statement, a browser observation or
another user confirmation. If a misconfigured deployment sends the text token
to Learning's integer ID field, it cannot be saved as a numeric ID: the request
must fail instead. Preserve the receipt, report the actual error, and use the
separately selected registration-owner repair workflow if requested. Never
retry with a numeric token or a direct REST creation call. This protection does
not establish that every deployment is configured successfully.

Optional qualified mapping rows remain supported via
`validate_create_key_mappings`: if supplied they must match current mapping IDs,
names and reference types, with both exclusions N. They cannot authorize numeric
create keys. No normal intake, capture or first-run path depends on those rows.
The same metadata/key/content checks run on actual Core capture, even if optional
rows are absent. A failed capture rebind invalidates the earlier binding.

### Current source with a recorded deployment statement

`profile_file_registration.qualify_confirmed_source` remains available only for
explicit registration diagnosis using an already recorded statement. Its result
is optional corroboration, not an ordinary create prerequisite or approval.
Do not ask a business user to reconfirm deployment, inspect technical fields or
publish already applied changes to create a FILE assignment.

### Reuse of successful historical evidence

`reuse_create_key_mappings` remains a diagnostic compatibility adapter for
attributable older records. History can help investigate a failed import but
is never required on a fresh machine, never substitutes current metadata and
never releases a numeric staging key. A historical success does not prove new
business settings, future Continuous processing or execution approval.

### Source basis and boundaries

Read-only CodeSearch inspection on 19 November 2026 used
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, `DataLoaderAMImpl.java` revision 99,
header 12 November 2026. Correspondence to the test deployment is unverified.
Lines 8118–8148 retain stage values, parent and local keys independently of
payload filtering; lines 8159–8190 apply INCLUDE_IN_PAYLOAD afterward.
Lines 8266–8283 return staged values without parsing linking keys as numbers.
Lines 10380–10405 preserve the explicit POST rather than infer PATCH from a
supplied LOCAL key; parent resolution at 10503–10514 keeps the staged parent
token and skips database lookup for a new parent.
Current target metadata independently advertises the two links as ORA_VARCHAR,
length 18. These observations support text staging; they are not a new live-load
acceptance result. Permanent IDs still require independent post-load readback.

### Requalification after a registration-owner deployment

Refresh current Core schema, template, hierarchy, key types and lengths after a
registration change and before capture. Revalidate any optional supplied mapping
rows against current identities. Do not demand publication history or a metadata
refresh job solely because public responses omit the two payload flags.

### Automatic checks and internal ownership

Keep these checks inside the workflow. Missing business answers need concise
questions; unsupported current mappings need a precise sanitized diagnostic.
Neither case calls for a technical waiver. Registration maintenance/publication
uses its own separately selected workflow and exact approval. Preserve the
user's file audience and all intake choices on failure; no root-only import.

`FileContents` is a string with byte format in the current
[Oracle attachment contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofilesuniqid-child-learningassignmentprofilecriteria-learningassignmentprofilecriteriauniqid-child-personattachment-post.html).
Encode prepared bytes once as base64 in the native source field. Do not supply
a local path, data URL, double encoding, UI tracker or response-only upload fields.
Tenant field lengths and file policies still apply.

### Acceptance and errors

Before Core capture, show a brief preparation summary with attachment filename,
original identifier kind, entry/unique/duplicate counts, conversion intent and
selected profile/catalog-item/requested-type. Keep native linkage and other task findings in the
validation results. Apply `validate_load_readiness` to the actual Core plan and
final rule results, then display Core's unchanged approval Markdown verbatim.
Present any qualified conditional ESS jobs alongside it using the existing
[Learning approval policy](../../learning-management-common/references/ess-follow-up-approval.md).
Do not replace Core's preview or add a second load approval. Task-graph readiness
and live load approval remain separate from local preparation.

After terminal load success, independently resolve the exact profile, fully page
the criteria and attachment children, and verify the expected file criterion,
parent linkage, saved filename and absence of attachment errors. Fully page
`assignmentProfileRecords` using the existing profile readback contract.
Include `reasonCodeMeaning` in the requested record fields. Call the retained context's `reconcile(records, profile_id=..., learning_item_id=..., assignment_type=..., complete=True)` only on that complete collection. This method never reads a source file. For this
create scenario require one Active record with processing status `ORA_CREATED`
per unique intended person, linked to the exact profile, catalog item and assignment
type. The helper reports verified-success/error/pending counts, safe reason codes and original source positions, plus missing, unexpected, duplicate and invalid record counts. A fully accounted-for duplicate error returns `PARTIAL_SUCCESS` (or `FAILED` if all fail), `verification_status=verified` and a nonzero result code; missing or conflicting evidence remains `UNVERIFIED`. It does not return raw employee details or arbitrary server messages. File-criterion and attachment checks are separate prerequisites;
the helper's VERIFIED result covers assignment records only.

Missing learners or parser errors must remain visible even if a job reports
success. Preserve partial outcomes and the existing receipt with nonzero overall
failure status. Follow the existing bounded processing/ingestion monitor; never
resubmit a load, reattach or process solely to repair a readback mismatch.
Persist only redacted counts, statuses, failure class, stage and resume references.

Local errors use `PERSON_LIST_*` issue codes without learner values: format,
encoding, size and resolution errors are input-validation findings; capture/type,
field or native-key mismatches are catalog/metadata findings. Owner auth/authz,
transport and timeout failures retain their original class in the enclosing
workflow. No helper retries lookups or writes. Stop on unsafe paths or known tenant-policy violations before any external side effect. Check advertised/current field and file policies; do not invent an upload maximum from the successful 64-byte test or the local 1 MiB resource guard.

## Attachment identity

The criteria view creates a destination ID for person-file, person-number and
person-email criteria in assignmentProfileCriteriaTypeId. Its calculated
AttachedDocumentPk1Value is that destination ID converted to a string. The view
link maps this value to personAttachment.Pk1Value. Attachment persistence sets
EntityName to WLF_ASSIGNMENT_DEST_ATTACHMENT and creates a destination attachment
row using the same key.

Keep three identities distinct: assignmentProfileCriteriaId identifies the
parent REST criteria resource; assignmentProfileCriteriaTypeId identifies its
destination; AttachedDocumentId identifies the attachment. The registered parent
key assignmentProfileCriteriaId is therefore not disproved by the different
internal Pk1Value. Do not replace it or supply a fabricated destination ID.
Qualify the loader's returned parent/child linkage separately.

## Person-file parsing and resolution

The person-file destination handler reads attachment content as text, resolves
work-email matches first, then resolves remaining identifiers as person numbers.
The observed parser:

- Uses InputStreamReader without an explicit charset.
- Removes characters outside ASCII letters, digits and comma, period,
  underscore, at-sign, hash, plus and hyphen.
- Splits on commas and collects a set, removing empty entries and duplicates.
- Has no observed header-skipping or quoted-CSV parser.
- Appends a separator to lines without commas, but not to lines containing
  commas. Thus `A,B` followed by `C,D` on the next line can become `A,BC,D`.

The adapter therefore emits one ASCII person number per line, no header and no
quotes, after exact person resolution. Local format tests do not establish
production tenant acceptance. Do not advertise XLS/XLSX support: the XLS branch
observed in this utility belongs to the separate person-number route.

Duplicate work-email matches are excluded and logged as ambiguous. Matched
emails, including ambiguous ones, are removed before person-number resolution.
Unmatched person numbers do not appear in the returned person IDs; this is not
a complete per-input rejection report. Queries use batches of 500 identifiers;
that is not evidence of an upload limit. The caller deduplicates person IDs.

The text parser catches and logs its own exceptions. Although the outer
attachment reader has destination-failure handling, do not assume every parser
failure produces a failed job. Reconcile submitted identifiers, accepted people,
rejections and resulting assignments independently.

## Still open

Preparation, single base64 encoding, captured-row validation and complete
learner-set reconciliation are implemented with synthetic regression coverage.
The scoped live test verified current native create-key linkage, persisted FILE metadata/64-byte length and the complete learner set with three successful assignments and one duplicate error. It did not return attachment content bytes, establish general file-size limits or verify ingestion/search. Current target metadata, privileges and applicable file policy still require preflight.
Do not label those checks passed from a local helper result or the user's
registration update. Inline-list and BI report readers remain separate pending
contracts; retain their canonical unresolved fields. The supplied course-creation
HAR contains no attachment upload.

## Source locations

All source references refer to the inspected series, not an asserted deployed revision.

- Criteria creation (`LearningAssignmentProfileCriteriaVOImpl.java:87`): lines 87–98 generate the destination ID.
- Calculated attachment key (`LearningAssignmentProfileCriteriaVORowImpl.java:294`): lines 294–301 derive the string key.
- Criteria-to-attachment view link (`LearningAssignmentProfilesVOToLearningAssignmentProfilePersonAttachmentVO.xml:9`): lines 9–34 map the calculated key to Pk1Value.
- Attachment persistence (`DefaultAssignmentProfilePersistenceHelper.java:564`): lines 564–609 set the entity and destination attachment row.
- Person-file destination resolution (`PersonFileDestinationHandler.java:71`): lines 71–193 resolve emails and person numbers.
- Attachment reader and parser (`AttachmentsUtil.java:113`): lines 113–158 read person files; 250–298 parse text; the separate XLS branch is at 63–109.
- Person-file caller (`DestinationProcessAMImpl.java:492`): lines 492–499 call the handler and deduplicate person IDs.


For current administrator required/voluntary, Once/Continuous, course/path/SPL
creation follow the [administrator create matrix](administrator-create-contract.md).
Retain the initial captured learner set, validate required calculated due dates,
and do not relabel a first-run readback as future Continuous processing evidence.
The earlier voluntary Once course receipt remains a historical acceptance case.

## Upstream business-roster normalization

The original native text parser remains deliberately bounded. For explicit FILE
audiences from names, work emails, quoted/multi-column CSV or XLSX rosters, use
[the requirements roster preparation route](profile-requirements-preparation.md#roster-normalization-through-the-existing-owner)
and [profile_roster.py](../scripts/profile_roster.py) before native preparation.
No unresolved entry is dropped. The reviewed number FILE then uses all existing
capture, ancestry, approval and readback checks below this boundary. This is not
permission to treat an inline criteria code, dynamic source or Person selection
as a FILE audience.
