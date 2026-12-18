# Community association access evidence

Reviewed 2026-10-06 using targeted read-only source excerpts on the established
the reviewed application-source snapshot; no remote source changes or deployments.
Paths below are relative to `fusionapps/hcm/components/hcmLearn`.

## Exact add contract

- `common/restModel/hcmLearnRestModel/adfmsrc/oracle/apps/hcm/learn/common/restModel/learner/applicationModule/rest/r13/LearnerRestAM_LearnLearningCommunitiesVOResources.xml:54` binds the association child to CommunityAssociatedLearningItemsVO inside the learningCommunities resource tree.
- `src/META-INF/jazn-data.xml:15214` grants WLF_MANAGE_CATALOG_LEARNING_COMMUNITY_PRIV the learningCommunities REST create action as well as the community-management method. The existing delivered-role crosswalk maps Learning Specialist to this aggregate privilege. Current Oracle documentation also lists both Manage Catalog Learning Communities and Use REST Service - Learning Communities under Learning Specialist.
- `common/model/src/oracle/apps/hcm/learn/common/model/items/communities/view/CommunityAssociatedLearningItemsVORowImpl.java:1686–1722` checks parent UserActionHints.canManageLearningItem for CAN_MANAGE or CAN_CONTRIBUTE before association creation. This is not a separately named association privilege. It separately rejects learning already linked to a course in a course/self-paced or course/event hierarchy.
- `common/model/src/oracle/apps/hcm/learn/common/model/items/view/UserActionHintsVORowImpl.java:2597–2614` delegates the effective hint to CanManageLearningItemUtil.
- `common/model/src/oracle/apps/hcm/learn/common/model/util/CanManageLearningItemUtil.java:89–107,169–172` grants CAN_MANAGE for a community when the current user has an active manager assignment or its data-management privilege.
- `common/model/src/oracle/apps/hcm/learn/common/model/items/view/UserActionHintsVO.xml:137–158` binds that manager lookup to the exact learningItemId, current session person, ORA_MGR_ASSIGNMENT and ORA_ASSN_REC_ACTIVE.
- The same utility's contribution branch (lines 246–287) allows managers regardless of allowMemberUploads; member-contribution settings do not remove a manager's add authority.

## Executable assessment

Only `association_operation=add` receives the new delivered-role mapping, for
Official/Topic catalog_relationship and Category topic_relationship. Require
fresh verified OAuth subject, complete exact-user SCIM Learning Specialist role,
exact worker/person correlation, task subtype and active manager evidence for
the selected parent. Bind the target and complete request in the evidence.
Explicit functional/object denials and invalid supplied owner evidence still
block. Other users, contribution-only paths and removal keep the existing
operation-specific owner assessment. Do not broaden parent deletion, membership,
moderation or assignment permissions.

This verifies the maintained source mapping and current manager facts, not the
precise source revision deployed to the pod. Fusion remains the enforcement
point. Loader capability, target eligibility, approval and readback are separate.

Sources: [Oracle Learning Specialist security reference](https://docs.oracle.com/en/cloud/saas/human-resources/oawpm/Learning_Specialist_job_roles.html),
[existing delivered source crosswalk](catalog-access-source-evidence.md).

## Removal assessment — reviewed 2026-10-08

Read-only ADE review of the same source view confirms:

- `src/META-INF/jazn-data.xml:15214–15252`: WLF_MANAGE_CATALOG_LEARNING_COMMUNITY_PRIV grants learningCommunities `delete` alongside create/update/get. This is a resource action grant, not proof of unrestricted object access.
- `common/restModel/hcmLearnRestModel/adfmsrc/oracle/apps/hcm/learn/common/restModel/learner/applicationModule/rest/r13/LearnerRestAM_LearnLearningCommunitiesVOResources.xml:54–64`: catalog child binds CommunityAssociatedLearningItemsVO and findByLearningItemNumber; unlike the adjacent user-access children, it has no disabled delete action. Current Describe must still affirm DELETE.
- `common/model/src/oracle/apps/hcm/learn/common/model/items/communities/entity/CommunityLearningHierarchyDEOImpl.java:889–930`: removal invokes attributed-learning handling during DML; remove end-dates older associations with null status and otherwise delegates deletion for current rows. The child VO binds this entity at CommunityAssociatedLearningItemsVO.xml:484. Removal may therefore end-date rather than physically delete.

This extends the automatic assessment to `association_operation=remove` for the three Community tasks only. Require the delivered Learning Specialist role, exact authenticated worker identity, and an active manager assignment to the containing community. This conservative manager scope reuses the reviewed CanManageLearningItemUtil manager evidence; it does not claim that the entity remove override itself performs the create-only canManage check. Explicit functional, object and relationship denials remain decisive. Other scopes still need the security-owner assessment. No parent deletion, role grant or REST write fallback is added. Featured-date removal remains blocked.

The earlier add-only scope above describes the original assessment; this section supersedes that restriction. Deployed enforcement and loader removal remain subject to live acceptance.

## Featured-date updates — reviewed 2026-10-09

The same ADE source's jazn-data.xml:15214–15252 grants learningCommunities
update. CommunityLearningHierarchyDEOImpl.java:850–865 runs validation on
modified association entities; :934–983 handles feature dates and enforces
start/end ordering. Current canonical Describe confirms child PATCH and writable
featuredStartDate/featuredEndDate; the supplied Topic–Course HAR establishes
that exact child update path. Extend the conservative delivered Learning
Specialist + exact authenticated active-manager assessment to `feature` for
Official/Topic catalog_relationship and Category topic_relationship. This is
an assessment, not proof of deployed enforcement; retain all current identity,
subtype, explicit denial and exact target checks. No contribution-only scope,
clear operation, privilege grant or REST fallback is added.
