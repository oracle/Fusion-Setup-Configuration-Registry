# Participant person-list attachments

Manage User Groups supports new Participant selection rules for **Person Number
List** (`ORA_PERSON_LIST`) and **Person Work Email List** (`ORA_PERSON_EMAIL_LIST`)
through `learningOrganizations` Data Loader. A rule retains its selected type
and owns one person attachment. This does not create `participantPersonList` or
`managerPersonList` materialized members. Managers remain direct resolved people.


## Execution qualification

The native row builder is preparation support. Direct inline `FileContents`
loading has not established a working User Groups file-list processing contract;
a live attempt failed during document handling. Do not present this route as
production-qualified or repeat it merely because the attachment child is enabled.
The UI uses a deferred uploaded document referenced by `AsyncTrackerId`. Establish
an equivalent supported document-staging/processing contract through Data Loader
before enabling further live creation. A tracker or document ID must be returned
by that supported operation, never invented or copied from another run. Direct
REST upload is not an authorized substitute. Ordinary direct-person User Groups
and other previously qualified attachment workflows remain unchanged.

## Prepare the source

1. Read the existing User Groups workbook with the normal `--attachment`
   registrations. Details accepts inline values or `file:<basename>`. Keep all
   existing TXT/CSV/XLSX safety, size, entry-count and source-checksum checks.
   The parser expands entries for validation, not for final serialization.
2. Resolve every entry through the existing Audience person resolver on the
   selected target, including fresh PersonId verification for work email. Retain
   exact input/target evidence for every row. Resolve duplicate identities across
   lists and direct participant rows before preparation; no partial file or
   silent deduplication. Keep identifiers and file bytes in private runtime storage.
3. At the normal Core metadata step, refresh the published `learningOrganizations`
   template. Confirm that the participant person-attachment resource is enabled
   for create; verify Describe create-writability and registered payload/URL
   mappings for `DatatypeCode`, `FileName` and `FileContents`. `UserName` is service-owned;
   its appearance as mandatory in the template does not authorize writing it.
   `user_group_person_attachment.attachment_section` requires exactly one child
   of `participantCriteria` exposing these file fields and `AttachedDocumentId`,
   with criterion `criteriaId` LOCAL, attachment `criteriaId` PARENT and attachment
   `AttachedDocumentId` LOCAL. Both components must support MERGE. Missing or
   ambiguous metadata is a catalog mismatch, not a reason to use direct REST or
   silently expand the list into Person rules.
4. Call `user_group_person_attachment.prepare_children(intake, resolved_members,
   target=selected_target, schema=current_core_schema)`.
   It reuses all existing resolution checks, then groups validated entries by
   original workbook, sheet, row and intended group. It normalizes the file to
   headerless UTF-8 TXT, one exact person number or work email per line, retaining
   leading zeros, email case and entry order. Each source rule gets one criterion
   POST and one attachment POST in `children`. The criterion preserves the list
   `sourceType` and omits `sourceId` and `reportName`; Fusion owns the destination.
   Attachment rows use `DatatypeCode=FILE`, `FileName`, base64 `FileContents`. Omit read-only `UserName`, including when advertised as
   mandatory. For these two list types the UI create contract omits top-level
   `sourceId`; the generic mandatory flag is not a caller-input requirement.
   Keep the local `criteriaId` on the criterion and its attachment for loader
   linkage. Omit `AttachedDocumentId` from every new attachment's values: Fusion
   generates it. A numbered placeholder can pass into the REST create payload
   as a real ID and collide with an existing attachment. Keep the live template's
   surrogate column and mapping; its create cell remains blank, so no BO change
   is needed. Reject a supplied attachment ID during preparation and capture
   validation. Attachments use the exact source criterion key, not the group ID.
   This file format/mapping needs current
   target qualification; no live acceptance is implied by local tests.
5. Pass these children to `user_group_validation.prepare_group_workbooks` with
   the same schema. It validates rule/file pairing before partitioning by group,
   preserves group import-key or verified title linkage on criteria and serializes
   all sections with the existing Core workbook writer. A new group, its managers,
   list rules and files belong in the same source/load per group. The existing
   per-group split policy is unchanged. Never stamp group-title/import keys onto
   an attachment unless the current registered mapping declares them.

For an existing group, use its fresh resolved identity and existing-group parent
key registration checks before constructing the same **new** criterion/file
pair. The workbook Changes adapter still expands Add lists into direct-person
maintenance requests; it does not yet invoke this native adapter automatically.
Use the explicit native creation flow for an attachment request. Replacing,
deleting or updating existing files is outside this create contract.

## Capture, submit and verify

Keep the original preparation in memory through capture and verification.
`validate_capture(prepared, actual_core_captured_sections, schema)` compares
exact list types, local criterion/file linkage and file bytes; invoke it before
the final Core preview. Existing root, manager, title uniqueness, registration,
privilege, duplicate and task-rule checks remain required. Show selected list
methods, counts and file names in the preview without printing base64 or people's
identifiers in diagnostics. All mutations go through Core Data Loader with its
single approval and automatic status polling.

After loader success, independently read the exact group and its complete
participantCriteria collection through the selected Core GET workflow. Require
the requested list type and generated criterion/destination identities; do not
match a new list by a guessed sourceId. Read its child person attachment using
the advertised same-target links, verify a generated AttachedDocumentId, correct
criterion parent, FILE metadata and the downloaded file checksum against retained
prepared bytes. Do not equate an attachment count or loader success with matched
file content. Retain parent/criterion/attachment IDs and sanitized checksums in
the result; keep raw people and response bodies out of reusable skill files.

Use the existing approved Reconcile User Groups follow-up after verified setup.
Read the complete materialized participant list and reconcile the expected
resolved PersonIds against the processed group. Report setup/file verification
separately from membership processing; pending processing or incomplete reads
must not be reported as verified membership. Resume the original receipt on a
poll timeout; never recreate the group or replay the attachment load to poll.

## Explicitly selected deferred transfer trial

When the user explicitly selects the separate-upload approach, use Learning
Common's `attachment_upload.py` with a privately staged, validated UTF-8 TXT
roster. The shared helper supports `.txt` and `.csv`; list parsing, identity and
duplicate checks remain owned by Audience. This is REST document transfer plus
Data Loader group creation, not a Data Loader-only workflow. Do not select this
route for a user who requires all mutations through Data Loader.

Read the current tracker/upload Describe through Core REST (`Accept: */*`), then
prepare the immutable transfer plan with the shared helper's `--dry-run` mode.
Show the exact target, staged filename, byte length, checksum and planned tracker,
file-upload/reassembly and download-verification operations. Obtain approval for
that exact REST transfer before `--execute-approved-sha256`. The existing helper
owns Core authentication, write journaling, no-replay and download checksum checks.
Null chunk geometry may select the current-qualified whole-file multipart route;
never invent chunk geometry or repeat an uncertain transfer. A verified upload
creates a document/tracker only, not a User Group.

After `verified_upload`, call
`user_group_deferred_attachment.prepare_deferred(prepared_native_children,
receipts_by_attachment_row_ref, target=selected_target,
principal=authenticated_principal, schema=current_core_schema)`.
The binder requires the shared uploader's exact target/principal/file receipt,
accepted transfer journal and matching downloaded bytes. It replaces inline
`FileContents` with the returned `AsyncTrackerId`, retaining the selected list
sourceType, FILE name/type and shared `criteriaId` linkage. Keep generated
`AttachedDocumentId` absent from the new attachment values. No UserName, fabricated
sourceId or binary bytes belong in that tracker-only row. Require current
create-writable and registered `AsyncTrackerId` before capture.

Pass the returned `children` and `deferred_bindings` to `prepare_group_workbooks`.
The normal Core source/schema/task checks and exact live Data Loader approval
remain separate and authoritative. Verify the resulting group, criteria, attached
file and reconciled participants before claiming success. This User Groups route
remains a trial until independently verified in the selected target. The SPL
transfer receipt does not certify User Groups list extraction.
