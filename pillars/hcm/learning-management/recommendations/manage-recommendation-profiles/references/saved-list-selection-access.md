# Recommendations saved-list selection access

## Declared workflow and API

This is a conditional REC-LOOKUPS (`fusion-rest`) adapter for explicit native
saved-worker-list creation, after router/project/Run Book/target/catalog/readiness
and REC-INPUT/REC-DEPENDENCIES checks. It does not bypass other dependency gaps.
Use `recommendation_saved_audiences.capture_native(audience, scope, target_origin,
collection_path=..., identity=..., core_get=..., utcnow=..., audit=...)`.
The owning host supplies the current target-bound Core GET callback and its
verified OAuth subject `{userName, source: verified_oauth_subject}`. Never obtain
identity from typed input. When verification is needed, use the existing Catalog
`catalog_identity.verified_subject` under its declared identity route, with
trusted enrollment metadata. This adapter does not parse tokens or perform login.

`scope` binds environment, principal and inputFingerprint. The observed hcmLists
collection path must pass the shared Learning Audience path validator. Calls are:

1. GET the selected collection's `/describe`. Verify current required fields,
   collection/item GET and collection finder `findByWord`.
2. Use Learning Audience `filtered_list_lookup.collect` through that same Core
   callback: complete bounded pages for LEARNING / WORKER_ASSIGNMENT_EXTRACT.
   Resolve one exact active name; ambiguous/partial/missing definitions block.
3. Assess the Recommendations action for that ListId using
   `recommendation_selection_access.observe`. Without an owner audit, GET
   `/hcmRestApi/scim/Users` with JSON-quoted exact `userName` filter, count=2,
   timeout=15. Require one active exact account and complete role results.
4. Independently GET the selected ListId, compare captured definition fields and
   qualify the resulting scoped snapshots and access observation.

Only GET is used. No list extraction, login/renewal, user/role update or create is
selected. Core owns auth, target pinning, response handling and its declared auth
recovery; this adapter never retries or switches principals. Access/read errors
retain their actual failure classification. Unknown or denied selection access
is an auth/authz blocker; missing describe/finder support is a catalog mismatch.

## Reviewed permission policy

The exact privilege is `WLF_RECOMMEND_BY_FILTERED_LIST_PRIV`, `view` on
`/vbcs/hcm/learning-resources/flows/main/page/recommendation-profile-details/actions/recommend-by-filtered-list`.
Read-only hcmLearn JAZN at Bronze label 261118.1700.S explicitly grants this
permission set directly to `ORA_WLF_LEARNING_SPECIALIST_JOB`. That is the only
mapped role in this adapter. Assignment-management duties and custom/display
role names are not inferred to carry the Recommendations grant.

A complete current mapped-role observation has
`basis=documented_role_chain_assessment`, decision=assessed,
grants_verified=false and deployment_verified=false. Retain the warning in
private proposal findings, Core rule issues and completion reporting. It satisfies
the selection-access assessment, not independent effective-policy verification.
Fusion still enforces the approved operation. It grants no write authorization.

For custom/unmapped roles or unavailable SCIM reads, the host may supply a current
attributable security-owner audit. Require owner=hcm-security, nonempty
report_reference, complete=true, exact context (including origin, ListId and input
fingerprint), timestamp and rows for the exact user/resource/view/privilege.
A matching deny takes precedence. Wrong-user/action/privilege, incomplete, stale
or denied supplied audits block; do not discard them and fall back to roles.
This adapter consumes the owner's report; it does not generate a security report.
An audit's digest detects drift, not provenance. Do not treat a caller's allow flag
or reconstructed envelope as an observation from the active workflow.

## Retention, rules and approval

The private assessment is versioned, hashed and context/time-bound. It preserves
its basis, warnings, source and source audit attribution. Maximum lifetime is five
minutes, including list snapshots; retain the earliest `validUntil`. No approved
or failed observation may migrate to another target, subject, ListId or input.

`capture_native` supplies the selection shape consumed by mapping. Proposal build
stores `savedListAccessRule`; validation recomputes it from the exact origins,
target and original observation time. `recommendation_prepare` exposes the same
result in `savedListAccessRules`. Bare legacy allow flags remain readable as local
drafts but cannot pass this rule. Provider-style evidence cannot lose its rule or
warnings even if someone recomputes the proposal hash.

At REC-LOOKUPS and again immediately before actual Core capture, call
`recommendation_saved_audiences.access_rule(request, audience_origins, target,
unit_fingerprint, now=<current time>)`. It returns a standard rule result with
source=ora_reference_lookups.md and passed/blocked/not_applicable. This is only the
saved-list subcheck. Merge its issues and earliest validUntil with the other
required REC-LOOKUPS findings; the resource passes only if all applicable checks
pass. A failed subcheck cannot be replaced with a success flag. Keep all Core
approval state in memory. Display Core's immutable approval unchanged; do not add
a separate confirmation for the warning. Reacquire and re-preview stale/drifting
observations. Never replay a write to fix a readback gap.

Selection access no longer has an unconditional provider-unavailable gate.
Strict extraction/security/completeness remains separately gated. New ordinary
Learning Item proposals use the versioned [staged creation contract](native-creation-integration.md);
old native proposals retain their prior gate. Required configuration/processing
reads and separately requested full-audience diagnostics remain distinct. Configured identity, a passed access rule or a saved
profile does not prove effective membership or recommendation delivery.

## Shared code and source limits

`learning-management-common/scripts/selection_access_evidence.py` contains the
existing Assignment exact-account and audit parsers. Assignment retains its
public API, mapped roles, privilege, contexts and warnings through thin wrappers;
Recommendations supplies its own policy. No shared authentication client or
new transport was introduced. Source establishes the mapping, not target
deployment or end-to-end ESS data-security parity. Live checks have not been run.
