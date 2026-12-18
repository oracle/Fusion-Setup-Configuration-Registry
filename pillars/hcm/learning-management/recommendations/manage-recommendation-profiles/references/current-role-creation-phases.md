# Current-role native creation phases

Applies to Popular in current role (`ORA_WLF_RECOM_POPLR_JOB`) and Trending in
current role (`ORA_WLF_RECOM_TRND_CUR_ROLE`) with Directs, Organization or Analysis.
This corrects the FSCR pre-preview gate; it does not certify a live deployment.

| Phase | Required evidence |
| --- | --- |
| Before submission | Declared route and target, current administrator/loader access assessment, exact manager PersonId for Directs/Organization or exact Analysis reportName/template and selection access, fresh applicable references, immutable Core preview and approval |
| After submission | Receipt-bound profile identity and complete persisted criteria/configuration through the existing verification route |
| After processing | Correlated processing, independently observed destination membership and effective principal/security context, effective HRT relation-type-2 category coverage and actual recommendation outcomes |

A complete roster and every recipient's job-profile relationship are not native
save prerequisites for these three criteria. Missing relationships can affect
category population and results; moving the check does not imply those results
exist. Worker JobId alone is insufficient to prove category coverage. Configuration
readback, catalog discovery, counts or ESS success alone do not prove membership
or delivery. Unknown, failed or partial processing remains unverified or failed.

Analysis catalog resolution supplies report identity, not report execution.
Observe the actual PROCESS context, report prompts, complete paging and errors;
PREVIEW results and catalog access do not establish PROCESS membership. Hierarchy
expansion likewise depends on the effective manager, time and principal context.
No new Analysis execution, role-read or hierarchy enumeration provider is enabled.
Known access denials and ordinary identity/template checks remain pre-submit.

`recommendation_dependencies.post_submission_requirements` records these pending
obligations in new immutable proposals. Validation recomputes them from the request,
so removing obligations or supplying a success flag cannot qualify them. Local
proposals remain execution-disabled and Core owns live preview/approval. Existing
stored proposals are not silently rewritten or reapproved.

The User group/current-role guard remains: the inspected role-category query does
not map that destination. Other audience provider gates, native-file qualification,
strict saved-list extraction and maintenance preservation are unchanged. Explicit
native saved lists also place membership/relation-2 results after processing under
the [saved-list assurance contract](saved-list-assurance.md); selection access and
supported observation routes remain pre-submit dependencies.

## Source basis and limits

Read-only source inspection used ADE label
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261118.1700.S` on 2026-11-19.
Paths below are relative to `fusionapps/hcm/components`:

- `hcmLearn/wlf/common/model/src/oracle/apps/hcm/wlf/common/model/recommendations/helper/`:
  DirectsCriteriaHelper and OrgCriteriaHelper have empty `validateCriteriaData`;
  AnalysisCriteriaHelper validates no roster and resolves/creates its internal
  report destination in `process` (lines 23–65).
- In that recommendations tree, `entity/RecommendationProfilesEOImpl.java`
  validates profile fields (233–250) and submits processing after commit (254–289).
- `ess/view/RecomProfDestPersonRoleProfileVO.xml` (65–130) joins persisted active
  destinations/persons, processing details and effective HRT profile relations
  (`relation_id=2`). Its destination mapping includes these three native types.
- `hcmEngagement/learn/core/model/hcmEngmtLearnCoreModel/src/oracle/apps/hcm/engagement/learn/core/model/events/assignments/framework/destinationHandler/`:
  PersonDestinationHandler expands ManagerHierarchyWOOfferPVO with manager/time
  and principal-dependent manager inclusion (118–154). AnalysisDestinationHandler
  declares asynchronous expansion (246–252), uses PROCESS for processing reads
  (271–300) and PREVIEW for preview (343–353); some exception paths return empty
  results, so emptiness alone is not successful evaluation evidence.

These source observations support phase placement, not proof of target security
parity, deployed version, complete membership or successful delivery. Exact hashes
and bounded excerpts are retained in the bug 40322216 implementation project run.
No Fusion request, job, report edit or privilege change is part of this correction.
