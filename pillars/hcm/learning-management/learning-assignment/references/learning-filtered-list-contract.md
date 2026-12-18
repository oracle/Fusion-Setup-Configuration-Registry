# Existing Learning assignments filtered list

Administrator profile creation accepts **Learning assignments filtered list** by
exact existing name or native decimal list number, alone or mixed with other
released audiences, including Worker lists. Required/Voluntary and Once/Continuous
follow the existing catalog matrix; Events remain Once only. Keep one native
`ORA_LEARNER_ASGN_FLTRD_LST` criterion per selected list with
`assignmentProfileCriteriaTypeId=ListId`. Preserve large IDs as decimal strings.
Do not flatten the list into people, a file, or a Worker criterion. Creating or
editing list definitions remains with the unavailable HCM Filtered Lists owner.

## Routed reference and access checks

Use the [Worker list contract](worker-filtered-list-contract.md)'s existing Core
identity, bounded REST, freshness, capture and completion mechanics, with the
following explicit Learning-specific values. No new transport, authentication,
browser fallback, security grants or direct submission is introduced.

| Property | Learning list value |
|---|---|
| Business intake choice | Learning assignments filtered list |
| Access lookup at LAP.RESOLVE_REFERENCES | resolve_assignment_learning_list_access |
| Reference lookup at LAP.RESOLVE_REFERENCES | resolve_assignment_learning_filtered_list |
| Native criteria type | ORA_LEARNER_ASGN_FLTRD_LST |
| Shared lookup source (not a native criteria type) | ORA_LEARNING_RECORD_LIST |
| Finder | findByWord;Subscriber=LEARNING_AUDIENCE,ObjectName=LEARNING_RECORDS |
| Required eligibility | Active=Y, ObjectName=LEARNING_RECORDS, Subscriber=LEARNING_AUDIENCE |
| Functional privilege | WLF_SELECT_LEARNING_AUDIENCE_BY_FILTERED_LIST_PRIV |
| Exact view resource | /vbcs/hcm/learning-assignments/flows/main/pages/assignment-details/actions/learning-assignment-filtered-list |
| Proposal/result summary | learning_filtered_lists |

After normal task/target/identity/catalog/scope checks, call the shared
[worker_filtered_lists.py](../scripts/worker_filtered_lists.py)
`observe_selection_access`, `resolve`, `validate_access`, `validate_observation`
and `build_create_population` with `criteria_type=LEARNING_TYPE` when using them
directly. Their default remains Worker for existing callers. The mixed adapter
passes the selected type explicitly. Never reuse a Worker access observation for
a Learning list: owner, exact action, category and observation binding must match.

The source-reviewed role chain is shared with Worker selection. Current same-user
SCIM role assessment retains `grants_verified=false`, `deployment_verified=false`
and `LEARNING_LIST_ROLE_ACCESS_ASSESSED` through preview and final outcome. An
attributable current security-owner audit must allow the exact Learning resource,
`view` and privilege. A supplied deny, wrong-action or invalid audit blocks without
role fallback. Readable list data alone is not selection-permission evidence.

Require current Describe collection/item GET, finder and required fields. Use
complete bounded discovery followed by independent selected-item reread. Exact
name/number ambiguity requires explicit selection; no match routes to the list
owner without creating a definition. Inactive, wrong-category, denied, changed,
incomplete or timed-out reads block. List and access evidence must be private,
digest-bound to target/principal/Evaluate As/item and no older than five minutes.
Persist only sanitized diagnostics, never role lists or customer payloads.

## Preparation, capture and completion

Use `CapturedMixedAudience` even for one list. Each selection has a unique
`reference`, `type='ORA_LEARNER_ASGN_FLTRD_LST'` and `filtered_list=<resolve result>`.
Retain current `reference_observations` and `mixed_context` through
`review_for_proposal`, proposal selection and exact whole-population `bind_capture`.
Show names/numbers, criteria type, access basis/time and warnings in
`learning_filtered_lists`; keep Worker summaries separate. Omit generated
criterion IDs and invented business-number attributes. Validate current native
schema and parent import-key linkage. Existing Core preview and approval apply.

Ordinary creation uses Fusion's native expansion with unverified advance eligible
count and overlap. Explicit `fdd_strict` still requires a complete secured
population provider in addition to fresh kind-matched list/access observations;
a supplied failed or empty preview cannot be discarded to change policy.

After receipt-bound terminal processing, obtain complete saved profile, criteria
and native learner-union outcomes, including missing/error rows. Reresolve all
selected lists and permissions; pass kind-matched `list_observations`, current
context/time and complete-read flags to `CapturedMixedAudience.reconcile`.
Compare the native type and ID, parent, complete union and count bounds. Do not
add overlapping criterion counts. Definition drift produces
`LEARNING_LIST_CHANGED_RECONCILE_REQUIRED`; missing/stale/wrong-kind evidence
produces `CURRENT_LEARNING_FILTERED_LIST_REQUIRED`. Reconcile the original
receipt without replay. Zero results are verified `NO_WORK`; partial failures
retain errors and nonzero status. Initial success does not verify later
Continuous membership, renewal, ingestion or search.

## Source evidence and limits

Read-only source reviewed through Claw on 11 November 2026:

- Learning UI main, index 11 November 03:07:21 UTC:
  assignment-details-page.html (maintainer source evidence retained outside distribution),
  revision `46bce36d0d922a9b02266763afcadd27c0489e61`, lines 123–127 gates
  `ORA_LEARNER_ASGN_FLTRD_LST` on the exact Learning action; lines 162–167 bind
  the Learning list selector. Same-revision page JSON lines 348–355 defines
  learningAssignmentListSDP, getAllLearningAssignmentLists, hcmLists and ListId.
- onAudienceSelectionChain.js revision
  `e62fd0ba8f307a22ad3f1bdda95af9a3d0727851`, lines 33–38 sets ListId for both
  list kinds and removes business number. Page JS revision
  `50eaa763e7883e0e3f452c2edcf3f84182eb0d89`, lines 47–51 emits native type/ID.
- HCM Bronze, index 10 November 12:51:58 UTC:
  DefaultAssignmentProfilePersistenceHelper.java (maintainer source evidence retained outside distribution),
  lines 769–778 validates Learning Records / Learning Audience and Active Y.
  Exact source revision and deployed target correspondence remain unverified.
- hcmLearn JAZN (maintainer source evidence retained outside distribution),
  revision `/st_fusionapps_pt-v2mibhcmbronze/265`, header 1 November 2026,
  lines 20229–20257 grants the same privilege to the distinct Learning and
  Worker actions. The Worker contract records the shared duty/role chain and
  current SCIM/audit documentation. This is not a target effective-grant export.
- Latest published Learning release checked as 26D at
  [Oracle HCM readiness](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html).
  Current cumulative [Create and Manage Learning Assignments](https://docs.oracle.com/en/cloud/saas/talent-management/famla/create-and-manage-learning-assignments.html)
  documents both filtered audience kinds. No older-release documentation is used.

Local regression tests cover discovery, access separation, single/mixed native
preparation, strict evidence, proposal/capture, batching and outcomes. Live target
create acceptance and future processing were not exercised. Current metadata,
access and normal workflow approval remain per-run prerequisites.
