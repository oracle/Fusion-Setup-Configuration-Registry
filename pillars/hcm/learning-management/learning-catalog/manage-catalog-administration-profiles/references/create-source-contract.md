# Root create: source evidence versus target acceptance

Reviewed source snapshot 2026-09-18. These are product implementation facts,
not proof of the configured environment's exact build or the account's grants.
Backend paths are relative to fusionapps/hcm/components/hcmLearn/common/model/src/
oracle/apps/hcm/learn/common/model/ unless stated otherwise.

| Input or effect | Source-backed behavior | Source |
|---|---|---|
| name | Nonempty; maps to title | catalogadminprofiles/view/LearningCatalogAdminProfilesVOImpl.java:124 |
| number omitted | Maps optional profile number to organization number; entity generates OLC plus WLF_LEARNING_ITEM_NUMBER_SQ sequence | same VO:134; items/entity/LearningItemDEOImpl.java:697; util/ILAConstants.java:1023 |
| status omitted | ORA_ACTIVE | learningorganizations/persistence/DefaultLearningOrgHelper.java:83 |
| visibility | ORA_EVERYONE; defaulted when omitted | CAP VO:138; util/ILAConstants.java:2103 |
| system default | N; REST read-only | learningorganizations/entity/LearningOrganizationEO.xml:292 |
| reconcile priority | ORA_P2; no inferred start date | DefaultLearningOrgHelper.java:98 |
| processing | ORA_NEEDS_PROCESSING; post-create attempts ESS; caught job error is not completion | learningorganizations/persistence/DefaultLearningOrgPersistenceHelper.java:273; CAP VO:147 |
| defaults | Profile defaults, six content-default rows and disabled completion-certificate row are seeded without optional input | catalogadminprofiles/persistence/CatalogAdminProfilesPersistenceHelper.java:63; CatalogAdminProfilesHelper.java:271 |

The six content types are SCORM1.2, web link, video, PDF, assessment and observation
checklist. Certificate default is ORA_ELEARNING/ORA_COMPLETION_CERTIFICATE with
certificateEnabled=N. Omitting content/certificate configuration does not prevent
these server-seeded rows. Include them in expected effects; do not write them.

Redwood learning-administration-ui extension1/sources/ui/self/applications/
learning-setup/flows/main/pages/catalog-administration-profile-details-page.js:6
adds contributorCriteria only for a nonempty contributor array. Backend creation
does not require person rows; its default-manager call is commented out
(DefaultLearningOrgPersistenceHelper.java:57). Creating a contributor relation
is not creating a person membership. Everyone is catalog-manager visibility,
not an ordinary noncontributor management grant or learner enrollment access.
Central all-items/REST overrides remain separate from functional permissions and
membership. Do not infer creator-only access. CAP VO:304 and :345 enforce ordinary
manage privilege plus active contributor membership, with separate overrides.

CAP functional privilege: WLF_MANAGE_CATALOG_ADMINISTRATION_PROFILE_PRIV.
fusionapps/hcm/components/hcmLearn/src/META-INF/jazn-data.xml:20150 maps it to
ManageCatalogAdministrationProfileByAdmin/invoke, learningCatalogProfiles create
and other resource actions, and ReconcileCatalogProfilesJob execute/read.
This mapping does not establish the current account's grant. UCM upload into
hcm$/dataloader$/import$ and loader initiation are separate. The shared
role-access-check manifest supplies no executable effective-grant verifier.
Do not invent one, demand a separate administrator certificate, or use a write
as a permission probe. Review available account/operation evidence and known
denials, then use the unchanged shared loader's authenticated read-only preflight.

### Privilege assessment, not grant certification

The shared loader requires authenticated target/metadata access, source/schema
validation and exact approval; it has no effective-role certificate input.
Certifying Agencies and Units of Measure route to this same service without a
separate pillar grant-proof gate. Its actual upload/initiation requests enforce
Fusion authorization. This is a genuine approved load, never a permission probe.

Keep checks.privileges with source and the existing target-bound evidenceRef.
Use status=verified only for actual supported grant evidence. Alternatively use
status=assessed, enforcement=core.data-loader, grantsVerified=false and
knownDenial=false after reviewing available evidence. This explicitly retains
unproven write access. Missing assessment, a known denial, fabricated evidence,
or any shared preflight failure blocks; no readiness override is used.
Only after successful shared preflight may preparation issue an unapproved
preview, with the authorization uncertainty retained as a warning. Never infer
write grants from that preview or a successful GET. Review every required
operation: CAP create, template/metadata read, UCM upload, loader initiation and
status/readback access. State which evidence exists and which is server-enforced.

The exact-load approval still applies. Shared UCM403 handling stops before
initiation without refreshing/retrying the denied upload. Other failures follow
the shared policy; the pillar never retries an uncertain or failed attempt.
References: core/data-loader/SKILL.md (Execute a data-loading request; Present
every result clearly), upload_and_initiate.py (upload_and_initiate,
post_ucm_multipart), and the two reference skills' REST Data Loader workflows.

Source VO IsNotNull markers coexist with explicit number/status defaulting.
The shared loader validates supplied headers against current template/attributes;
it does not universally reject omission of every metadata-mandatory field.
That validates schema shape, not target-side default execution.

Effective-date omission is supported by the inherited framework, rather than a
CAP-specific setter. Under hcm/components/hcmCoreSetup/common/core/publicModel/src/
oracle/apps/hcm/common/core/, HcmEntityImpl.java:397–479 computes validation dates
and populates absent start/end values for normal date-effective new rows.
HcmDeHelper.java:1575–1589 uses the effective-date context and minimum applicable
parent/current/maximum end. HcmConstants.java:88 sets the maximum to 4712-12-31;
that is not proof of every row's physical end date. LearningOrgLearningItemDEO
inherits LearningItemDEO and EffectiveDated metadata; PerEntityImpl and
HcmSecurityEntityImpl delegate to this framework. Omit date columns/helpers for
root POST; do not fabricate Effective-Of headers. A target create that omits
dates corroborates omission support; its canonical key date does not establish
the physical row bounds. Exact unexposed bounds are a readback limitation, not
an additional mandatory user input or a reason to invent dates.

Evaluate user-supplied execution evidence narrowly: an explicit ORA_ACTIVE input
does not test status omission, a null processingStatus is unverified, no child
input does not prove empty effective membership, and business REST creation
does not prove UCM or Data Loader permissions. Omitted status remains supported
by DefaultLearningOrgHelper.java:83; verify the actual default after creation.
No required field is invented, no readiness rule waived, and no live load is
approved solely because source/default metadata or an offline fixture passes.

## Required metadata versus caller input

A required/IsNotNull marker describes the persisted value, not necessarily a
caller-supplied value. For root POST, preserve raw required markers and use the
attributed server-omission contracts below. Do not ask the user
for an invented number/status or demand a previous successful create solely
because those markers are present. Name and reviewed visibility remain caller
inputs. Unknown required fields, contradictory target errors, unsupported
parent linkage and actual shared-preflight failures still block.

`checks.identity` and `checks.defaultsAndDates` may use `status: contract-supported`,
`runtimeVerified: false`, `knownContradiction: false`, and a nonempty source.
The existing target-bound, hashed evidenceRef is still required for both checks.
This means the supported contract was assessed against current metadata; it does
not certify the target build or future execution. Existing `verified` evidence
remains supported and must never be fabricated from a default assumption.

Under `checks.defaultsAndDates.omissionRules`, use only:

- `learningCatalogProfileNumber`: handling `server-generated`, attributed source,
  knownContradiction false, readbackRequired true; identity numberMode generated.
- `status`: handling `server-defaulted`, expectedValue `ORA_ACTIVE`, attributed
  source, knownContradiction false, readbackRequired true.
- `learningCatalogProfileId`: handling `server-generated`, attributed source,
  knownContradiction false, readbackRequired true.
- `createdByPersonId`: handling `server-derived`, attributed source,
  knownContradiction false, readbackRequired true.
- `isSystemDefault`: handling `server-defaulted`, expectedValue `N`, attributed
  source, knownContradiction false, readbackRequired true. This read-only field
  remains outside `allowedFields`; never create a system-default CAP.
- `creationDate` and `lastModifiedDate`: handling `server-maintained`, attributed
  source, knownContradiction false, readbackRequired true. These are read-only
  audit timestamps, not caller-selected effective dates.

The two internal identity fields remain outside `allowedFields`; never populate
them in the root POST or turn a required marker into a request for a user ID.
Their omission is independent of whether the business profile number is supplied
or generated. Keep the original metadata markers in evidence. A missing omission
rule, contradictory target behavior or an unknown required field still blocks.

### Internal identity source evidence

Reviewed local Fusion model source on 2026-11-02 (source support, not target-build
certification), relative to the model source base above:

| REST field | CAP VO mapping | Entity default |
|---|---|---|
| `learningCatalogProfileId` | `catalogadminprofiles/view/LearningCatalogAdminProfilesVO.xml`, attribute of that name, maps to `LearningOrgLearningItemDEO.LearningItemId` | `items/entity/LearningItemDEO.xml`, `LearningItemId` transient expression: `oracle.jbo.server.uniqueid.UniqueIdHelper.getUniqueId()` |
| `createdByPersonId` | Same CAP VO, maps to `LearningOrgLearningItemDEO.CreatedById` | Same entity, `CreatedById` transient expression: `oracle.apps.hcm.common.core.HcmSessionUtil.getUserPersonId()` |

Both VO attributes carry `IsNotNull=true`. That persisted-value requirement
coexists with the entity default; it is not itself proof of caller-required input.
Attribute-name anchors are authoritative across snapshot line-number changes.
Assess these sources against current target describe/template metadata and known
errors before producing omission evidence. A source expression alone does not
prove that the target session has a valid person context or that creation succeeds.
`learningorganizations/entity/LearningOrgLearningItemDEO.xml` extends that base
entity. `learningorganizations/entity/LearningOrganizationEO.xml`, attribute
`IsSystemDefault`, explicitly declares `DefaultValue="N"`; the CAP VO exposes it
read-only with `IsNotNull=true`. Retain that required marker too and verify `N`
through the existing creation-completion check.
The inherited `learningorganizations/view/LearnOrgLearningItemVO.xml` maps
`creationDate` and `lastModifiedDate` to `CreationDate` and `LastUpdateDate` on
the same entity, with `IsUpdateable=false`. Both entity attributes declare
`HistoryColumn="DateHistory"`. These named audit fields may therefore use the
same attributed omission mechanism; this is not a general exemption for all
read-only fields. Preserve unknown required fields as blockers.

After an approved load, independently verify the generated profile identity and
server-derived creator through the selected authorized readback workflow when
exposed. Keep creator/person values private. Missing or unavailable identity/audit
readback leaves those effects unverified; do not invent them or infer contributor
membership, role grants or processing success. The metadata-only write assessment
now reports both field descriptors so these required markers are not hidden.

These exceptions permit omission, not status writes or arbitrary server defaults.
They do not rewrite fields.required. Omit the columns instead of inventing values.
Describe supported omitted effects in the approval preview. On readback check the
actual nonempty generated number and Active status; report mismatches explicitly.
Never infer processing success, membership or access from those root values.

Single-root and multi-root creation use this same validator. Existing-parent
contributor loads do not create the root. Two-stage creation applies this contract
to stage one and binds stage two to the verified returned root number. This change
does not qualify combined generated-parent linkage or enable a new write route.

## Conditional Set ownership

When current create metadata exposes `setId`, assess the effective Set-filtering
profiles during CAP create preparation. The required marker alone does not decide
whether the caller supplies this field. The declared GET-only route is
`cap_workflow.py inspect-set-contract --request-stdin --execute-read`, with the
same confirmed target and `mode: contract` as write-contract inspection. It uses
Core authentication/REST and the reusable [Learning Resources profile and
accessible-Set parser](../../../learning-resources/scripts/learning_resource_sets.py).
This code dependency does not require a Learning Resource setup task. It does
not change profiles, grants or registrations. An unavailable
profile, HTTP 404, failed read or incomplete value remains unverified for CAP.

Filtering is enabled only when both the effective Learning profile
`ORA_WLF_LEARN_FILTER_BY_SET_MAPPING` and the HCM filtering profile are `Y`.
Use `ORA_PER_ENABLE_FILTERING_OF_HCM_SETS_BY_USER_SET_MAPPING`; when that alias
definition is absent, resolve
`ORA_PER_FILTERING_OF_HCM_SETS_BY_USER_SET_MAPPING_ENABLED`. Read effective
values for the current Core account, not merely site defaults.

| Current observation | Create behavior | Required verification |
| --- | --- | --- |
| Filtering disabled | Omit `setId`, even if REST marks it required or the loader template lacks it. Record the attributed server default `0`. | Read back `setId=0` after creation. |
| Filtering enabled | Ask the user to select an accessible Set returned by `hcmSetsLOV`. Populate its exact text ID only when current create metadata and the Data Loader template support `setId`. | Read back the selected Set. |
| Filtering unknown | Stop preparation and resolve the failed effective-profile read. | Never treat unknown as disabled. |
| Enabled, loader mapping missing | Report a registration/template gap for the administrator to reconcile. | Reinspect after reconciliation; do not substitute a REST write. |

Pass the returned `check` to `cap_set_policy.apply(create_evidence, check,
selected_id=...)`. Omit `selected_id` when filtering is disabled. This returns a
copy with `checks.setFiltering` and the appropriate conditional omission/input;
it does not establish other create prerequisites. Preserve raw `fields.setId`
required/type/precision facts. When enabled, use a string representation of the
exact selected ID, respecting advertised limits. Set
`fields.setId.loaderMappingVerified=true` only after reconciling the current root
registration attribute with the UCM template and REST create field; the header
alone is insufficient. Never add `setId` to general
PATCH, lifecycle or contributor input policies.

The profile observation is target/source bound and valid for 30 minutes. Refresh
it with other create evidence before submission or after an account change.
If effective profiles, Set access, metadata or selected input changed, rebuild
the normal Core preview. The same validator evaluates single and batch rows;
one batch must use consistent effective profiles. It does not rewrite metadata
or allow arbitrary required fields to be omitted.

Retain each row's `setPolicies` result from `cap_create_session.evaluate` with
the frozen preview context. Supply that row's value as `approved.setPolicy` to
`cap_completion.response`. Read the exact returned CAP through `retrieve` with
`include_set: true`; this obtains the actual Set without changing ordinary
listing/read behavior. Missing or mismatched Set readback prevents verification
of this create contract. Historical completion evidence without a Set policy,
or a retained `legacy` policy from metadata without Set fields, remains readable
but explicitly reports Set verification as unverified.

### Source basis

Reviewed Fusion model source on 2026-11-10, relative to the model source base
above. This establishes conditional source behavior, not deployment or live
acceptance on every target:

- `catalogadminprofiles/view/LearningCatalogAdminProfilesVO.xml`, `setId`, maps
  to `LearningOrgLearningItemDEO.SetId`.
- `items/entity/LearningItemDEO.xml`, `SetId`, declares `IsNotNull=true`, numeric
  precision 18 and `DefaultValue=0`.
- `catalogadminprofiles/view/LearningCatalogAdminProfilesVOImpl.java`,
  `ValidateAndSetDefaultAttributes`, validates the supplied Set **before** entity
  creation when `LearnResourceSetUtil.isEnabled()` is true.
- `items/resources/LearnResourceSetUtil.java`, `isEnabled` and `validateSetId`,
  combine the two effective profiles and require a non-null, valid, accessible
  Set when enabled. The inherited default is therefore insufficient in that case.

The conditional default is source-supported until an approved target load and
independent Set readback pass. It does not prove creator contributor membership,
effective permissions or downstream processing.
