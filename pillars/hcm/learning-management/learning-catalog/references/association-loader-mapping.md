# Registered association add mapping

Reviewed 2026-10-06 against the declared loader metadata reader and targeted
read-only excerpts from the reviewed application-source snapshot. This supersedes the earlier assumption
that a separate parent-number column or owner certificate was always needed.

## Current executable add assessment

For `learningCommunities/communityLearningCatalogItems`, require:

- Exact ADF_REST root registration, unique child ancestry and MERGE support.
- Current child template and attribute metadata both contain learningItemNumber,
  learningItemId and RestAction.
- Exactly one PARENT-marked child attribute: learningItemNumber.
- learningItemId and RestAction have no conflicting key-reference classification.
- Canonical Describe supports child POST and writable learningItemId.

Serialize a **child-only** record:

```text
METADATA|communityLearningCatalogItems|learningItemNumber|learningItemId|RestAction
MERGE|communityLearningCatalogItems|PARENT_COMMUNITY_NUMBER|TARGET_LEARNING_ITEM_ID|POST
```

The child template's learningItemNumber is parent transport context in this
registration; it is not the target number. Never substitute associationId or
repeat a parent POST/PATCH. Core owns CSV/DAT conversion, exact preflight and
immutable archive approval. Use the saved mapping fingerprint and current
metadata; a source finding alone cannot substitute for the live PARENT marker.

## Backend source evidence

All source references are within
`fusionapps/hcm/components/hcmCoreSetup/common/dataLoader/model/src/oracle/apps/hcm/common/dataLoader/core/model/applicationModule/DataLoaderAMImpl.java`:

- Lines 7996–8000 set parentIdValue from a PARENT attribute and skip payload insertion.
- Lines 9179–9218 recognize a child with no parent logical row and construct its path from parentIdValue, parentRestTopResource and restChildResource. POST does not require a local child key.
- Lines 9973–9990 identify the PARENT mapping, with a separate marked-parent-user-key fallback for other shapes.
- Lines 10532–10535 use the PARENT reference classification.
- Lines 11147–11176 construct nested child operation paths for non-orphan shapes.

The live assessment found learningItemNumber marked PARENT and associationId
marked LOCAL. The prior check examined template column names without interpreting
those roles. It therefore rejected a representable existing-parent addition.

## Limits and evidence priority

This automatic assessment covers add only. Removal needs a distinct local item
key and date-transport contract; do not reuse the target-number column as both
parent and child key. Supplied explicit owner mapping/unavailability evidence
is still validated, never silently replaced. Ambiguous or absent key metadata,
wrong ancestry, failed reads and unsupported methods still block.

No additional certificate is required for this known add shape. This is an
assessment from current metadata plus maintained source behavior, not proof of
the deployed backend revision or a successful mutation. Exact load result and
association readback remain necessary. No REST fallback is introduced.

## Shared LOCAL key with ParentCommunityNumber — reviewed 2026-10-08

Additional automatic add/remove shape: root and child templates and attributes contain ParentCommunityNumber and TopicImportKey as ORA_USER_KEY fields; learningItemNumber is LOCAL/ORA_SURROGATE_KEY and reports exactly two key sets. No PARENT-marked field may conflict. Require current operation support and child ancestry. Keep the earlier PARENT add shape for compatibility.

The supplied generated APEX override has root ObjectUserKeys and child ParentUserKeys set 1 = ParentCommunityNumber with SQL returning the current ORA_COMMUNITY learning_item_number from WLF_LEARNING_ITEMS_F. Set 0 remains the create-only TopicImportKey query. Child ParentId and SurrogateId both equal learningItemNumber, EffectiveDated=Y. The qualification environment reconciled metadata now exposes both keys and effectiveOf.

Source under hcmCoreSetup/common/dataLoader/model/src/oracle/apps/hcm/common/dataLoader:
- metaDataManager/common/MdmVo.java:14195–14345,14920–15020 persists separate parent markers/SQL and keeps a shared surrogate LOCAL.
- core/model/applicationModule/DataLoaderAMImpl.java:9890–9965 resolves the existing parent from populated parent user keys; 10032–10140 separates parent/object keys; 10220–10265 selects marked-parent SQL.
- DataLoaderAMImpl.java:9185–9230 uses parentIdValue and localKeyValue separately; 11096–11108 and 9046–9049 serialize effectiveOf as batch-part date context.

Removal child row contains ParentCommunityNumber=parent number, learningItemNumber=target number, RestAction=DELETE, effectiveOf=RangeMode=DELETE_CHANGES. Add uses the same parent user key with learningItemId=target ID and RestAction=POST. Core owns DAT directive selection. No parent record is emitted. Existing source review and the generated override establish semantics; flattened UserKeyAttrNames alone cannot enumerate or distinguish parent keys. The assessment requires the complete reviewed metadata shape and remains marked runtime_mapping_verified=false. It does not certify deployed SQL or successful deletion. Explicit supplied mapping/denial evidence retains precedence.

## Existing-association featured-date PATCH — 2026-10-09

The reviewed shared key shape also selects an existing child for PATCH:
ParentCommunityNumber identifies the parent and LOCAL learningItemNumber selects
the child. DataLoaderAMImpl.getRestOrphanChildResourcePath (around 9185–9230)
constructs the parent/child/item path; getRestBatchOperation maps PATCH to update.
Require current child MERGE support and PATCH Describe, set effectiveOf to
RangeMode=UPDATE, and emit only supplied featuredStartDate/featuredEndDate values.
The read-only featured/featuredMeaning/featuredOnDate projections are not written.
No null-clearing encoding is inferred. Approved featuring loads and independent
date/relationship-ID/number readback passed for all three Community types on
The qualification environment on 2026-10-13. This does not establish clearing support.

## Explicit number-based child POST — reviewed 2026-10-13

For an existing-parent add row with `add_by=number`, require the reviewed shared
LOCAL-key/ParentCommunityNumber registration and writable-on-create
learningItemNumber in canonical Describe. Serialize:

```text
METADATA|communityLearningCatalogItems|ParentCommunityNumber|learningItemNumber|RestAction
MERGE|communityLearningCatalogItems|PARENT_NUMBER|TARGET_NUMBER|POST
```

The backend child create resolves LearningItemVO.findByLearningItemNumber when
learningItemId is absent. DataLoaderAMImpl preserves explicit RestAction=POST
when a LOCAL key is supplied; payloadValues is populated before parent user-key
resolution, and parentIdValue supplies the URL separately. This is source
assessment, not certification of the deployed loader. In particular, the shared
parent/local physical stage column is written during parent resolution: runtime
acceptance must verify the exact target identity, not just successful counts.

The legacy PARENT-marked learningItemNumber registration cannot express this
number-based payload and is rejected for this option. Default ID-based adds and
combined parent creation remain unchanged. Public metadata advertises an ID
required on create, while the backend supports number resolution; no generic
mandatory-field exemption is introduced. No effectiveOf is added for number-only
POST; this matches the user-supplied Postman example. Independent readback is
required, and a changed returned number is not accepted without correlation.
