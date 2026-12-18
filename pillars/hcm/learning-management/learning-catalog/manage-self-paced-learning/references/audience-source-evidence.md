# Audience security and server-generated fields

Reviewed through browser CodeSearch on 23 October 2026 in
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`. Indexed source does not independently
establish the exact target deployment. Retain fresh identity, complete roles,
Describe, group/person readiness and exact-operation approval separately.

## Exact audience permission

In hcmLearn JAZN (`jazn-data.xml:19153`),
revision `/st_fusionapps_pt-v2mibhcmbronze/263`, dated 9 October 2026:

- Lines 2316–2348 define `ORA_WLF_MANAGE_ALL_DIGITAL_LEARNING`, explicitly
  including `ORA_WLF_LEARNING_SPECIALIST_JOB` as a member.
- Lines 22950–22968 grant that aggregate role
  `WLF_MANAGE_ALL_DIGITAL_LEARNING_PRIV`.
- Lines 19152–19157 explicitly grant `learningItemAudiences`, of type
  `RestServiceResourceType`, the actions `get,describe,create,delete`.

This is a direct audience grant. Parent access, CAP visibility and successful
reads cannot substitute for it. An assisted access review can retain this
exact chain and current, complete signed-principal roles, with source/deployment
limits. Do not represent that review as a human security-owner sign-off or
target policy export. Explicit denials and failed reads remain blocking. For new self-paced audience
loads, missing manual grant evidence uses the bounded Fusion-enforcement
assessment in catalog-visibility-and-audience.md, without claiming verified grants.

## Fields populated by Fusion

`LearningAudienceVO.xml`
maps `learnRelationId`, `learnRelationNumber` and `createdById` to
`LearnRelationEO` at lines 146–190. The entity's
create method (`LearnRelationEOImpl.java:635`)
at lines 635–642 generates a missing relation number from the Learning
organization relation sequence and Learning item number prefix.

Audience Describe from the recorded test environment advertises:

| Field | Observed contract | Caller behavior |
|---|---|---|
| `learnRelationId` | BigInt, default expression, no inputRequired flag | Omit only with a current expression and no explicit input requirement. |
| `createdById` | BigInt, default expression, no inputRequired flag | Apply the same expression check. |
| `learnRelationNumber` | String, mandatory/inputRequired, inCreate | Omit under the exact reviewed entity create mapping; verify the resulting association. |
| `learningItemId`, `sourceTypeId` | String/BigInt, mandatory/inputRequired | Supply the exact positive identifiers. |

The adapter recognizes only those three reviewed server fields. Unknown
mandatory fields still block. Never invent relation numbers, creator IDs or
primary keys. Core Data Loader adds RestAction=POST to the four association
fields and owns captured-input approval and submission. Retain independent
readback and receipt-based reconciliation. This review does not claim live
self-paced audience creation through the new adapter.
# Learner audience reads and CAP contributor relations

Inspected on 23 October 2026 in the same CodeSearch series:
`fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/learningAudience/view/LearningAudienceVO.xml`.
Line 55 and the equivalent expression at line 629 distinguish User Group
`ORA_WLF_ACCESS` from `ORA_LEARN_ADMIN_CATALOG` / `ORA_WLF_CONTRIBUTORS`.
The `findAudienceByLearningItemId` criteria at lines 664–739 bind the exact
learning item ID and explicitly exclude `ORA_LEARN_ADMIN_CATALOG` at lines
708–715. Current target Describe advertises that finder and its item-ID input.
Use it for complete learner-audience readback instead of a plain item-ID query,
which also returns the administration link. Unknown, duplicate, extra learner or
wrong-parent results still block. No CAP association is removed or modified.
Audience identity pairs must be returned as JSON lists so protected independent
evidence can retain them without weakening its credential/session guard.

## Association readiness is separate from group processing

Inspected 28 October 2026 in HCM Bronze indexed 26 October 2026:
`DefaultAudiencesHelper.java`.
`validateLearningAudiences` (344–398) selects the eLearning source types, checks
the existing parent/Private visibility, validates source identity/type and rejects
duplicate relations. `validateSourceTypeDetails` (454–497) resolves Person or
learning-item IDs/numbers; `validateLearningItem` (499–518) uses exact finders.
No group processing status is required by those checks. The referenced
LearningItemVO query has no processing-status predicate. LearnRelationEOImpl
generates a missing relation number (635–642), independently of group processing.

FSCR therefore allows an active ORA_NEEDS_PROCESSING group for a new self-paced
audience link with a warning. This narrowly changes the association prerequisite;
it does not certify expanded membership or learner visibility, submit group
processing, or change the Learning Paths policy. Deployed-release correspondence
remains unverified; runtime registration/readback qualification is mandatory.
