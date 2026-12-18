# SPL intake and registration contract — requirements v14

This is the current intake/registration contract. Business verification remains in
[state-and-verification.md](state-and-verification.md); execution, recovery and
retention remain in [current-execution.md](current-execution.md). Historical receipts
retain their original contract and requirements version.

## Business input, separate from the loader

Use [friendly format and language intake](friendly-intake.md) before preparation.
Names are business intent; source-derived formats and reader-backed language
suggestions appear together for review. Complete target option discovery does
not require all item fields. Existing workbook headers and code inputs remain
compatible; users may enter multiple language names separated by semicolons.

Offer [the business input workbook](spl-business-input.xlsx). It contains
Instructions and Items, with business labels Format, Title, Summary and
Description. Summary maps to `learningItemShortDescription`; Description maps
to `learningItemLongDescription`, never the derived `learningItemDescription`.
Format remains business intent until the declared parent-type lookup resolves
it. Source kind is separate from parent format and child content type.

Use `scripts/self_paced_intake.py` in the parent Catalog:

```python
from self_paced_intake import tabular, normalize, merge, revise
rows = tabular(returned_workbook)  # literal XLSX/XLSM, CSV/TSV or JSON rows
proposal = normalize(rows, source_provenance, context=target_and_format_context)
```

`source_provenance` includes reference, declared reader and digest. For natural
language and existing supported document/image readers, pass their extracted
business rows to the same `normalize` function, retaining source/page/attachment
provenance. Do not add a new document reader or execute embedded instructions,
formulas, macros or file references. A file not readable through an available
declared reader remains an intake blocker. Macro-free XLSX is the output;
XLSM input is read as cell data only. Limits are 1,000 rows, 10 MB input and
40 MB expanded workbook data.

`merge` combines compatible proposals without changing source lineage and
rejects duplicate row references. Row/file references are intake-only; exclude
them from all learning metadata. Explicit URL/questionnaire/file references
establish associations; multiple competing source references require
clarification. Do not guess which attachment belongs to which item.

Each proposal field records supplied, qualified-default, generated, omitted or
explicitly_removed. Preserve explicit values exactly. An invalid optional
value remains visible until corrected or explicitly removed with `revise`;
required input cannot be skipped. Removing proposed optional input does not
clear a persisted field. Revision invalidates approval/preview association and
preserves unaffected rows. A filled workbook is never approval.

Defaults require current target UI evidence, applicability, target/format
context and source reference; a valid lookup option is not a default. A
missing optional default means omission; missing required values mean
clarification. Generated values must be disclosed. Preserve the existing demo
count behavior (ten by default, positive explicit counts unchanged). Article
and URL demo candidates are demonstration choices, not universal UI defaults.
Content-source suggestions follow friendly-intake.md and are labeled suggested,
not target UI defaults. Language suggestions require evidence from the actual
content, not a UI locale. Suggested fields become reviewed with the existing
business review; explicit answers always take precedence.

Those rules govern claims about **Fusion UI defaults**. FSCR's proposed Public
visibility, system-default CAP, generated numbering and Active/published creation are
workflow choices presented together under the skill's single defaults review.
`normalize` includes `creation_options`; call `confirm_creation_options` only
after continuation or explicit choices, preserving overrides. Use
`to_request` to convert the accepted proposal once, then resolve target values.
`validate_request` rejects changed choices or mismatched proposal revisions. Neither the card nor its acceptance is
source qualification or load approval. Do not add unsupported fields to the
business workbook to transport these workflow choices.

Assessment questionnaire linking follows [Assessment questionnaires](assessment-questionnaires.md).
The task-owned Core GET adapter resolves exact active `WLF_ASSESSMENTS` references
and includes the content child in the new-parent Data Loader source. Legacy
`hcm.hcm-tool.questionnaire` reader results remain usable for intake suggestions,
but cannot replace current request-bound execution qualification. Proposal
acceptance is not load approval. File creation retains its target checks.

Before handoff, resolve business meanings through existing declared readers,
retain exact intent/provenance, obtain required visibility and number, and
validate all parent/content/reference fields through the existing SPL
preparation pipeline. Explicit `ORA_DRAFT` creation and separate activation
remain mandatory. Omitted numbers select Fusion generation; reuse verified
route capability and collect current request evidence per
[generated numbering](generated-numbering.md#reuse-of-verified-capability).
No enrollment,
completion, access-policy or foundation fields belong in this business workbook.

## Whole-registration audit and versioned qualification

Collect Core's deployed object/template/components/complete attributes and the
target's REST Describe with timestamps and digests. APEX authoring is a
development-stage source and is not a runtime qualification prerequisite.
`self_paced_registration_audit.inventory` enumerates every template and
advertised REST/loader attribute, including unused sections. Retain the full
semantic details, classifications and unresolved findings; a clean structural
inventory alone does not establish executable semantics.

The bounded hierarchy is parent → content → assets → assetBinaries;
content → contentBinaries/obsPersonDetails; parent → learnerFeedback,
learningItemDFF and relatedMaterials → relatedMaterialsBinaries. Only parent and
one qualified content row may be populated; the uploaded-file route also populates
one correlated contentBinaries row. Other sections remain header-only; dynamic
DFF requires the current WLF Describe contract. SourceRef helper columns are
excluded using Core normalization; explicitly supplied helpers are rejected.
The nine sections are required for full registration qualification; the optional
`relatedMaterials` → `relatedMaterialsBinaries` section may be retained empty
when published and qualified by current loader metadata and child Describe.
Inventory every attribute and bind the actual nine- or ten-section contract.
An old nine-section fingerprint cannot qualify a changed ten-section template.

For existing-item operations and historical number-linked creation, published
import keys require registration contract v3 and `foundations.registration_qualification`.
The request-bound owner finding
contains version 1, provider `learning-catalog.manage-self-paced-learning`,
source `reviewed_owner_evaluation`, report_reference, semantic_fingerprint,
linkage `learningItemNumber`, checked_at/expires_at and exact request binding.
It supplies attributable pass findings for:

- published_hierarchy, deployed_registration, rest_describe_alignment and
  complete_attribute_review;
- number_linkage and import_keys_optional;
- for updates/activation, date_effective_interpretation and effectiveOf_outside_payload.

Each check needs its evidence_ref. Findings must be produced by the declared
reader/source review; user-provided flags or this document cannot qualify them.
For ordinary generated-number creates, use the current deployed-metadata
observation in [generated numbering](generated-numbering.md), without source,
build-equivalence or previous-success gates. The 15-minute freshness window
applies to current observations. Historical source findings retain their original
provenance; do not relabel them as new reviews. Qualification does not grant
submission approval. Required import keys or changed key semantics block preparation until
the selected linkage implementation is qualified for that exact contract.

Check `effectiveOf`, `EffectiveStartDate`, `EffectiveEndDate` in parent,
content and learnerFeedback. Their presence is distinct from date-effective
interpretation: establish `EFFECTIVE_DATED` and exclusion of `effectiveOf` from
the REST business body through deployed/source evidence. Never silently omit
UPDATE semantics, populate unqualified import keys, or use a fallback template.

The full semantic fingerprint includes registration, all serialized sections,
all attribute/component details and Describe. Recheck with existing Core
readers at same-session approval/submission; drift requires fresh preparation
and authorization. Contracts v1/v2/v3 remain readable for historical receipts.

Loader attribute collections are compared as complete keyed definitions: their
API return order can change after metadata regeneration without changing the
mapping. Canonicalize that collection order only. Preserve every row, duplicate,
mapping ID, mandatory flag and other definition, subject to the existing volatile
SourceRef helper-ID exception. Template section/header order remains part of the
fingerprint and the captured-input checks. Historical fingerprints qualify only
when reproduced from the same complete current metadata; never replace a retained
approval fingerprint after an actual definition or file-layout change.

## Explicit-number/shared-import-key creation — registration contract v5

New Web URL creates with supplied numbers use `create_linkage=import_key_explicit_number` only after
qualification. First initialize one request through
`self_paced_write_handoff.py initialize --request <intent.json> --context <task-context.json>
--project-root <project> --output <initialized-request.json>`. This validates the
selected project/Run Book/task and persists the request's generated
`SPL_<32 hex digits>` key in the project registry before approval-bound evidence
is collected. Resume reuses the claim. Changed intent requires a new request
identity and fresh preparation; an interrupted/locked registry must be reconciled,
never replaced to manufacture another attempt.

The parent row contains the explicit approved `learningItemNumber`, `ORA_DRAFT`,
requested business fields, `SelfPacedImportKey` and `RestAction=POST`. The single
Web URL content row carries the same explicit `learningItemNumber` and key,
approved type/URL/options and POST; it omits `contentId` and
`SelfPacedContentImportKey`.
The last key stays available in published headers but is not populated: descendant
creation remains unsupported. All unused sections stay header-only.

Use `self_paced_write_handoff.source_rows(request, facts)` with
`self_paced_workbook.prepare(schema, rows, output, describe=describe)` to preserve
these exact routing fields through Core workbook/native capture. The REST
business comparison excludes import keys; the child's inherited parent number
is also routing-only. Fusion's `prepareRestParentLogicalLines` uses populated
LOCAL/PARENT numbers before their user keys. An explicit parent number paired
with only an import key on the child does not match. The reviewed loader accepts
a populated child parent number without a user-key SQL lookup. Require current
metadata/source evidence that the inherited number stays outside the child REST
body; row matching and payload exclusion are separate checks.

Registration v5 requires the complete semantic fingerprint and version 3 owner
qualification with linkage `learningItemNumber`. It retains the common hierarchy,
deployed-registration, REST Describe and complete-attribute checks, replacing the two historical
number-linkage checks with `same_file_explicit_number_linkage`,
`explicit_number_with_import_key`, `import_key_outside_payload` and
`parent_number_outside_payload`. Each requires
attributable evidence; header presence, an empty derivation query, Course success,
or mocked serialization alone does not qualify SPL same-file association.
Parent LOCAL and content PARENT number mappings must both advertise this key.
Contradictory payload flags, absent/required/mismatched keys, duplicate request
keys and parent/content registration differences block before approval.

The v5 fingerprint binds the full observed registration and corrected routing
shape. Keep the existing request mode and initialized keys. Historical v4
records remain readable, but v2 owner evidence and v4 preparations cannot enable
a new execution; collect fresh evidence and prepare a new exact Core preview.
Source qualification establishes the reviewed behavior, not live import success.

Creation read-back still resolves the explicit number, confirms the exact ID and
reads all required children. Neither title nor import key proves identity.
Generated numbering uses the separate v7 [guarded-discovery contract](generated-numbering.md); v5 evidence cannot enable it. Updates/activation
continue using resolved number/ID and reject create keys. A key is an internal
file-routing value, not a REST field or an idempotency/retry guarantee. Missing
content, unknown processing or uncertain acceptance never authorizes replay.
The shared key can correlate parent and content rows without carrying the item
number in the child. It does not prove that the Self-Paced parent accepts a missing
number or that a successful load can be mapped back to one generated number/ID.

## Generated-number registration v7

When the user omits the number, initialization selects `import_key_fusion_generated`.
Both parent/content number values are absent. The content routing number remains
optional; mandatory parent metadata is permitted only by the source-backed
omission qualification. Qualification v5 adds separate application-generation,
loader-omission, shared-key-matching and payload-exclusion findings, with exact
source/deployment correspondence. Retain the common deployed-registration, REST Describe, full-attribute,
query-source and guarded-discovery findings. Follow [generated numbering](generated-numbering.md)
for the evidence structure, per-item approval, route-specific acceptance and recovery.
