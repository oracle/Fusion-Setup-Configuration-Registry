# Learning date-effective REST and Data Loader boundary

Source reviewed on 2026-10-04 in the user-designated `gparuchu_bronze1` view.
Source availability does not establish that the identical build is deployed.
Current target registration and template evidence are required separately.

## REST contract

Under `fusionapps/hcm/components/hcmLearn/common/restModel/`:

- `hcmLearnRestModel/adfmsrc/oracle/apps/hcm/learn/common/restModel/learner/applicationModule/rest/r13/LearnerRestAM_LearnCourseLearningItemVOResources.xml:17`
  and `LearnerRestAM_DigitalLearningVOResources.xml:14` enable date-effective range validation.
- `hcmLearnRestModelTest/src/oracle/apps/hcm/learn/common/model/rest/learningCourses/patch/PatchLearningCoursesTechTest.xml:12`
  and the corresponding `learningSelfPacedItems/patch/PatchSelfPacedItemsTechTest.xml:12`
  send `Effective-Of:RangeMode=UPDATE` as a header and assert HTTP 200 at line 24.
  These are existing source test assertions, not newly executed pod tests.

The ordinary PATCH body contains the changed business fields. The header is
transport metadata. Preserve the current-date or explicitly requested-date
policy in each task's write contract; do not silently use correction mode.

## Backend mapping

Under `fusionapps/hcm/components/hcmCoreSetup/common/dataLoader/model/src/oracle/apps/hcm/common/dataLoader/`:

| Source | Behavior |
|---|---|
| `metaDataManager/common/MdmVo.java:14432` | Date-effective recognition adds internal `effectiveOf` with `includeInPayload(false)` |
| `MdmVo.java:14478` | Recognition uses effective start/end attribute mappings or an explicit resource metadata override |
| `MdmVo.java:14489` | The `EffectiveDated` resource metadata override must be `Y`; an unrelated date field is insufficient |
| `core/model/applicationModule/DataLoaderAMImpl.java:10993` | Reads staged `effectiveOf` only when business-object date type is `EFFECTIVE_DATED` |
| `DataLoaderAMImpl.java:9038` and `:10922` | Serializes the instruction as a REST batch-part `effectiveOf`, alongside operation/path and outside business `payload` |

This is the backend's batch transport contract, rather than a literal header
added by the local CSV converter. The loader's REST batch processing carries
the date-effective instruction. Do not introduce it as an ordinary REST body
attribute or add a local unconditional allowed-field exception.

The 2026-10-22 reconciliation of the HCM Bronze Code Search branch additionally
traced `ChildBusinessObjectsVO.DateEffectivity` to `DateLookupPEO.Meaning`, through
the external-interface mapping. It is not `HRC_DL_VO_MAPS.BUS_OBJ_DATE_TYPE`.
`MdmImpl` reads REST overrides from `METADATA_OVERRIDE` (with the legacy
`REST_METADATA_OVERRIDE` fallback), while the inspected FBDI metadata consumer
uses `LOAD_ADAPTER_CONFIG`. These are separate configuration sources. An enclosure
link does not establish non-null stored content. Neither a null display value nor
an absent adapter CLOB proves that a REST resource is non-dated.

Date recognition and the persisted date type apply to the resource/VO mapping.
Attribute mappings independently determine staging and payload inclusion.
Template presence, loader registration, REST writability and business constraints
still determine each requested field's eligibility. This does not promise that
every change made after creation creates a new date slice. Preserve `RangeMode=UPDATE`
and the existing default/explicit effective-date policy; verify resulting history
in live acceptance rather than deriving it solely from creation date.

## SPL evidence contract

`scripts/self_paced_date_transport.py` collects current metadata with
`FoundationReads` and the unchanged Core REST client. Ordinary PATCH uses version
2 public-contract qualification. Require the current ADF_REST root resource/VO
identity; all three controls (`EffectiveStartDate`, `EffectiveEndDate`,
`effectiveOf`) in the current template and unambiguous registered mapping IDs;
no control in the business REST schema; no explicit conflicting payload-inclusion
flag; the selected object's returned `MetadataOverride` enclosure containing
bounded JSON with `EffectiveDated=Y`; and an independent current read of the
three controls' exact `AttrMapId` and `BusinessObjectId` values. The collection
must be complete. Public `DateEffectivity` lookup labels are never internal codes.

This qualifies use of the source-backed standard batch transport contract above.
It does **not** certify private database columns or deployed runtime execution.
Version 2 records `qualification_basis=current_public_registration`,
`declared_date_type=EFFECTIVE_DATED`, `observed_date_type=null`,
`persisted_mapping_verified=false` and `runtime_mapping_verified=false`.
Missing public facts, changed mappings, explicit contradictions and malformed or
forbidden overrides still block. Never treat an absent flag as an observed N.
Core's exact captured-input validation and approval, original receipt monitoring,
and independent item/history/content readback remain required. A load failure is
not permission to replay, omit effectiveOf or change transport.

For a mapping incident that needs internal verification, an independently
reviewed `foundations.date_mapping_owner_evidence` may supply version 1 evidence:

| Field | Required evidence |
|---|---|
| `version`, `source`, `owner` | `1`, `reviewed_loader_mapping`, `core.data-loader` |
| `checked_at`, `expires_at` | Original timezone-aware times; at most the 15-minute window |
| `reviewed_by`, `report_reference` | Attributable reviewer and retained report |
| `source_contract` | `references/date-effective-loader-boundary.md#backend-mapping` |
| `target` | Exact environment, host, object and VO identities, root resource, audit fingerprint |
| `bus_obj_date_type` | Observed persisted `EFFECTIVE_DATED` |
| `controls` | Exactly the three controls, matching mapping IDs, distinct `PVAL<n>` staging columns, observed `include_in_payload=N` |

An explicitly supplied owner report must validate; an expired, wrong-target or
conflicting report never falls back to public qualification. Version 1 retains
its original owner report, additional public VO identity checks, and expiry.
A new public read cannot extend owner evidence. No database access, credential
storage or registration mutation is part of ordinary execution. Snapshot expiry
is capped by its evidence; independent completion refreshes public qualification
instead of depending on expired preparation evidence.

Both qualification paths tolerate an unused optional template-only root column
only when it is neither submitted nor a required control/key. Requested unmapped
fields and structural ambiguity still block. Record the primary registration
failure before skipping dependent snapshot collection.

## Registration prerequisite and diagnostic ownership

The 2026-10-04 acceptance read found `effectiveOf` in the Self-Paced registration
and template, but absent from both for Courses. The Course update stopped in
local CSV-to-loader mapping before upload or REST PATCH. It was not a REST
rejection and does not demonstrate a client mapper defect.

The FSCR registration owner and Fusion Data Loader metadata owner must reconcile
Course date-effectivity metadata, regenerate/refresh the registered attributes
and template, and confirm the deployed batch implementation. Require staged
`effectiveOf`, `EFFECTIVE_DATED` interpretation and payload exclusion to agree.
If those contracts are present but the client rejects the same registered
column, fix that demonstrated client defect with serialization and integrity
tests. Otherwise retain the operation-specific registration blocker.

After correction, rebuild the Course PATCH as a fresh immutable artifact,
complete the existing Task Hook checks, and obtain that update's own approval.
Do not replay a successful create, omit the instruction, or switch transport.

## Read-only date-transport diagnosis

When ordinary preparation stops before collecting public metadata, the task owner
may independently diagnose that blocker using `FoundationReads`, the current
identity/read authorization, exact loader registration and REST Describe. Read
only the selected object's returned `MetadataOverride` enclosure and its declared
root attribute collection, retaining control mapping identities and available
metadata. This diagnostic does not qualify PATCH, substitute a missing persisted
field, authorize a load, or refresh an owner report. Persist its findings with
the exact target and current registration fingerprint. No database access or
configuration mutation is part of diagnosis.
