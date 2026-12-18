# Related Materials and notifications

## Intake and request binding

Offer additional settings after activities. Existing attendance, completion and
waitlist adapters retain their contracts. For notifications, offer existing
Fusion defaults and explain that custom recipients, reminders, timing, triggers
and template authoring are not implemented. Retain a custom request for owner
qualification; do not silently translate it into defaults or promise delivery.
`event_extra_settings.notification_intent` blocks custom execution. Defaults
mean no notification mutation and no claim that messages were sent.

Ask for optional Related Materials as file attachments or exact HTTP(S) URLs,
an explicit visibility choice from the current consuming LOV, and optional
title/description. The popup receives text only; attachments come through chat.
Retain descriptors under `state.related_materials`, for example:

```json
{"related_materials":[{"kind":"file","value":"attachments/guide.pdf","visibility":"<selected current LookupCode>","title":"Participant guide"}],"notifications":{"mode":"defaults"}}
```

`event_detail_readiness.collect` includes the normalized `materials_intent` and
`notifications_intent` both as outputs and in its `qualified` result.
`event_intake.apply_policies` automatically retains these qualified sidecars;
hosts preparing requests directly use `event_extra_settings.apply(request, readiness)`
before Core capture to preserve them outside `inputs.event`. Include
them in review and preserve them in the derived activation request. For bulk
workbooks, retain one sidecar per stable Event Reference; do not insert these
files/URLs into Data Loader cells or imply workbook-only upload support.
Never amend an already submitted creation request or its fingerprint.

Files must remain within the intake workspace; retain size and SHA-256. The
25 MiB local guard is not a certified Fusion limit. URLs are syntax-checked,
never fetched. No automatic visibility expansion or omission is permitted.

## Separate post-Draft addition

`scripts/event_related_materials.py` implements a separate Event attachment
route, following the Resources metadata-create/enclosure-PUT pattern. It does
not reuse Resources endpoints. Current Event Describe exposes:

- `learningEvents/{number}/child/relatedMaterials`, with `visibility`;
- nested `relatedMaterialsBinaries`, containing `DatatypeCode`, `FileName` or
  `Url`, and optional `Title`/`Description`;
- file `FileContents` enclosure GET/PUT actions.

This is different from Event Cover Art/Trailer `assets/assetBinaries`. Cover Art
and Trailer still use the tracked upload route; their rejected inline payload
does not establish a Related Materials runtime contract.

1. After verified Draft creation, call `retain`, `request`, then `prepare` using
   current principal/target-bound Event update access and CAP evidence. Refresh
   current Describe and the consuming `ORA_WLF_LRN_ATTACH_VISIBILITY` LOV.
   `prepare` checks nested writable/required fields, active visibility code,
   exact Draft number/ID, owner links and fully paginated duplicate filenames/URLs.
2. Show `session.preview`, including environment, Event, visibility, exact nested
   POST payload, retained file size/hash and any following enclosure PUT/readback.
   Obtain explicit approval immediately before this separate asset operation,
   as required by repository AGENTS.md for non-Core-loader mutations.
3. Authenticate `EventMaterialClient` through Core before approval. Call `approve`
   with the exact displayed preview fingerprint, then `execute` once, supplying
   an empty journal and a durable `save` callback. Exclusively create the journal
   before dispatch and retain its fixed path across resumes. A saved receipt is
   not a replacement for the in-memory approved session.
4. Execution revalidates access, parent, file, LOV and metadata, then POSTs one
   visibility wrapper with one nested binary. FILE metadata is followed by one
   PUT to the exact returned binary enclosure. WEB_PAGE creates metadata only.
   No parent Event/activity mutation, enrollment or notification call occurs.
5. Independently verify exact visibility, URL/filename/title/description and
   attachment processing state. Files also require downloaded length and SHA-256.
   Preserve the verified journal as `material_receipts` on the derived request.
   Activation freshly verifies every retained material before its own load.

No automatic POST/PUT retries, overwrite, deletion or rollback. On failure retain
the attempted stage, returned item/enclosure and safe diagnostic correlation.
`verify(reads, request, journal)` is GET-only recovery for a known returned item.
Missing item identity requires read-only reconciliation and an explicit new
decision; it never permits replaying the old approval. Parent success and
material failure are separate outcomes.

## Acceptance boundary

The tracker raw-array correction and Related Materials adapter have local
regression coverage. These changes do not claim successful previously observed target uploads.
The previous FND-2418 journal remains immutable and cannot be replayed.
Any corrected live retry needs fresh reconciliation, metadata/access validation
and the exact changed preview approval. A successful runtime response and
independent readback are required before calling the gap resolved live.
