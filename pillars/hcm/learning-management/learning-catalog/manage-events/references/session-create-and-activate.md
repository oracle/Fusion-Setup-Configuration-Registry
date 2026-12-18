# Events create and activate through the live Data Loader session

Functional baseline: implementation requirement requirements, version 14, Events / implementation requirement, updated 2026-10-14. This implementation covers Event creation and in-person Event activation with applicable audience checks. Other lifecycle and private-audience operations retain their existing capability boundaries.

## Intake and preparation

Use `event_intake.normalise` for disclosed Public/Draft defaults and the system-default CAP proposal. Preserve explicit CAP and custom-number choices. Resolve the CAP through its owner; do not infer it from its display name. Resolve target-supported subtype, delivery, effective UI defaults, classroom, and every applicable reference. Never infer schedules or resources from a title. An explicitly approved title-copy rule may fill activity titles.

Offer the separate UI-labelled Events/Activities workbook through `event_workbook.write_template`, using the current target's registered parent/activity schema. Its input references link activities to one intended event; they are not product identifiers. Accept equivalent natural-language or readable-file input. Missing details may remain in a proposal; required execution fields cannot be skipped.

Core owns source validation and XLSX-to-loader conversion. Prepare its technical source from the resolved business rows, including only live registered columns. `event_workbook.source_records` returns those input rows; it does not serialize a DAT or ZIP. Keep generated learning/activity identifiers out of create data.

Automatic numbering requires current verified EventImportKey and EventActivityImportKey alternatives. Generate internal keys once, retain them outside `inputs.event`, and bind all later evidence to that final request. Do not generate CSEVT/OLC numbers. Preserve explicit custom numbers and their uniqueness checks, but do not execute the ADF REST custom-parent/import-key-activity combination: live previously observed target request 204590 failed parent linkage and terminal processing. Exact-number/title reconciliation found no event. `event_activity_contract` blocks that combination until its owner qualifies a complete same-load graph; do not replace the supplied number, retry automatically, create the parent first, or use direct REST. Non-ADF mappings still require their own current contract and do not inherit live certification from offline tests. Empty ADF REST attribute collections require exact matching APEX key evidence and current template/Describe; a column name alone never proves key behavior.

## Declared read-only preparation

Run `catalog_foundations.collect` for the selected active project/Run Book and explicit environment properties. It collects identity/access, registration, all-section schema, applicable DFF/profile/CAP observations, Event/activity mapping, and requested resource evidence. Additional foundation requirements remain blocking until their owning workflow supplies current evidence. Disabled, expired, ambiguous, or inactive references are not accepted. Every in-person activity must resolve its own classroom and schedule window. Use AM/PM finder clock inputs while preserving ISO Data Loader timestamps. Undefined booking status blocks; no acceptance override is supported.

For activation, retain the exact existing event number/ID and current persisted definition. `event_activation.collect` follows the returned activities link and validates the supported public Draft, activities, current CAP, status writability, and live enabled Active code. Preserve all omitted business fields by preparing only the parent key and status. PATCH also requires the registered `effectiveOf=RangeMode=UPDATE` transport control. This header must occur exactly once in the current template; it is not a business input field. Missing date-effective registration blocks source preparation and captured-input approval. Resource validation remains separate and mandatory.

## One live Core connection

Start `scripts/event_session_runner.py` from the Catalog directory with `--source`, `--request`, `--evidence`, `--task-context`, `--sequence`, `--properties`, `--run-config`, and a new project-scoped `--checkpoint`. The runner starts Core with `--interactive-session`, `Manage Events`, and `CUSTOM_EVENTS`. It verifies the selected task and active environment/Run Book binding.

The Events adapter consumes only the Core event from that retained connection. `event_capture.validate` checks registered sections, ancestry, headers, actions, scalar values, numbering controls, exact parent/child rows, and full intent coverage. Create requires one Draft and all its scheduled activities in the same load. Activation permits only the validated parent status update.

`catalog_preflight.assess(..., event_event=<live capture>)` derives missing registration/graph findings from independently collected metadata and exact captured rows. Existing owner findings, including failures, are never replaced. Access, CAP, DFF, profile, resource and lifecycle checks remain independent. No saved archive hash or preflight envelope authorizes a current session.

Evaluate every current Task Hook resource in order; submit the results, request Core's preview, and display its Markdown verbatim. Keep the process and preview ID alive. After the user's contextual approval, send the current approval through that same handle. Source edits, cancelled/expired sessions, lost connections and changed intent require fresh validation/approval. Core creates payloads in memory after approval and attempts upload/initiation once. There is no direct REST create, parent-first workaround, saved-approval reconstruction, or automatic write retry.

## Results and activation

Use the runner's emitted `approvalQuestion` verbatim for user confirmation;
do not manually restate schedules or other business values. It includes Core's
unchanged Markdown and the validated action, target and complete business scope.
For approval, pass the actual question from the user's response as
`presented_context`, alongside the current `previewId` and `user_authorized`.
The host rejects missing or different presented context before reserving an
attempt or sending approval to Core. Keep this confirmation in the retained
session; never reconstruct it from saved files. A changed proposal needs new
validation and exact approval. Core still exclusively owns upload/initiation.

If Windows console wrapping corrupts the long `approvalQuestion`, request
`{"command":"confirmation"}` on the same live host. Decode all short ASCII
`confirmation_chunk` frames, verify the declared count and completion marker,
and use the recovered question verbatim. This is a read-only rendering of the
retained confirmation, not a new preview or approval. Do not repair wrapped text
by manually restating its business values.

Before reserving an attempt or sending Core approval for parent updates, activity changes, audience associations or activation, repeat current operator/access and applicable owner reads. Parent updates compare the complete persisted baseline. Activation rechecks Draft state, visibility, CAP, all activities and the exact Private audience; schedule/resource readiness must still pass. Changed or expired evidence blocks submission and requires refreshed validation/approval. These reads do not renew the approved evidence or reconstruct a Core session.

For status-only activation with unchanged saved schedules and instructor
assignments, resource readiness checks instructor identity, person eligibility
and Active status without calling instructor booking availability. Record
"Not revalidated: saved-booking exclusion unavailable." and no availability
code; do not report Available. A fresh complete activation snapshot and exact
saved activity IDs/numbers are required. New activities, rescheduling, timezone
changes and instructor changes retain mandatory availability validation in
their separate maintenance/create workflows. Classroom availability, capacity,
provider checks and Fusion's own activation validations remain applicable.

Return accepted initiation as acceptance, not creation success. The synthetic configured target acceptance workflow separately checks the requested load status/errors and retrieves the receipt-correlated event number. `event_readback.verify` checks parent status, subtype, CAP, visibility, all activity identifiers/schedules/resources, and requested capacity/waitlist values. Preserve and report partial or mismatched outcomes; reconcile uncertain submissions before further writes.

The returned activities link must identify the exact parent event number and
its complete, unfiltered activities collection. Another Event's link, even under
the same Events resource, cannot satisfy readback. Framework v9 and matching
legacy links remain supported.

Only after verified Draft creation prepare a fresh activation request, current evidence, and a new live Data Loader session. Activation is a distinct approved update. A failed or missing activity blocks it. Do not activate through direct REST when loader support or prerequisites are missing. Retain successful Drafts; deletion or cleanup requires its own supported request.

## Acceptance coverage

Map the current six requirements groups independently: EVT-AT-01 template/intake; EVT-AT-02 parent/multiple-activity creation and delivery; EVT-AT-03 defaults and metadata; EVT-AT-04 private audience (separate loader session); EVT-AT-05 validation/duplicates/partial outcomes; EVT-AT-06 user control and activation (other lifecycle actions not expanded here). Unit passes are not live certification. Record actual configured target single- and multi-activity Draft/activation results and remaining platform blockers separately.

## Administrator catalog verification

Report persisted REST status and administrator catalog search visibility separately. Successful Draft/Active readback does not prove the search index contains the event. For end-to-end UI acceptance, verify the exact event number in the intended administrator catalog on the same environment, checking filters and access. If absent, preserve the existing event and investigate publication fields, CAP/access and search processing. Do not recreate or reactivate it as a visibility workaround.

The configured target multi-activity case OLC539111 was absent from administrator search despite Active REST readback. A separately user-approved one-time global fa-hcm-learningitem OSCS ingest (161865) succeeded, after which exact-number UI search returned the event. The current [final optional indexing policy](automatic-indexing.md) asks once after
all requested loads and readback are complete. Run the exact global ingest only
on explicit final consent. Do not verify from the UI. Earlier combined approvals
are historical evidence, not the policy for new loads.

## Windows terminal delivery

For an attached Windows terminal, send each complete JSON host command once with
`\r\n\r\n` as its line ending. A local 2,713-character probe showed that a single
carriage return could remain buffered; the doubled CRLF delivered the JSON
immediately. The host ignores blank lines. This is transport framing only and
never replaces the exact preview, presented context or user authorization.
If acknowledgement is missing, flush only a blank CRLF and poll the same handle;
never resend an approval or assume submission from a successful stdin write.
Inspect the attempt checkpoint and receipt before further writes. Expired
validation still requires a fresh session and approval.
