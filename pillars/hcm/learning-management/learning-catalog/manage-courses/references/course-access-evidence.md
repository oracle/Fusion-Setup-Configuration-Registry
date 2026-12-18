# Courses access evidence

Reviewed 2026-09-29; activation mapping reviewed 2026-10-15. These mappings establish the source contract, not the
effective permissions of an arbitrary tenant user. Collect fresh verified OAuth
identity and complete exact-user SCIM role evidence through the existing catalog
preflight. Retain its request, environment, operation, Run Book and expiry binding.

## Functional requirements

Learning Catalog Setup Skill requirements,
version 10, updated 2026-09-28 11:59:50, sections Foundation Skills Dependency
and 3.0 Courses, requires authorized course/CAP/all-items access. Unresolved
access permits an initial proposal but blocks execution. Functional permission,
catalog scope, person-data scope and learner visibility are distinct.

[Unified catalog access](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25d/lear-25d/25D-learning-wn-f40048.htm)
distinguishes Manage Catalog Learning Courses (default CAP or contributor scope)
from Manage All Learning Catalog Items (all-items scope).

## Delivered-role mappings

Source: reviewed `fusionapps/hcm/components/hcmLearn` application source.
Line references below are relative to that component; they are source
provenance, not certification of the deployed pod build.

| Delivered role | Privilege application role | Permission set | REST resource and actions |
|---|---|---|---|
| `ORA_WLF_LEARNING_SPECIALIST_JOB` | `ORA_WLF_MANAGE_ALL_DIGITAL_LEARNING` | `WLF_MANAGE_ALL_DIGITAL_LEARNING_PRIV` | `learningCourses`: `update,get,invoke,describe,create,delete` |
| `ORA_HRC_HUMAN_CAPITAL_MANAGEMENT_INTEGRATION_SPECIALIST_JOB` | `ORA_WLF_REST_SERVICE_ACCESS_ALL_LEARNING_CATALOG_ITEMS` | `WLF_REST_SERVICE_ACCESS_LEARNING_CATALOG_ITEMS_PRIV` | `learningCourses`: `update,get,invoke,describe,create,delete` |

In `src/META-INF/jazn-data.xml`:

- Line 2317 defines the all-items privilege role; its members include the
  Learning Specialist job and Learning Catalog All Items Management duty.
  Lines 22534/22541 bind that role to its permission set, defined at line 18973.
- Line 3622 defines the REST all-items privilege role; its member is the HCM
  Integration Specialist job. Lines 23278/23285 bind it to the permission set
  defined at line 20863.
- Each named permission set explicitly includes `learningCourses` as a
  `RestServiceResourceType`; this is not an inference from Self-Paced Learning.

The access contract maps `read` (`get`), `create`, `update`, and the bounded
`activate` status PATCH described below and the source-qualified
[Copy action](#course-copy-action). Retirement retains its operation-specific
access evidence. A security grant does not establish resource support:
`common/restModel/hcmLearnRestModel/adfmsrc/oracle/apps/hcm/learn/common/restModel/learner/applicationModule/rest/r13/LearnerRestAM_LearnCourseLearningItemVOResources.xml`
identifies `learningCourses` at line 16 and disables root deletion at line 21.
Deletion remains unsupported.

## Activation through the Course status PATCH

The 2026-10-15 review traced the actual Course resource, setter, PATCH rule
processor, security handler and JAZN grants in CodeSearch series
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, indexed 2026-10-14 12:00:40 UTC.
This is a source-backed mapping, not an assertion that every tenant has the same
deployed build or unmodified grants. Current Describe/registration, verified
OAuth identity, complete exact-user SCIM roles and explicit-denial precedence
remain mandatory.

- Course REST resource
  binds `learningCourses` to `LearnCourseLearningItemVO` (lines 15–22), with no
  separate activation REST action. The live mapping must expose status PATCH.
- Course row implementation,
  revision 53, sets `learningItemStatus` through the ordinary attribute setter
  (1992–1994). `processValidationRules` selects `LI_UPDATE` and runs the update
  rules for patched attributes (7080–7095).
- Course update processor,
  revision 12, applies `DigitalLearningSecurityValidationsRule` to existing
  Course updates (86–110), before payload and other business rules.
- Security handler
  accepts all-items management or REST all-items access for a non-UI update
  (53–60). That branch applies to the PATCH payload and has no separate
  activation privilege test. Its other scoped/provider branches do not add new
  automatic mappings to this skill.
- Security utility
  tests the `ManageAllDigitalLearningByAdmin` method permission (30–33) and
  `RestServiceAccessLearningCatalogItemsByAdmin` (58–61).
- JAZN revision 263,
  header dated 2026-10-09, binds those method permissions and `learningCourses`
  update to the same two privilege roles already mapped above. The all-items
  set is at 19066, REST resource/actions at 19110–19113, and method at
  19192–19195; its role grant is at 22955–22962. The REST set is at 20956,
  resource/actions at 20979–20982, method at 21015–21018, and role grant at
  23699–23706. Delivered job-role memberships are at 2317–2344 and 3622–3644.

Consequently, both documented delivered roles may establish functional access
for the skill's separate Draft-to-Active status PATCH. The integration role
remains REST-scoped; this does not certify UI access. Retirement, deletion,
child activation, learner reconciliation and other unsupported operations gain
no new route. All activation content, complete membership, impact, lifecycle,
capture, approval and independent verification gates still apply. Historical
source evidence or a previous successful load never authorizes a new load.

## Course Copy action

The October 29, 2026 read-only HCM Bronze review traced the exported
`LearnCourseLearningItemVO.copy` method, its utility, target row creation and
security handler. The action resolves the source through the Course view's
normal data-security query, then calls the ordinary Course creation path. It
does not implement a separate Copy privilege check. The create security branch
accepts all-items management or non-UI REST all-items access. The read-only REST
role's generic `invoke` grant alone cannot pass target creation.

Current JAZN revision 264 (October 22) binds both delivered roles in the table
above to the same privilege roles and permission sets. Each set grants
`learningCourses` **get, invoke, create** and the matching business-method
permission. Learning Specialist membership is at 2336–2346; Integration
Specialist membership at 3642–3646. The resource grants are at 19105–19108 and
20974–20977, business methods at 19187–19190 and 21010–21013, and role grants
at 22940–22957 and 23684–23698. Course VO implementation revision 13 resolves
all-items source reads at 135–139 and Copy at 221–250. Target creation invokes
the pre/post creation processor; its security handler's create branch is at
95–104. Source revisions, paths and excerpt provenance are retained in the
internal source register.

Consequently the two reviewed delivered roles may establish functional Copy
access through verified OAuth identity and complete exact-user SCIM role reads.
Known denials take precedence. Source and destination CAP authority remain
separate checks; a readable source alone is insufficient. The mapping does not
authorize execution, additional audience writes, activation or other resources.
The current target must also pass the [Copy workflow](copy-course.md), including
action/loader metadata, exact preview approval and per-execution readback.
This source review does not establish exact pod/source build correspondence or
live Copy acceptance.

## Catalog scope

Both mapped privileges use the existing all-items scope branch. The REST
integration privilege remains REST-scoped; it does not certify UI access.

For a scoped course-management audit, recognize
`ORA_WLF_MANAGE_CATALOG_LEARNING_COURSE` as the default-CAP privilege. In the same
JAZN source, line 2462 defines it with the Learning Specialist as a member;
lines 22620/22627 bind it to `WLF_MANAGE_CATALOG_LEARNING_COURSE_PRIV`, defined at
line 17284 with explicit `learningCourses` actions.

`common/model/src/oracle/apps/hcm/learn/common/model/catalogadminprofiles/util/LearningCatalogProfilesUtil.java:323-328`
checks course scope using all-items management or course-management privilege
plus CAP contribution. The default-CAP alternative is documented in the public
unified-catalog access table above. Keep active, complete, matching and current
CAP evidence mandatory for the default/contributor branches. A readable CAP does
not establish contribution access. Custom or unresolved inherited roles still
need attributable effective-access evidence; never manufacture audit findings.

## Approval boundary

These mappings neither grant tenant roles nor authorize a load. Explicit denials
remain blocking. Loader access retains its separate `assessed` policy and
`grantsVerified: false` disclosure; this exception does not apply to functional
permission or CAP scope. Required foundations, supported operations, exact
captured-input validation, `execution_approval_ready=true`, and Core's single
live-session approval remain required. A source review or compiled graph cannot
substitute for fresh live prerequisite evidence.

## Private CAP-only updates

Apply the same separate current-Course update authority and destination-CAP
eligibility as [CAP replacement](cap-replacement.md). Readability does not grant
either permission. Existing Private visibility does not request audience changes;
it additionally binds the [source-backed access contract](private-cap-replacement.md)
for a mutation. Neither access approval nor scope flags replace that gate. A
fresh same-CAP no-op still requires current Course authority.
