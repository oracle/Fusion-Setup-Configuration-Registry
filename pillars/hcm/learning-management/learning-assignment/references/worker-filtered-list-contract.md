# Existing Worker assignment filtered lists

Administrator profile creation accepts an existing accessible Worker assignment
filtered list by exact name or decimal list number, alone or mixed with the
released Person/FILE/Directs/Org/User Group audiences. Retain one native
`ORA_WORKER_ASGN_FLTRD_LST` criterion with `assignmentProfileCriteriaTypeId=ListId`.
Do not flatten the dynamic list into Person rows or a roster. The currently
inspected resource has no separate business-number attribute: **List number**
means its native decimal `ListId`, preserved losslessly as text. Numeric names
are still names; untyped name/number collisions require explicit selection.

This implements the supplied design specification's existing-list requirement. Creating/editing
list definitions remains with HCM Tool; [Learning assignment filtered lists](learning-filtered-list-contract.md) and
analyses retain their own contracts. The shared adapter retains Worker defaults;
Learning callers must pass their explicit criteria type. Required/Voluntary and Once/Continuous use
the existing catalog matrix; Events remain Once only.

## Backend preflight: audience-selection access

After the normal router/project/Run Book/target/catalog/readiness checks and
local create-scope validation, `LAP.RESOLVE_REFERENCES` selects
`resolve_assignment_worker_list_access` **only for a Worker filtered-list request**,
before resolving its list. No Learning UI navigation is required. Reuse the
current Core authenticated session and its verified OAuth user subject for the
selected target; never ask the user to type a username as identity evidence.
The existing Learning Catalog [catalog_identity.py](../../learning-catalog/scripts/catalog_identity.py) `verified_subject`
helper can verify that same session's signature, issuer, client, target audience,
lifetime and user mapping. Its trusted OIDC discovery/JWKS reads are selected here
only when current verified identity is unavailable; use the enrolled issuer and
its existing metadata guards, never a URL from unverified token claims. Login or
renewal, when needed, remains with Core authentication under the active workflow.

The exact functional privilege is
`WLF_SELECT_LEARNING_AUDIENCE_BY_FILTERED_LIST_PRIV`
(Select Learning Audience by Filtered List). It grants `view` on:

`/vbcs/hcm/learning-assignments/flows/main/pages/assignment-details/actions/worker-assignment-filtered-list`

Call `worker_filtered_lists.observe_selection_access(context=..., identity=...,
core_get=..., observed_at=..., audit=...)`. `identity` is the verified
`{userName, source: verified_oauth_subject}` result, bound to the same Core session;
`core_get` is the existing Core REST GET callback, not a new transport.

- With no audit supplied, the adapter performs one exact-user
  `GET /hcmRestApi/scim/Users` with `filter=userName eq <JSON-quoted principal>` and
  `count=2`. Require one active exact user, complete user/role results and literal
  role codes. Do not request `attributes`, whose support varies on inspected pods.
- Accept the reviewed chain Learning Specialist
  `ORA_WLF_LEARNING_SPECIALIST_JOB` ->
  `ORA_WLF_LEARNING_ASSIGNMENT_MANAGEMENT_DUTY` -> the exact privilege. Also accept
  any of the three directly granted duties below when actually returned in the
  complete role result. A generic integration role, custom role name, display
  label or successful profile/list read cannot establish this chain.
- This follows Learning Path audience's documented-role assessment policy:
  `basis=documented_role_chain_assessment`, `grants_verified=false`,
  `deployment_verified=false`. It satisfies this local preflight with its warning
  retained in the proposal, exact Core preview and final outcome. Do not claim a
  target effective-policy export. Fusion enforces the approved operation.
- For an unmapped/custom role, consume an attributable current HCM-security audit
  with exact user, resource, `view` action and privilege. The host obtains and
  normalizes it through the security owner; the adapter does not manufacture or
  generate a report. Its envelope requires `owner=hcm-security`, nonempty
  `report_reference`, exact `context`, `complete=true`, aware `observed_at` and
  `rows` containing `userName`, `resource`, `operation`, `privilege`, `decision`.
  A matching allow establishes `basis=effective_access_audit` and verified grants.
  A matching deny takes precedence. An invalid, missing-grant, stale or wrong-user
  supplied audit blocks without falling back to role inference.

Unknown roles, inactive/ambiguous/incomplete accounts, identity mismatch and denied
or failed reads remain blockers. Do not fall back to a browser, another principal
or an unverified allow flag. Core handles its declared one-time cached-token
401/403 recovery; no task-local retries or new security grants are introduced.
SCIM-read access is a prerequisite for the role path, not itself the filtered-list
privilege; where unavailable, use current owner-audit evidence. This step creates
no assignment and changes no security configuration.

The access observation is private, digest/context/time bound and valid for at
most five minutes. Repeat the backend check immediately before Core capture when
stale. Core task rules consume the retained observation locally; all list GETs
remain in their existing `LAP.RESOLVE_REFERENCES` fusion-rest route. Keep the role
and list observations private; persist only sanitized status, basis, failure class,
source/artifact references and next action. Digests detect drift, not provenance.

## List reference resolution and preparation

At `resolve_assignment_filtered_list`, inspect current hcmLists Describe through
Core REST. Require collection/item GET, `findByWord`, and ListId/Name/Active/
ObjectName/Subscriber. Supply its observed runtime or versioned collection path
to [worker_filtered_lists.py](../scripts/worker_filtered_lists.py) `resolve`, with the existing authorized Core GET
callback (Framework 9), current context and access observation.

The adapter reuses Learning Audience's bounded, fully paged collection reader
with `findByWord;Subscriber=LEARNING,ObjectName=WORKER_ASSIGNMENT_EXTRACT`, matches
the exact name/number, and independently rereads `hcmLists/<ListId>` through Core.
It requires `Active=Y`, `ObjectName=WORKER_ASSIGNMENT_EXTRACT`,
`Subscriber=LEARNING`, stable identity and current access. Preserve ambiguity;
show candidate names/numbers/status and request the intended number. No match
routes a missing dependency to HCM Filtered Lists without creating it. Denied,
failed, incomplete and timed-out reads are not no-match results. Use the selected
principal throughout; item visibility alone does not satisfy selection privilege.
Optional ListScope/Criteria/LastUpdateDate are retained when returned to detect
definition drift; do not invent scope/status meanings absent from current metadata.

Use `CapturedMixedAudience` even for one list. Each selection contains unique
`reference`, `type='ORA_WORKER_ASGN_FLTRD_LST'`, and `filtered_list=<resolve result>`.
The builder validates current native schema and PARENT AssignmentProfileImportKey
linkage, omits the generated criterion ID and emits no business-number attribute.
`review_for_proposal` requires the retained `mixed_context` and fresh
`reference_observations`. Display `worker_filtered_lists` names/numbers/access
check time and retain them through exact proposal selection and Core capture.
Show selection access as assessed or audit-verified; preserve its basis, warning
and deployment-verification limit. Selection permission and readable list identity
are separate checks; neither proves complete worker-population visibility.
Changed list identity/definition, stale access or changed context requires fresh
preparation and a revised proposal. Bind the actual complete Core rows with
`bind_capture`; run every current task/native rule and unchanged Core preview
approval. A scope-validator pass alone does not establish list/access readiness.

## Dynamic membership and completion

Ordinary creation retains native Fusion expansion with an explicitly unverified
advance eligible count and overlap. The design specification table's list-reference requirement is
satisfied by exact accessible selection; this does not claim full advance-roster
requirements compliance. A user requiring a secured advance count/list or strict
requirements evaluation still selects `fdd_strict`, whose complete population
provider remains mandatory **in addition to** fresh list identity/access checks.
A supplied failed/empty preview cannot be discarded to select native expansion.

After attributable terminal processing, read the complete saved profile, criteria
and qualified native learner-union resource, including error/missing-record rows.
Reresolve each retained list and access observation; pass fresh `list_observations`,
context/time and completion flags to `CapturedMixedAudience.reconcile`. Compare
saved native list IDs, parent identity, complete learner outcomes and union count
bounds; never add overlapping criterion counts or freeze membership from an old
preview. A changed definition returns WORKER_LIST_CHANGED_RECONCILE_REQUIRED,
without replay. Zero native results are reported as verified NO_WORK, not generated
assignments. Missing/duplicate/unexpected/errored or pending results remain visible
and partial errors return nonzero status. Later Continuous membership, renewals,
ingestion and search are separate observations, not inferred from initial success.

## Evidence and limits

Read-only source checked 10 November 2026 through Claw:

- Learning UI `main`, index 10 November 03:06:08 UTC: assignment-details-page.html
  revision `46bce36d0d922a9b02266763afcadd27c0489e61`, lines 117–125 gates the
  Worker selector on the action permission; lines 162–167 bind hcmLists by Name.
- onAudienceSelectionChain.js revision `e62fd0ba8f307a22ad3f1bdda95af9a3d0727851`,
  lines 33–38 sets ListId and removes criterion business number.
- assignment-details-page.js revision `50eaa763e7883e0e3f452c2edcf3f84182eb0d89`,
  lines 47–51 emits native type/ID; assignment-details-page.json revision
  `46bce36d0d922a9b02266763afcadd27c0489e61`, lines 805–820 exposes ListId, not
  a separate ListNumber. Preserve IDs as decimal strings, avoiding JS precision loss.
- HCM Bronze Code Search, index 8 November 07:01:31 UTC:
  DefaultAssignmentProfilePersistenceHelper.java lines 756–768 validates exact
  Worker object/subscriber/active state. Resolved label/revision and deployed
  target correspondence are unverified; no live create acceptance is claimed.
- The same index's hcmLearn JAZN (maintainer source evidence retained outside distribution),
  file revision `/st_fusionapps_pt-v2mibhcmbronze/265`, header 1 November 2026:
  lines 2030–2057 make Learning Specialist a member of Learning Assignment
  Management; lines 20229–20265 define the filtered-list privilege and exact
  Worker action; lines 22599–22722 grant it to
  `ORA_WLF_LEARNING_ASSIGNMENT_MANAGEMENT_DUTY`,
  `ORA_WLF_LEARNING_CATALOG_ALL_ITEMS_MANAGEMENT_DUTY` and
  `ORA_WLF_LEARNING_CATALOG_MANAGEMENT_DUTY`. This is source evidence, not the
  target user's effective grant export.
- The [Applications Common 26D books](https://docs.oracle.com/en/cloud/saas/applications-common/26d/index.html)
  identify the October 2026 REST guide. Its
  [exact-user collection API](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-hcmrestapi-scim-users-get.html)
  documents the filter, pagination, active account and role-code fields. Its
  [SCIM use cases](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Use_Cases.html)
  describe separate SCIM access requirements. The 26D
  [User and Role Access Audit Report](https://docs.oracle.com/en/cloud/saas/applications-common/26d/faser/user-and-role-access-audit-report.html)
  documents function/data grants and the prerequisite security-data import.
  A newly captured old report is not fresh evidence; the security owner must
  establish its current target/security-data provenance. Generating or refreshing
  that report is not selected by this assignment preflight.
- Latest published Learning update checked as 26D at Oracle's readiness entry;
  current cumulative [profile documentation](https://docs.oracle.com/en/cloud/saas/talent-management/famla/create-and-manage-learning-assignments.html)
  lists Worker filtered audiences. No older-release page is used for this addition.

The ALM connector lacked its configured token; the already-authorized read-only
browser source route supplied the evidence. No source credentials were collected.
Local regression evidence covers preparation, access denial/drift, capture and
outcomes; current target metadata and normal approval remain per-run prerequisites.
