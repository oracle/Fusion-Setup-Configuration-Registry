# Individual Community member addition access assessment

Scope: only POST to direct learningCommunities/membershipCriteria for an existing
Active parent, individual Person method and explicit voluntary or required membership. No manager
change, role withdrawal, approval/rejection or nested-group route is enabled.

Read-only VM review on 12 October 2026, under fusionapps/hcm/components/hcmLearn:

- src/META-INF/jazn-data.xml, WLF_MANAGE_CATALOG_LEARNING_COMMUNITY_PRIV permission set (around 15225–15280), grants learningCommunities create/update/get/describe actions. The existing catalog-access-source-evidence.md crosswalk maps Learning Specialist to this aggregate privilege.
- common/restModel/.../LearnerRestAM_LearnLearningCommunitiesVOResources.xml binds the direct criteria to UserAccessGroupVO; the resource is under learningCommunities. Current Describe confirms collection POST.
- common/model/.../items/communities/view/UserAccessGroupVORowImpl.java:1600–1630 accepts membershipType, defaults omitted processingRule to one-time internal N and withdrawOnProcessing N, and invokes entity creation. It does not establish a separately named child create privilege.
- The admin UI saveMemberChain and onMemberSelectionChain establish ORA_DEST_INDIVIDUAL, membershipCriteriaTypeId=PersonId and membershipType=ORA_JOIN_ASSIGNMENT.

The add-only adapter requires a current verified OAuth subject, complete active
SCIM Learning Specialist role evidence and independent exact session-person
correlation to an active manager record under the selected parent. This is a
conservative source-backed assessment, not a claim that all possible service
permission branches have been reproduced. CommunitiesSecurityUtil has distinct
Official versus Category/Topic specialist permission paths; live Fusion enforces
those and can reject the approved load. No permissions are granted by this adapter.

Supplied access audits are not discarded, known denials fail, and unreviewed
object-access evidence blocks. Core loader access is assessed separately using
its existing disclosed enforcement contract. Read success alone is insufficient.
Actual acceptance across subtypes remains a required live test. Existing task
access policies are not broadened for unrelated operations.

Type-change preparation also permits the current verified Learning Specialist and
active community-manager assessment. The source review in
`community-membership-operation-contract.md` confirms the userAccess setter accepts
regular/required transitions, and `community-operation-contract.md` records parent
child-update security enforcement. No separate audit artifact is mandatory;
any supplied audit must match the exact operation and community and pass assessment.
Known denials, identity failures and missing active-manager evidence block.
This assessed policy does not establish live permission or successful transition.
The attempted VM recheck on 15 October found the prior ADE paths unavailable;
the earlier dated source evidence remains the provenance. Topic type changes passed live in both directions on 15 October 2026; Official
and Category transitions were not independently live verified.
