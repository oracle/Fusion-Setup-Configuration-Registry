# CAP contributor security provisioning

## Requirement and ownership

The packaged CAP acceptance test 6 requests approved CAP creation and assignment
of required duties to contributors who do not already have them. CAP-only is a
separate option. Existing-access assessment is conditional on the security option,
not a prerequisite of root-only creation or ordinary proposals.

CAP owns Learning intent, scoped-duty selection, supplied evidence assessment,
missing-assignment planning and additive private-source preparation. Delegate
provisioning to [Common Bulk User Role Provisioning](../../../../../common/security-console/bulk-user-role-provisioning/SKILL.md).
That skill owns source validation, immutable ZIP staging, supported exact
identifier resolution, core Data Loader approval/import/status, and the LDAP
handoff to [User Security Common](../../../../../common/security-console/user-security-common/SKILL.md).
No Common/core code is copied or changed. This is a conditional orchestration
handoff; the generated CAP manifest retains its empty unconditional dependencies
and learningCatalogProfiles REST import identity.

## Three separate permissions

| Subject | Requirement | Boundary |
|---|---|---|
| Acting CAP administrator | WLF_MANAGE_CATALOG_ADMINISTRATION_PROFILE_PRIV plus operation-specific person-selection and loader/REST access | Assess through existing security-prerequisites.md; never automatically elevate the acting account |
| Scoped contributor | ORA_WLF_LEARNING_CATALOG_MANAGEMENT_DUTY through a qualified existing assignable job/data role; applicable Learning capabilities; effective CAP membership | Membership does not grant the duty, and duty inheritance is not an observed functional action |
| Explicit unrestricted administrator | ORA_WLF_LEARNING_CATALOG_ALL_ITEMS_MANAGEMENT_DUTY through an approved assignable role | Requires explicit override intent; never fan out default-profile membership into tenant-wide role assignments |

The inspected Learning jazn-data.xml includes the scoped and All Items duties
under seeded Learning Specialist. Do not use that broad seeded job as a default
fix for scoped contributor access. Reject a proposed scoped role whose complete
inheritance also includes the All Items duty. Existing broad access is a design
review blocker, not a removal request or proof of CAP isolation.

Source privilege definition: hcmLearn/src/META-INF/jazn-data.xml, CAP privilege at
20206 and contributor duty grants at 22375 in the reviewed ADE snapshot. Redwood
CAP list/details require the CAP setup page permission; contributor lookup uses
PublicPerson scope. DigitalLearningSecurityUtil.isSelfPacedLearningItemUpdatable
checks UI management permissions plus effective CAP membership, while its non-UI
branch uses a separate REST permission. Service-account REST success cannot
certify a contributor's Redwood access. Source facts are not deployed role mapping.

## Selected workflow

1. Enter the project router and existing CAP proposal/configuration workflow.
   Preserve omitted-create Everyone visibility, existing approvals and generated
   parent readback. Retain private nominations until their existing resolver stage.
2. Choose cap_only or cap_and_security. Continue CAP root/contributor operations
   under their existing contracts and approvals. Security checks do not become
   new gates on root-only creation. Never silently downgrade the combined choice.
3. Resolve nominated accounts privately through a declared, supported security
   workflow or qualified administrator evidence. A workersLov match is not proof
   of an active user account or an exact UserRole PersonNumber mapping.
4. Use cap_security_plan.assess for the local security_assess branch. Unknown,
   incomplete, stale or inaccessible evidence is not absent access. Require
   complete effective inheritance and the applicable Learning capabilities.
5. If there are blockers, give a sanitized account-specific next action. A
   partially known account set cannot produce an executable subset handoff.
   Explicitly revise scope if the user chooses to defer affected accounts.
6. If all required access exists, skip HDL. Otherwise select security_handoff and
   cap_security_handoff.prepare. Validate current target User/UserRole metadata,
   exact private identity binding and approved scoped role composition. Prepare
   only missing additive assignments in private transient storage.
7. Before selecting Common, call validate_retained with the current request and
   selected project. It reassesses freshness, compares request/role/account/target/
   revision and immutable bytes, and checks the compiled route and Common contract.
   Pass its private inputs to Common. The helper never invokes an import.
8. Common must independently check project/target, Run Book where applicable,
   source validity, privileges, any converted artifact validation, and its exact
   immutable import approval through core.data-loader. CAP business agreement or
   CAP-load approval cannot authorize the separate security artifact. Follow the
   owning workflow's approval sequence without duplicating a core approval.
9. Follow Common's explicit-request status behavior using its saved Request ID;
   do not apply CAP-load automatic polling to the security workflow. After a
   successful load with no failed objects, follow Common's separately approved
   Send Pending LDAP Requests then Retrieve Latest LDAP Changes sequence.
10. Use security_complete and cap_security_completion.completion to report
    configuration, membership, provisioning and functional-access stages separately.
    Reuse actual authorized persona observations under security-access.md.
    If there is no declared verification route/identity/content, keep access pending.

The Common source-validation contract excludes role-membership and user-existence
preflight. CAP's qualified evidence assessment occurs upstream and does not change
Common's behavior. core.diagnostics.role-access-check remains a contract stub;
these helpers do not supply an automated verifier or a new live security endpoint.
If account/inheritance evidence cannot be obtained through a supported workflow,
record the workflow gap and administrator next action. Do not guess an endpoint,
login, browser route, role, or approval authority.

## Security request contract

cap_security_plan.assess(request, now=None) and its --request-stdin CLI are offline.
Use only synthetic values in reusable examples/tests and pseudonymous references
in actual sanitized request/plan records. All fields are strict; unknown fields
are rejected. The helpers do not independently execute or authenticate evidence.

| Input | Required content |
|---|---|
| choice | cap_only or cap_and_security |
| target | name and confirmed HTTPS host; no credentials, custom port, path or query |
| proposal_id, revision | Current proposal ID and positive integer revision |
| scope_refs | Unique proposal row references, 1..100; all rows when embedded in cap_proposal.response |
| accounts | 0..100 explicit unique account aliases; nonempty for cap_and_security; combine scopes for the same actual account first |
| max_age_seconds | Optional 1..3600, default 3600; applies to security/account/role/HDL evidence |

Each account has account_ref, scope_refs, access (scoped/all_items), identity,
security, role, and optional required_capabilities and override_requested. Scopes
must belong to the proposal. all_items requires override_requested=true.
Required Learning capability codes must come from the qualified design; do not
invent them or infer all course/offering capabilities from a self-paced test.

Every evidence object includes target, source_ref and timezone-aware observed_at.
Account evidence also binds account_ref. Missing evidence can be null; it remains
unknown. Future/expired evidence cannot establish a missing or existing grant.

| Evidence | Additional fields |
|---|---|
| identity | identity_verified, status=resolved_active, identity_sha256 |
| security | identity_verified, identity_sha256 matching identity, complete, effective_duties, effective_capabilities, effective_role_codes |
| role | role_code, role_type=job/data, assignable, approved, approval_ref, scope, inheritance_complete, duties, capabilities |

identity_sha256 is cap_security_handoff.identity_digest(username, person_number)
using the private exact account mapping. It binds supplied evidence to that mapping;
it is not identity proof by itself. Role codes are case-sensitive, and duty codes
must not be used as directly assignable roles. Candidate roles already present
in effective_role_codes with contradictory access evidence require reconciliation.

Plan output retains target, proposal/revision, scope references, request_sha256,
assessed_at, account decisions, assignments, counts and blockers. Outcomes are
not_requested, no_assignments_required, ready_for_handoff or blocked. Every output
has write_eligible=false. cap_proposal.response accepts optional security_request
and now parameters; legacy callers/output remain compatible, and supplied
security evidence must match the current proposal revision and all row scopes.

## Private handoff contract

cap_security_handoff.source(request, identities, contract, now=None) produces
transient DAT bytes. prepare additionally requires project_id and private_output.
No artifact is created when assessment is blocked or no assignments are needed.

Each private identity includes target, account_ref, source_ref, observed_at,
identity_verified, status=resolved_active, username and person_number. Require
exact active account resolution and match its digest to assessed identity. Only
missing-account mappings are accepted. Duplicate usernames/person numbers across
aliases must be reconciled first. Preserve textual person-number leading zeros.

The HDL contract evidence includes target, source_ref, observed_at, verified,
user_header=[PersonNumber], role_header=[PersonNumber,RoleCommonName,AddRemoveRole],
file_name=User.dat, operation=MERGE and assignment_action=ADD. No alternate keys,
account creation/activation/suspension fields, deletions or removals are enabled.
This narrow shape follows Oracle's current
[User-update request examples](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/examples-of-loading-user-update-requests.html);
the target's current metadata must corroborate it before preparation.

prepare checks the compiled conditional branch and creates User.dat plus a private
cap-security-handoff.json envelope in an existing owner-only directory outside
the repository/project. Files are owner-only, created exclusively, and bounded.
Reject symlink/unsafe paths and overwrite conflicts. If envelope persistence fails,
remove only this attempt's new DAT; never delete an earlier handoff. Common owns
any subsequent ZIP staging and user validation of conversion.

The private envelope carries plan/evidence/identity mapping, source checksum,
Common manifest digest and unapproved Common inputs. Its sanitized receipt omits
identities and paths, retaining target, proposal/revision, checksums and counts.
validate_retained returns private Common inputs; do not print them in a business
response or persist them in project records. It is not an approval or submission
API. A changed Common contract, request, artifact or expired evidence requires
reassessment and a new handoff; never alter an approved artifact in place.

## Completion and resumption contract

cap_security_completion.completion takes security_request, its original
security_plan, handoff_receipt, configuration, membership_required,
expected_membership_account_refs, membership, provisioning, required_case_ids
and persona_cases. Freeze the required persona matrix from the qualified test
plan before execution; do not shrink it to observed successes. Required cases
include each assessed contributor/scope's view_content and manage_content actions.
Additional noncontributor/override/learner cases retain their explicit policies.

Configuration and membership reports include target, source_ref, observed_at,
request_sha256, status (verified/pending/failed/unverified), scope_refs and
account_refs. Verified reports must cover every requested scope; membership must
also cover the declared scoped-contributor account aliases. Explicit unrestricted
administrators are verified as override_admin without inventing CAP membership.
Configuration has no account refs.
For CAP-only, contributor membership can be requested independently of security.
These reports must project actual existing workflow verification, never newly
authored success flags. Their wrapper does not replace original evidence.

Provisioning evidence includes target, source_ref, observed_at, request_sha256,
source_sha256, status (pending/verified/failed/overridden), saved request_id,
load_status (pending/succeeded/failed), failed_objects and ldap_jobs. Each job
has the declared name, saved request_id and pending/succeeded/failed status.
Require successful load, zero failed objects and both successful jobs for verified
provisioning. Match the prepared receipt's target, proposal, revision, request
digest, assignment count and exact source checksum. No import evidence is accepted
when no assignments were required.

Persona cases use cap_access_assessment.assess_suite and actual signed-in
identities. Role/membership/UI hints cannot pass. All requested contributor scopes
must be covered; an implementer-only case or omitted case keeps access pending.
Use pseudonymous IDs and source references, not raw security responses or URLs.

The original security decision is revalidated at its original assessment time
and bound unchanged; later status checks require fresh stage/persona observations.
Do not reclassify a completed import from stale pre-import snapshots or create a
new Request ID. A later observed contradiction requires investigation, not replay.
Manually overridden provisioning remains incomplete. Configuration success is
retained if security fails; there is no cross-stage rollback or automatic retry.

## Failure, persistence and acceptance

| Failure | Behavior and next action |
|---|---|
| input_validation | Resolve malformed intent, identities, references or source fields before preparing anything |
| catalog_mismatch | Qualify role inheritance and current UserRole metadata; no guessed mapping or schema fallback |
| auth/authz | Use the owning workflow's diagnostics; denial is not absence; no automatic elevation |
| transport/environment | Stop at the selected shared route; no alternate client or permission probe |
| artifact_persistence | Report no saved handoff on failed private save; preserve pre-existing artifacts |
| approval_blocker | Changed source/target/request or missing approval stops import; prepare and approve the exact corrected artifact |
| process_timeout/process_failed | Preserve successful CAP stages and saved load/job IDs; follow Common/core's status/diagnostic path, no automatic retry |

Persist only sanitized summaries/receipts, pseudonymous references, source hashes,
external IDs and redacted diagnostics under the selected CAP project artifact
path, plus existing run/registry/token-usage records. Never persist usernames,
person numbers, account-to-role mappings, DAT/ZIP sources, raw role responses,
credentials or the private envelope in tracked files or project storage.

Live acceptance remains target-specific: qualified account/role metadata, selected
project/Run Book, exact import and LDAP approvals, isolated test content and actual
persona identities are required. Offline tests certify decisions and boundaries,
not Fusion authorization, live provisioning, LDAP propagation or Redwood access.
