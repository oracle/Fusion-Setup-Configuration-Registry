# Sources and evidence limits

The [11 November Learning filtered-list contract](learning-filtered-list-contract.md)
records current UI/native mapping, distinct selection access, backend eligibility,
latest-release documentation and local implementation limits.

The [10 November Worker filtered-list contract](worker-filtered-list-contract.md)
records the supplied design specification requirement, fresh Claw UI/server eligibility and
selection-permission evidence, native ID mapping and deployment/acceptance limits.
Its backend preflight now uses current Core exact-user role reads with the
reviewed JAZN Learning Specialist/duty chain, or attributable current owner-audit
evidence. It reuses Learning's role/audit assessment pattern; Learning UI access
is no longer a prerequisite. Source-mapped assessments retain explicit
unverified effective-grant/deployment limits and independent list access checks.

The [10 November existing User Group contract](user-group-contract.md) records
the supplied design specification audience rule, current cumulative Oracle documentation and fresh
read-only Claw/ADEHub group identity/access/processing findings, including exact
resolved label and file revisions. It distinguishes connected local support from
target-specific live acceptance and future Continuous evaluation.

Authoring used the full target-area taxonomy and baseline, the supplied APEX
registration, current Oracle documentation and read-only Fusion source.
Technical reference data is retained in [foundation-inventory.json](foundation-inventory.json).
Project-specific approvals, target and verification outcomes stay in the project.

The [2 November actual source findings](profile-source-contract.md) also ground
the [renewal/validity configuration adapter](profile-renewal-business-rules.md):
native group cleanup, prior-completion fields, recurring calendar expiry and UI
date-dependent nonoverlap. Local capture/readback tests are synthetic. They do
not establish current target choices, source-to-deployment correspondence,
successful persistence or future renewal fulfillment. Fresh Core observations
and the ordinary Core preview/approval remain required.

## Approved inputs

- Learning Management taxonomy — captured 27 October 2026; page generated 24 September 2026. Full Assignment area: both tasks and all nine foundations.
- Learning guide skill baseline — first-pass baseline, not a final executable contract. Retains 42 Learning profile options and 38 Common lookup types, manual provider status and exact-code guidance.
- Registered profiles business object — supporting registration: exact resource, effective dating and surrogate root. The original RecommendationProfileImportKey query was always empty; the refreshed registration exposes AssignmentProfileImportKey instead, whose lookup behavior still needs qualification. The original capture excluded personAttachment; the user reported its addition on 28 October 2026, and the same-day Core metadata refresh confirmed nine sections, including personAttachment beneath learningAssignmentCriteria with assignmentProfileCriteriaId as the parent key. No session-bearing link is retained. No registration changes were made.

## Product clarification — 28 October 2026

The user confirmed profile assignmentSubType values ORA_EVT_SUBT_ADMIN
(administrator assignment), ORA_EVT_SUBT_MANAGER (manager-initiated assignment),
and ORA_EVT_SUBT_SELF (self enrollment). This supersedes the earlier public
Describe description for skill validation. The user also confirmed adding
personAttachment to the business-object registration. These are explicit product
inputs; record deployment and load acceptance separately through Core.

## Attachment enhancement — 29 October 2026

The user confirmed that the assignment business object supports a person-list
attachment and supplied a sample CSV containing learner person IDs. Local
inspection found one headerless comma-separated row with four ASCII numeric
entries. No sample values are copied into this repository or project artifacts.
This establishes the requested input meaning and shape, not a server-side
person-ID file contract. The source-backed person-file handler resolves person
numbers/work emails; the new adapter explicitly resolves IDs through the
existing Learning Audience person reader before generating person-number text.

The current public Oracle attachment POST contract was rechecked on 29 October
2026: `FileContents` has string/byte format, `DatatypeCode` supports FILE, and
uploaded filename/content-type/length are response-only. Local tests cover
preparation, exact captured-byte comparison and full learner-set readback.
They do not establish a live attachment create/load result. Preserve the
target-specific native key, limits, privilege and acceptance checks in the
[person-file workflow](person-file-source-contract.md).

## Oracle documentation

Use the latest current version and qualify it against the selected deployed target.

- [Create and manage learning assignments](https://docs.oracle.com/en/cloud/saas/talent-management/famla/create-and-manage-learning-assignments.html) — profile purpose and all six requested audience methods.
- [Create profiles REST contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-post.html) and [update profiles](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-patch.html) — public field and method contract.
- [Create profile criteria](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-child-learningassignmentprofilecriteria-post.html) — child contract; loader registration still needs independent qualification.
- [LearningRecord loading guidelines](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/guidelines-for-loading-assignments-and-recommendations-to-oracle-learning.html) — native HDL creation/update, lookup and date rules; administrator BI exports for existing keys.
- [Learning assignment purge guidelines](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/guidelines-for-purging-oracle-learning-assignments.html) — permanent purge is distinct from logical Deleted status.
- [Retrieve learning records](https://docs.oracle.com/en/cloud/saas/human-resources/farws/Retrieve_Learning_Records.html) — learner/manager visibility is insufficient for an administrator HDL baseline or proof of deletion.

## Source inspection

Read-only HCM Bronze Code Search indexed 26 October 2026 12:26:40 UTC.
The source label's exact dated build and its equivalence to the deployed tenant
were not established. These observations support business rules; they do not
prove registered loader behavior or deployed privileges/action signatures.

| Evidence | Source | Verified line range |
| --- | --- | --- |
| REST binding: root, children, DELETE disabled, finders | `LearnerRestAM_LearningAssignmentProfilesVOResources.xml` | 13–25 |
| Profile finder and process action | `LearningAssignmentProfilesVO.xml` | 2723–2734; 2906–2913 |
| Processing rules, edit restrictions, grouped dates and process return | `LearningAssignmentProfilesVORowImpl.java` | 1397–1415; 3869–4028; 4442–4476 |
| Cancellation whitelist, reason and intermediate/final state | `LearningAssignmentProfileValidationUtil.java` | 158–259 |
| Audience and lifecycle codes | `ILAConstants.java` | 327–357; 2502–2508 |
| Criteria HCM-list dispatch and number resolution | `LearningAssignmentProfileCriteriaVORowImpl.java` | 224–247; 387–410 |
| Analysis destination; filtered eligibility; group/person visibility | `DefaultAssignmentProfilePersistenceHelper.java` | 639–666; 751–853 |
| Exact ListId/ObjectName/Subscriber/Active response keys | `HcmListsUtil.java` | 209–230 |

Additional read-only source inspection on 28 October 2026 used the same HCM Bronze
series and index timestamp, with exact deployment equivalence still unverified:
DefaultAssignmentProfilePersistenceHelper.java lines 384–410 require assignAs
for non-community specialist creation and reject explicit non-community
attribution fields. DefaultSplAssignmentProfileDetails.java lines 16–29 retain
administrator subtype and specialist attribution. AbstractAssignmentProfileDetails.java
lines 500–503 derive attribution identity from the current session. These observations
support the latest live assignAs failure; they do not establish successful creation.

No source files were changed. Missing provider routes remain canonical TBD
fields in task rules. Do not replace them with guessed URLs, silently translate
REST/HDL field names or treat a documentation/source read as live acceptance.

## Read-only requirements qualification — 2 November 2026

The user selected read-only inspection of the existing project test system. The
router retained the Profiles task and active project Run Book; the exact effective
catalog task was unique, available Y, FSM export/import N, CSV N, and its local
plan was ready without override. Core sign-in restored a usable managed login;
no token, callback URL or credential was persisted in project artifacts.

The declared Core attribute-details workflow succeeded and returned nine sections
with 92 root attributes, including profile DFF and related-material descendants.
Core GET of the hcm Profiles Describe returned HTTP 200 and confirmed full
learningAssignmentProfileCriteria ancestry, assignmentNotes max 255 and current
renewal, validity, frequency, Run As and Minimum Days attributes. Worksheet
shortened names are presentation aliases, not replacement resource names.

The actual advertised same-origin LOV links were read with full pagination through
Core for renewalPeriod, renewalOption, processingFrequency and due units. The
renewal-period meanings match the requirements's three choices, including current
ORA_START_SPECIFIC_DATE in addition to ORA_ANNUAL_DUE_DATE and
ORA_REL_TO_PRIOR_COMPLETION. This supersedes the older public description that
listed two renewalPeriod values; it does not qualify every dependent payload
group or product date calculation. Eligibility fields were not exposed in those
LOV rows and effective UI/item/tenant defaults were not established by this read.

Use [profile_choices.py](../scripts/profile_choices.py) to bind each declared
attribute/childRef/LookupCode mapping, exact lookup type/finder, current target and
complete pages. Exact current meaning resolution is available; ambiguity fails.
The readonly checks did not create profiles, query learner records, upload
materials, submit jobs, run population previews or establish live requirements acceptance.
Configured DFF names/values and raw target metadata remain outside tracked source
and project learner artifacts.

The live design source refresh confirmed requirements version 7, unchanged from the reviewed
body.


## Multiple-profile criterion state — 3 November 2026

A controlled live multi-profile load returned Duplicate assignmentProfileCriteriaTypeId
for repeated Person keys across independent parents. Independent exact-number
reads found none of the twelve proposed profiles after terminal failure. The
[batch contract](profile-batch-contract.md) records the source answer:
LearningAssignmentProfileCriteriaVOImpl.java lines 170–202 uses recipient ID plus
type without parent identity; LearnProperties.java lines 39–55 retains the set
for one ADFContext request. The UI/parent relationship cannot make that key unique.
Supplemental read-only Code Search used HCM Bronze, with the criteria search
index dated 2 November 2026 14:56:15 UTC and LearnProperties index dated
2 November 2026 15:56:03 GMT. Exact deployment equivalence is unverified.
The planner retains all profiles in disjoint request groups; live acceptance of
those corrected groups remains pending and requires fresh Core previews/approval.

## Mixed native audience source and local qualification — 3 November 2026

The [mixed-audience contract](mixed-audience-contract.md) records fresh read-only
UI audience-array composition, server type/recipient duplicate keys and native
assignment-record UNION/outer-join semantics. The new adapter composes the
existing qualified native component builders; exact full Core capture preserves
all criteria, FILE bytes and parent linkage. Synthetic tests cover union overlap,
multiple files, complete/static outcomes and processing failures. No live mixed
load was submitted and deployed source equivalence remains unverified. Existing
component live evidence above must not be presented as mixed-profile acceptance.

## Event assignment extension — 5 November 2026

[Event contract](event-create-contract.md) records fresh Claw-guided ADE Code Search
observations, current public documentation and the limits of the Event extension.
Scheduled Events use the generic eLearning assignment model but require Once
processing and specific Required deadlines. Existing three-family Continuous
and renewal support must not be extrapolated to Events. Source review and local
regressions do not establish live Event assignment acceptance.

## Event title discovery — 5 November 2026

The [assignment-owned title lookup](event-title-lookup.md) extends the Profiles
reference step using the currently documented Events GET title filter and the
existing exact PrimaryKey/item owner reads. It supersedes the assignment task
number-only limitation for query-safe exact titles without changing catalog
Event operations. Complete paging, duplicate selection, current identity checks
and Core callback handoff have local regression evidence; live target acceptance
remains untested. Current metadata and secured read failures remain blockers.

## Analysis report criteria — 11 November 2026

The [analysis report contract](analysis-report-qualification.md) records the exact VBS OpenAPI/caller revisions, ADE label and report/catalog handler revisions inspected through authenticated source search. It distinguishes native report-name creation, catalog identity and strict secured PersonID population evaluation. Local tests and source inspection do not establish deployed compatibility or live report-profile acceptance.
