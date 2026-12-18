# Existing-item metadata and CAP updates

This is the current task-owned Data Loader route for one or several exact SPL
numbers. It extends sparse parent maintenance to existing Web URL, AICC URL,
PDF, video, presentation and supported SCORM content. Creation, content replacement,
provider-managed learning, private audiences and destructive lifecycle operations
keep their separate contracts.

## Preparation and approval

1. Enter through the implementation router and active project/Run Book. Preserve
   each exact number, requested text, and destination CAP name. Use
   `self_paced_update_intake.normalize` and `to_request` for business rows; source
   table selection uses Number and does not require a new title or source URL.
2. Verify identity and current read/update privileges with the declared Core
   readers. Resolve every existing number independently to its returned item and
   technical ID. Retain its **current** CAP in `cap_number` throughout preparation.
3. Use `catalog_foundations.collect`. Collect the complete deployed loader
   template, all registered attribute/component details, and public Describe.
   `self_paced_registration_audit.observe_ordinary` owns explicit-number create
   and PATCH observations. A request-bound semantic fingerprint covers all
   sections, including unused children. Never substitute technical pass flags.
4. Before ordinary PATCH qualification, collect date/header evidence through
   `self_paced_date_transport.collect`. The public `DateEffectivity` is a lookup
   display value, not the VO mapping's internal date code; null does not establish
   `NON_DATED`. Require the current ADF_REST resource and VO mapping identity.
   The declared reads are the exact business object's returned `MetadataOverride`
   enclosure (from `links` or `@context.links`) and its root
   `child/childBusinessObjects/{BusinessObjectId}/child/attributes` collection,
   restricted to the three date controls with `AttributeName`, `AttrMapId`,
   `BusinessObjectId`; reviewed version 1 owner evidence also requires
   `VoMappingId`. Version 2 validates it if returned, without requesting an
   unavailable public attribute. Use `FoundationReads` and the unchanged
   Core REST client on the selected environment. The override must be bounded
   JSON declaring `EffectiveDated=Y`; ambiguous links, absent/forbidden content,
   malformed values and conflicting mappings remain distinct blockers.

   Ordinary updates collect version 2 public-contract evidence automatically;
   they do not require an unavailable private database report. This validates
   current registration and the documented transport contract, without claiming
   private persisted mappings or runtime execution were observed. Follow the
   [date evidence contract](../../references/date-effective-loader-boundary.md#spl-evidence-contract).
   Optional independently reviewed owner evidence remains supported and must
   validate if supplied. Invalid owner evidence cannot be silently discarded.
   Completion independently refreshes current public date evidence.
5. Read all parent settings, complete child pages, counts, pending changes and
   messages. For uploaded content, follow only returned content and attachment
   links. Preserve attachment ID, filename, MIME type, length and category.
   This path verifies identity/metadata and never claims a byte digest without
   reading bytes. Existing external AICC URLs retain their player and completion
   settings. Do not launch learner URLs, re-upload files, or schedule media
   processing for a metadata-only update.
6. CAP replacement uses `self_paced_cap_replacement`. Resolve the destination
   through the CAP owner independently of current-item scope. Require an Active,
   processed destination (or the verified seeded default contract). All-items
   privileges or an attributable HCM Security destination-eligibility report are
   required. Explicit denial always blocks. Do not relabel current CAP access as
   destination access. Required DFF, learner impact and all other gates remain.
7. Present exact before/after changes and the eligible indexing job in the final
   Core preview. One approval covers the disclosed load and unchanged conditional
   follow-up. Immediately before sending it, re-read each exact baseline and CAP
   choice. Any drift requires a new preview. The checked baseline must be at most
   60 seconds old when submission starts. Record uncertainty before the single
   possible approve/send; never replay an uncertain PATCH.

`self_paced_batch` v2 supports homogeneous existing-item updates or separately
approved Draft activations. Each member
has one parent PATCH row, its own number/ID, request fingerprint, baseline and
readiness. V1 create batches and historical receipts retain their original rules.
No create import key, new content row or attachment row belongs in an update
batch. The complete captured batch is checked before per-item projections.

## Completion

Use the original shared receipt and aggregate line/object counts. Read each item
independently and compare exact changed fields, preserved parent settings,
content configuration, attachment identity, associations and history. Partial
successes remain separate from unresolved rows. Never replay the batch to repair
one failed item.

`spl.public-metadata-update.v1` automatically evaluates supported Open/Private metadata
updates with zero usage, no where-used dependencies and no pending changes or
messages. The content association must remain independently verified. Nonzero
usage or dependencies require their existing impact owner; do not infer an
exemption from administrative intent or Draft status.

An Active metadata update may disclose one global OSCS Learning item ingest in
its exact preview. This is separate from item processing and from specialist
search verification. Draft-only metadata updates need no indexing or media job.
Legacy consent cannot authorize a new update's jobs. Recovery uses the original
receipt-bound authorization and job journal. The monitor continues both creates
and updates into operation-specific verification.

Language projection remains bounded by its existing qualified Web URL contract;
other content-language effects require their declared projection owner.

Public API contracts: [SPL PATCH and Effective-Of header](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-learningselfpaceditemsuniqid-patch.html).

## Visibility and straightforward fields

Sparse updates support Ideal learner, title, short/long descriptions, learning
objective, expected effort, publication/feature dates, and Open/Private visibility.
Current field writability, registered mapping, scalar/range checks, complete
baseline and impact gates apply to each field. Existing Private non-provider
items use the same path; do not require public visibility to edit their metadata.
Visibility omission preserves the current value. Private maps to `PRIVATE`; Open
to `PUBLIC`. The final preview shows the exact old/new visibility. This parent
PATCH does not add/remove audiences. Override flags remain independent Y/N
fields, with the same baseline/usage impact checks. Audience maintenance retains
its separate owner and authorization.

[Oracle's existing-item Private update example](https://docs.oracle.com/en/cloud/saas/talent-management/ladqa/how-can-i-make-imported-self-paced-learning-private-and-define-audiences-using-user-groups.html)
uses `learningItemVisibility=PRIVATE` with `Effective-Of: RangeMode=UPDATE`.
Course title/number inputs remain a separate relationship; they never become
parent PATCH attributes. Course association follows the Course owner, preserving
the metadata update receipt and requiring that association's exact preview.

## Automatic readiness for existing-item updates

`self_paced_update_readiness` evaluates the collector's current raw loader and
CAP observations for updates and Draft activation when no separately reviewed owner finding was supplied. It
requires a satisfied exact SPL snapshot, matching ADF_REST business-object and
template identity, requested PATCH mappings, and current observation envelopes.
It normalizes only the Core-defined source-reference headers omitted by the
existing serializer. No new write privilege follows from a metadata read.

For an unchanged CAP, require exact owner response, current all-items maintenance
privilege and scope, Active/Everyone state, and successful processing or the
observed seeded-default null-processing contract. A replacement uses the
existing destination-access evaluator. A supplied owner finding is never
silently replaced. Missing/mismatched observations continue to block. Final
captured-input validation, immediate baseline check and exact approval remain
separate mandatory gates.

## Add Evaluation to an existing item

Use [the standalone Evaluation Data Loader route](existing-item-evaluation.md) and
`self_paced_evaluation_session.py`. It adds one feedback child after preservation
and exact approval checks; it does not use the ordinary parent update/create runner.
