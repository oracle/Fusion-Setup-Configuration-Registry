# Community readiness and operation boundaries

Applies to Official Communities, Categories and Topics. Use the selected
task workflow and current target evidence; this reference introduces no new
execution route or live acceptance claim. See the maintained
[operation contract](community-operation-contract.md) and
[capability assessment](community-grouped-feasibility.md).

## Requirements basis

The contracts below consolidate Learning Catalog requirements for Official
Communities, Categories and Topics, including membership, group processing,
contributions, assignments and UI dependencies. Internal source links and historical
tracker statuses are retained in project evidence rather than delivery guidance.
Design requirements do not prove that a capability is deployed on the selected target.

Current cumulative Oracle documentation was also checked:
[community membership](https://docs.oracle.com/en/cloud/saas/talent-management/fatul/oracle-learning-community-membership-and-managers.html),
[official communities](https://docs.oracle.com/en/cloud/saas/talent-management/fatul/official-and-self-service-communities-in-oracle-learning.html),
[categories and topics](https://docs.oracle.com/en/cloud/saas/talent-management/fatul/category-and-topic-communities-in-oracle-learning.html),
and [Learning profile options](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/profile-options-for-oracle-learning.html).
These explain broader product behavior; they do not expand the narrower
Learning Catalog Setup scope or prove an executable API registration. In particular, older
community catalog type lists must not replace the current task selector.

## Entry points and readiness boundaries

| Stage | Existing owner | Completion evidence |
|---|---|---|
| Normalize intent and subtype | Selected task SKILL.md; community_create_resolver.py for parent create | User title or uniquely resolved existing identity; retained child requests |
| Early/final readiness | catalog_preflight.py; task access-contract.json and foundation-contract.json | Request-bound identity, operation privileges, object scope, required foundations and complete mappings |
| Resolve parent fields | community_create_resolver.py; community_registration_contract.py; community_dff_assessment.py | Current Describe/LOVs, registration/template compatibility; separate parent_creation_ready and full_request_ready |
| Prepare parent create | community_create_handoff.py | Immutable unapproved artifact and Task Hook preview; no write occurs in this helper |
| Approve and submit | core.data-loader or core.runbook owner workflow | One approval for the exact artifact; accepted load ID and per-record outcomes |
| Monitor and verify | Existing Learning load monitor and declared REST reads | Terminal load status, parent identity/subtype/status and creator-manager result |
| Execute requested children | Exact registered operation or existing named Direct REST exception | Child-specific schema, access, serialization, impact, approval, process/readback evidence |

The shared helper implements bounded parent-create preparation. It does not
implement membership, group processing, Category links, assignments, moderation,
assets or DFF child writes. A ready registry is an instruction graph. A generic
child method, delivered enhancement or successful GET is not evidence that an
end-to-end child executor exists. Update/read contracts must be assessed
separately; do not feed update intent to the create-only helper.

For implementation runs, use the routed project/Run Book and record sanitized
artifacts, errors, run state and token usage there.

## Decisions and unresolved source differences

| Issue | Implementation treatment | Acceptance consequence |
|---|---|---|
| Official Summary required in requirements; REST description optional in inspected source | Preserve the established bounded REST mapping to learningItemDescription. For requested Redwood parity, establish the current Summary binding and required-property value; offer editable generation only when enabled and permitted | REST creation alone does not pass the requirements Summary/business-rule case. Missing parity evidence is an explicit gap, not proof of optional Summary |
| UI profile prerequisites versus backend creation | UI readiness uses the foundation route; discovered Redwood Official Communities controls require both ORA_WLF_CATG_TOP_REDWOOD_ENABLED and ORA_WLF_COMMUNITIES_REDWOOD_ENABLED at Y. Do not invent an absent control. Basic REST parent creation keeps its existing UI-independent scope | Test REST creation and UI navigation separately; never claim both from one result |
| Topic contributions disabled in an older inspected UI | Topic contributions and the newer requirements establish intended Topic support. Keep current target capability and writable mapping checks; do not inherit Official capability | Capture deployment-specific enable/disable and member-versus-manager results |
| Creator is initial manager versus post-commit assignment that can fail | Keep creator-manager assignment as an expected effect requiring separate readback | Parent success plus missing manager is partial/failed verification, never full success |
| Requirements require detecting post-approval changes; loader freezes preapproval evidence | Retain the single loader approval and existing freeze policy. Direct REST exceptions keep immediate pre-write checks | Unobserved concurrent changes remain a documented gap until a supported concurrency contract exists; no claim of full AT-08 compliance |
| Legacy requirements include deferred Draft/lifecycle/delete and creation-time Category ideas | Learning Catalog Setup selected scope remains Active-only; Category association is a post-create dependency unless expressly supported | Reject unsupported lifecycle requests; do not treat deferred headings as released scope |
| SDD section 19 mentions Categories as well as Topics | Requirements section 19 and Learning Catalog Setup limit this uptake to Topic ratings | Do not enable Category ratings from that SDD sentence |
| Membership requirements say manager scoreboard is always 1 despite allowing multiple managers | Interpret safety as at least one; display actual active-manager count. Source owner must clarify the contradictory sentence | Include a two-manager test; never hard-code a count of 1 |
| Membership listing is described as unrestricted after page access | Keep existing task access and separate person-selection scope checks; use only the selected service's authorized response | Do not bypass person security or assume every listing row is eligible for mutation |
| Older Category membership default differs from newer membership design | Read runtime defaults and disclose required/voluntary, evaluation and withdrawal choices | Do not silently convert voluntary membership to required or enable withdrawal |

## Completion evidence

Retain task/subtype, operation, registered component ancestry, exact mappings,
privileges, keys, processing semantics and verification timestamps. Missing
evidence blocks only the affected scope. Track each operation as pending,
blocked, failed or verified. Parent submission is not parent verification; group
submission is not member completion. On timeout report target, operation, job ID,
last state, elapsed wait and next-check path. Resume reads without replaying a
successful or uncertain mutation.
