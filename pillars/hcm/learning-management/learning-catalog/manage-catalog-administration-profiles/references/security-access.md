# Persona access assessment

Before approval or execution, follow the mandatory [security prerequisite report](security-prerequisites.md). Apply this route’s existing readiness and assessment policy; known denials block, and unverified grants remain explicit. This report adds no execution route or approval authority.

Use `cap_access_assessment.assess(cases, target=..., now=...)` to summarize
attributed results from authorized access checks. This local helper makes no
requests, authenticates nobody and grants no roles. It does not replace shared
role-access assessment, operation readiness or exact approval.

Every case specifies a sanitized case ID, persona, pseudonymous exact persona_ref,
operation, exact profile/content
scope reference, expected allowed/denied outcome and policy source. Unknown policy
must be qualified, not filled from an assumed visibility rule. Supported personas:
implementer, contributor, noncontributor_admin, override_admin, learner. Supported
checks: view_content, manage_content, select_person, load_data, enroll.

An observation must bind the same HTTPS target, persona, persona_ref, operation and scope,
with identity_verified=true, source reference, timezone-aware observed_at and a
result allowed/denied/pending/unverified/error. Missing or stale evidence stays
pending; transport error is not an observed access denial. Default freshness is
one hour (configurable1..86400seconds); future timestamps are not accepted as proof.
The helper compares supplied observations, not independently executed evidence.
Do not fabricate an observation to close a test. Keep raw identity/security data
private; retain only anonymous cases/counts and references in project records.

An observation also requires `basis: observed_action` to pass. Permission hints,
visible controls, role assignments and membership use `permission_hint`,
`role_assignment` or `membership`; they remain pending access evidence. For
`manage_content`, a visible Edit button is not a completed edit. Transport errors,
an empty collection and an ambiguous not-found response are not authorization
denials. Attribute `denied` only to an actual scoped authorization outcome.

Use `assess_suite(cases, required_case_ids=[...], target=...)` for acceptance.
Freeze the required IDs from the qualified test matrix before collecting results.
Omitted cases keep the suite pending; unexpected IDs are rejected. A passing
subset from `assess` is not security closure. Even a complete suite certifies only
its declared cases, not all accounts, future grants or all content.

## Verification sequence and handoff

1. Reconcile project binding with current configured target. Identify an isolated
   CAP and actual content associated with it; CAP metadata visibility is not the
   same as content access. Do not change seeded profiles or business content.
2. Define separate contributor, noncontributor administrator, central override
   and learner cases with exact pseudonymous identity and scope references.
   Record the qualified policy expectation per case, including functional-grant
   prerequisites and visibility. Do not infer account roles from display names.
3. Select the supported verification workflow and establish the actual signed-in
   identity for each case. Do not relabel the implementer's token as another
   persona. If no authorized identity/content or declared route exists, retain
   pending cases and request those inputs; do not invent a REST/browser fallback.
4. Collect access observations separately from membership, permission hints and
   role evidence. Successful management/load/enrollment tests require their own
   authorized actions; never make writes as permission probes.
5. Assess the full required matrix. Explain observed failures and missing evidence
   separately. Missing-role handoff must identify target, principal alias, desired
   business action, observed denial/source, qualified assignable-role mapping and
   data scope. Unknown mappings remain unknown. The administrator owns least-
   privilege role qualification. When selected, the security-provisioning.md
   handoff delegates missing assignments and propagation to Common; reassess afterward.

The acting-user person-selection check is distinct from the selected contributor's
catalog-management duties. Source checks `WLF_CHOOSE_LEARNER_PUBLIC_PERSON_DATA`
on `PER_PERSONS`; an individual-add failure does not by itself diagnose the target
person's missing role. Do not prescribe broad administrative access as a fix.

Public guidance: [Set up Oracle Learning](https://docs.oracle.com/pls/topic/lookup?ctx=fa-latest&id=u30266302)
describes role/duty/privilege-dependent access and catalog-profile segmentation.
The former Catalog Administration Profiles topic now redirects readers there.
It is functional guidance, not a deployed assignable-role map or grant API.

## Required distinctions

- Acting implementer: CAP management, person-selection and loader rights are separate.
- Designated contributor: effective membership is not proof of functional privileges
  or successful viewing/editing. Verify as the actual contributor, not an administrator.
- Noncontributor administrator: test viewing separately from managing for each
  visibility. Removing one contributor source can leave other-source/override access.
- Central override: attribute access to its separate privilege, not false membership.
- Learner: Everyone visibility is not enrollment or catalog-administration permission.
- Seeded default: preserve fixed Everyone and All catalog managers behavior; no
  mutation merely to test access. Empty restricted profiles do not prove creator-only access.

CAP does not directly grant roles. The conditional [security provisioning](security-provisioning.md)
workflow assesses supplied effective-access evidence and delegates approved missing
assignments to Common Bulk User Role Provisioning. If evidence or the assignable
role is unqualified, provide an administrator handoff. Do not assign a duty directly
by assumption. CAP-only does not require this contributor-security stage.
Actual persona checks require authorized identities/content and a declared route;
this assessment helper is not a browser or direct-HTTP fallback.
