# Native contributor files: local qualification

This contract covers person-number (`ORA_PERSON_LIST`) and work-email
(`ORA_PERSON_EMAIL_LIST`) files. Each file is one native criterion; it is not an
ORA_PERSON batch. The declared `native_file` workflow supports bounded QA qualification on an
existing active non-default CAP for 1..50 explicitly selected canonical people.
It generates a headerless native CSV from their freshly resolved person numbers
or work emails. Arbitrary uploaded files still require a separately qualified
mapping to canonical people; this route must not guess that mapping.

Use `cap_native_file_workflow` through the API sequence below. Shared Core owns
HTTP/OAuth; Learning Common owns attachment transfer. No raw REST or browser
fallback, Data Loader impersonation, sourceType substitution or automatic replay.
Local tests are not target certification.

## Input format

Use `scripts/cap_native_file.py --dry-run --kind person_number_file --file
/private/path/people.csv` (or `work_email_file`). Files and containing directory
must be owner-only, outside the repository/project, with no symlink path.

The bounded native format is lowercase `.csv`, ASCII, one value per LF/CRLF line,
no header, quotes, commas, whitespace or empty rows; a final newline is allowed.
Local limits are 1 MiB and 10,000 rows, not certified server limits. Preserve case
and leading zeros. Reject duplicates rather than silently changing the file.
Person-number punctuation is limited to characters preserved by the source
reader: letters, digits, underscore, at-sign, hash and hyphen. Dotted person
numbers need further qualification; do not strip the dot. Emails retain dots
and case. This is syntax qualification, not proof of person identity or access.
Do not rename an existing intake CSV and upload it: `personNumber`/`email` headers
are local intake syntax and are not native attachment headers.

## Source evidence

The local learning-administration-ui CAP page module's
`constructAddContributorsPayload` emits sourceType and nested personListAttachment
with AsyncTrackerId, FileName, DatatypeCode=FILE, omitting sourceId. Its template
selects BACKGROUND_DEFERRED tracker/upload; `checkContentType` accepts CSV.
`LearningOrgRelCriteriaVOImpl.beforeCommit` rejects a file criterion without
attachment details. `AttachmentsUtil` in the local 26C secured-model class snapshot
reads lines and splits commas; its number reader strips punctuation and neither
reader skips a header. The narrow format above avoids those transformations.
These are source contracts, not deployment certification.

## Local contracts

- `validate_bytes` returns private rows and exact byte hash; only `summary` may
  enter project records. No normalization or independent person expansion.
- `qualify` requires current contributor and attachment POST metadata, exact
  writable fields and no unknown mandatory inputs. The source-supported generated
  fields are criteriaId/sourceId and AttachedDocumentId; no invented values.
- `bind_upload` checks exact plan hash, target, principal, file bytes, download
  verification and accepted whole-file journal before constructing the nested
  attachment. It does not accept a bare tracker ID. The supported local file
  size fits the shared helper's 2 MiB whole-file bound. Both whole-file and server-selected chunked receipts must have a complete accepted journal.
- Learning Common attachment_upload now accepts bounded ASCII text/csv transfer.
  CAP selects that transport only through the exact-approved native transfer stage.

## Two-stage execution

1. Select `native_file` in the compiled task graph. `prepare_transfer(request,
   person_ids, kind, project_root=..., output_dir=..., privileges=...)` requires
   the confirmed exact-number read request, selected canonical IDs and kind
   person_number_file/work_email_file. Assess `add_native_file` with the existing
   shared REST privilege shape plus personSelectionAssessed and
   attachmentTransferAssessed. An attributed assessed state may leave grants
   unverified; successful GET never proves write permission. Known denial blocks.
2. The helper verifies the Run Book, active non-default parent, complete existing
   criteria and people, current create fields, then reads fixed Common tracker
   and upload describe paths through shared GET with Accept */*. It freezes an
   owner-only CSV and transfer preview outside the repository/project. This
   bounded qualification refuses any existing same-type native criterion, so
   repeated testing requires reconciliation rather than an automatic addition.
   It also refuses an existing `ORA_DEST_PERSON_FILE` criterion: some backend
   revisions expose both legacy native-file kinds through this combined type.
   Do not interpret that representation as absence of the requested file kind.
   Existing combined criteria still block new additions. Post-write verification
   can accept the backend-normalized `ORA_DEST_PERSON_FILE` representation only
   for this attempt's unique criterion and independently verified exact linked
   CSV bytes; the combined type alone never establishes the original file kind.
   This guard runs again before transfer, child preparation and child submission;
   it preserves any completed upload receipt without retrying or deleting it.
3. Present the target, CAP, selected people, exact file hash/bytes/rows, transfer
   operations and returned chunk-geometry alternative, unverified grants, and
   the fact that upload alone creates no criterion. Obtain explicit approval
   immediately before `submit_transfer(..., approved_preview_sha256=...,
   approve=True)`. Revalidate the baseline, source, target, binding, implementation
   and 30-minute expiry. Reserve a durable project hash-only attempt marker,
   then execute Common's transfer once. It verifies downloaded bytes and retains
   its private receipt. No automatic resume, retry, cleanup or criterion creation.
4. `prepare_criterion(transfer_preview_path=..., project_root=...)` reads the
   actual verified receipt, refreshes people/root/criteria/metadata and freezes
   a separate one-part child create preview, retaining the server-reported upload
   principal. That principal is receipt attribution, not independent proof of
   the current OAuth actor. Core enforces the executing session's authority;
   a known login/account change requires requalification. The configured target and project binding must remain unchanged. No caller-authored receipt or tracker is allowed.
5. Show the exact nested attachment payload, target, intended people, file,
   additive effect and upload principal. Obtain a new immediate exact approval
   for `submit_criterion(..., approved_preview_sha256=..., approve=True)`.
   The helper refreshes the baseline and creates one criterion through the
   unchanged shared REST client. It journals before dispatch. HTTP uncertainty,
   response mismatch and receipt persistence failure retain the no-replay marker.
6. `verify(preview_path=..., project_root=...)` independently checks the generated
   criterion ID, root and prior-criteria preservation, its one attachment's
   identity, filename, length and error fields, then compares linked FileContents
   bytes (inline base64 or exact same-origin returned enclosure) to the approved
   CSV. Common's bounded download transport handles enclosure bytes and preserves
   REST-Framework-Version=9 from the metadata reads so composite keys retain the
   same interpretation. Use the returned canonical attachment key; do not rewrite
   the URL to another resource or key format. Never infer
   attachment identity from the transfer tracker or sourceId. Failed verification
   does not permit another write. Processing, effective membership and actual
   user access remain explicitly unverified and require their separate workflow.
7. After an uncertain criterion response, use `reconcile_criterion` for read-only
   recovery. Require the exact durable attempt marker, preserved prior criteria,
   exactly one added criterion of the expected legacy or backend-normalized
   file type, and all step 6 attachment
   checks including exact bytes. Only then retain a reconciled private receipt.
   This establishes the current saved state, not attribution of the create to
   this caller when another actor could have written concurrently. Ambiguity or
   a missing/mismatched attachment blocks recovery; never replay the create.
   Create responses are retained privately before response interpretation.
8. `observe_membership` is the native read-only verification continuation after
   a retained criterion receipt. It repeats step 6, requires the root to advertise
   contributorPersonList, then reuses `cap_contributor_verification.read_members`
   for exact-parent describe and complete bounded member reads with opaque row
   keys, typed personId/status metadata and a separate root processingStatus read.
   Compare only the preview's selected canonical people with current ORA_ACTIVE
   members. Return sanitized matched/missing counts. Do not require ORA_PERSON
   criteria for native files or fabricate a loader preview. Missing membership
   stays incomplete; this continuation never submits processing or repeats writes.
   Observed membership proves neither which criterion granted it nor functional
   access or correlated job completion.

All previews/people/payloads/receipts remain private. Project records contain only
sanitized stage/status/hash/count diagnostics. Stages are not atomic: a successful
upload can remain unattached if criterion creation fails. Do not delete or repeat
it without reconciliation and a separately approved action. A new private output
path does not defeat the durable same-target/type/file attempt guard.

Native file sourceId is a backend destination identity, not a person ID and not
necessarily the upload tracker. Do not use it to locate the created criterion;
use the generated criteriaId and verify the nested attachment. A successful
upload alone does not create a contributor criterion.

## Selected read-only qualification

`cap_native_file_workflow.resolve_people` specializes the existing
CAP-PERSON-OBSERVE workersLov read for 1..50 explicitly selected canonical people.
Require current string metadata for PersonId, PersonNumber, DisplayName and
WorkEmailAddress, then use the existing PublicPerson/effective-date finder and
exact PersonId equality query. WorkEmailAddress is a returned projection, never a
query predicate, email resolver or proof that an email is globally unique. Keep
returned people private. Missing/blank email blocks only email-file preparation.

`inspect` additionally validates the existing project Run Book, reuses the
existing direct-person parent/criteria observation and reads that exact parent's
contributorCriteria describe. Inspect the advertised embedded personListAttachment
metadata; missing embedded details are a blocker, not authority to invent a
criterion key or try a different service. These two methods are read-only; only the separate exact-approved stages above may mutate.
