# Resource Set filtering: suppliers, classrooms and instructors

Use `scripts/learning_resource_sets.py` for shared profile assessment and accessible Set discovery. This is GET-only and reuses Core authentication and transport.

## Required no-access workflow for all three resources

At the Set-filtering checkpoint for Training Suppliers, Classrooms and
Instructors, read accessible Sets as soon as both effective profiles are
verified enabled. This prerequisite lookup is allowed before template delivery;
it prevents asking for business input or validating an upload that cannot pass.
Use `require_accessible_sets` on the complete unfiltered result. A failed,
partial or search-only response is not proof that the user has no accessible
Sets and must not trigger a suggestion to disable filtering.

If no accessible Sets are returned, block creation/loader handoff and present
the returned `prompt` and `setAccessRecovery`. Retain existing inputs,
explicit contact selections and the original Set choice. Do not upload, silently
omit Set, or default COMMON. The recovery object is a handoff, never approval.

1. Ask whether the user wants assignment to an existing Set. Check the **acting
   administrator's** `FUN_MANAGE_DATA_ACCESS_FOR_USERS_PRIV` through the
   [Set access administrator handoff](../reference-data-set-access/README.md).
   Keep target-user HCM role membership separate from this grant privilege.
   Preserve one explicitly selected Set for the security owner. Learning has no
   declared Set-grant execution route; administrator privilege alone does not
   authorize a direct REST write. Verify the completed assignment through the
   target user's `hcmSetsLOV` before resuming resource setup.
2. If the grant privilege is verified missing, ask: **"You cannot assign Set
   access. Would you like to turn off Learning resource Set filtering?"**
   Offer administrator-assisted Set assignment as an alternative. Missing or
   stale privilege evidence means **unverified**, not denied; route the privilege
   check before promising an executable action. Re-evaluate
   `require_accessible_sets` with the owning provider's fresh actor/target-bound
   privilege evidence to select the correct branch, never caller assertions.
3. If the user chooses to disable filtering, route to
   [Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md).
   Independently verify `FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV`. Without it,
   ask a profile administrator to perform the reviewed change; unknown
   privileges require verification. Preserve the blocked request while waiting.
4. "Deactivate the Set" means **disable Learning resource Set filtering**,
   never delete/deactivate a Set or revoke mappings. Default the proposed change
   to `ORA_WLF_LEARN_FILTER_BY_SET_MAPPING=N` only. Review supported level,
   current/effective values, user/product overrides and the impact of that scope;
   do not infer or change Site scope automatically. Leave the shared HCM
   filtering profile unchanged. Present the exact profile/value, scope and
   affected behavior, then obtain profile-change approval.
5. After either remedy, refresh the target user's session and effective-profile,
   accessible-Set and security checks. Assignment resumes with the selected Set.
   Verified disabled resource filtering omits Set from the active creation
   request/source while retaining it in historical intake evidence. Use the
   coordinator's request-update path to regenerate template/source and preview.
   Never reuse a load approval from before remediation. Failed or declined
   remediation keeps the request blocked without repeated prompts or write retries.

`admin_privilege_status` recognizes only fresh actor-bound audit findings or
verified delivered-role evidence. Documented delivered roles are
[IT Security Manager](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oacsm/IT_Security_Manager_job_roles.html)
for Manage Data Access for Users and
[Application Administrator](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oacsm/Application_Administrator_job_roles.html)
for Manage All Application Profile Values (26D checked 2026-11-10). Learning
Specialist or target-user HCM Reference Data Administrator alone establishes
neither administrative privilege. Custom roles require current privilege evidence.

## Applicability

Read effective values, not just Site configuration. Learning resource filtering is enabled only when both `ORA_WLF_LEARN_FILTER_BY_SET_MAPPING` and the applicable HCM profile are Y. When Learning filtering is enabled, check `ORA_PER_ENABLE_FILTERING_OF_HCM_SETS_BY_USER_SET_MAPPING` first; when its exact definition returns 404, use `ORA_PER_FILTERING_OF_HCM_SETS_BY_USER_SET_MAPPING_ENABLED`.

For these opt-in Set profiles, a successful HTTP 200 exact-profile lookup with
complete pagination and either no rows or one matching row whose
`ProfileOptionValue` is explicitly null/blank means unset: use N for this
workflow and disclose that default. Preserve the original response and record
the observed value and basis in `effectiveValues`; do not rewrite evidence to
claim Fusion returned N. A verified Learning N (including this unset default)
settles the combined decision without an HCM lookup. Continue other required
checks; this never grants Set access or authorizes a load.

Authentication/authorization failures, timeouts, server errors, non-JSON bodies,
missing value fields, ambiguous/mismatched rows, incomplete pagination and
unsupported values remain unverified with a specific diagnostic. Server health
alone does not establish a profile value. Count and offset are optional in a
complete response to the fixed offset-zero finder; if present they must agree
with its rows. `hasMore=false` remains required. This default applies only to
the named Set-filtering profiles, not arbitrary Fusion profiles.

| HCM effective value | Learning effective value | Learning resource behavior |
|---|---|---|
| Y | Y | Require an accessible selected Set for creation; verify and preserve the existing Set for updates |
| N | Y | Omit resource Set intake and creation fields |
| Y | N | Omit resource Set intake and creation fields; independent HCM lookups can still be filtered |
| N | N | Omit resource Set intake and creation fields |

The existing exact Learning-profile-definition HTTP 404 compatibility rule remains: disclose that this workflow treats it as disabled. Missing HCM definitions, other 404s and failed/unknown values do not qualify. Always preserve ownership during updates, including when filtering is disabled. Never offer Set reassignment.

Bind `learning_resource_sets.evidence` to the verified principal, target, scope and observation time and include it in the normal hashed `set_filtering` observation. `foundation_assessment` recomputes decisions from the provider responses. Keep discovery separate from row readiness: enabled discovery does not prove a Set has been selected or a loader mapping exists. Required Set fields without verified mapping remain blocked. Instructor configuration now verifies the live registered root `setId` mapping and lists accessible Sets; pass the result to `build_proposal(configuration=...)`. Instructor intake, capture and readback preserve the selected Set. Classroom continuation lists choices until request.classroom.setId is explicitly selected, verifies the loader mapping, and resumes through the existing template and approval gates. Direct classroom preparation also verifies captured ownership access.

## Consuming skills

When the user explicitly requests user-to-Set access administration, hand off
to the [Set access administrator handoff](../reference-data-set-access/README.md).
The security owner must select an existing approved administration workflow;
Learning does not execute the grant. Resume resource preparation
only after the selected Set appears for the verified resource-creation user.
An empty lookup alone never authorizes a grant or a role-provisioning change.

Event resource resolution continues to use accessible server results, canonical resource numbers, date eligibility and schedule availability checks. Enabling filtering is not a separate reason to reject a visible resource. Preserve server-side security; do not add an unfiltered fallback, substitute a resource or assign access automatically. A resource hidden by the current account remains a configuration/access blocker.

## List choices and resolve access

During the initial verified-enabled filtering checkpoint, call `list_sets` through the declared Core GET provider, after identity/access checks and before template/proposal preparation. Use the advertised `findByWord` finder with no search arguments for listing; use `FilterAttributes=SetCode SetName,SearchTerms=<nonblank user text>` for later searches. Complete bounded pagination before claiming complete choices. Require a user choice; never select COMMON or the first row automatically.

An empty HTTP 200 means no accessible match for this account/query, not that the tenant has no Sets. Retain it as an access/configuration blocker when a row needs a Set. Do not ask repeatedly for the same search, disable filtering or grant access automatically. An inactive or missing user-to-Set assignment is a hypothesis until directly verified. The inspected HCM lookup requires the current user's mapping under `ORA_PER_HCM_REFERENCE_DATA_ADMINISTRATOR_DISCRETIONARY` with `ACTIVE_FLAG=Y`; source/deployment correspondence must be recorded when relying on that implementation.

The read-only CLI can assess and list after the active workflow reaches its declared reference-read step:

```text
python scripts/learning_resource_sets.py --properties <enrolled-properties> --environment <selected-environment> --target <verified-origin> --output <private-diagnostic.json> --list-sets
```

For updates, use the server-read baseline Set ID, verify it against accessible choices, and preserve it. A missing baseline Set ID or inaccessible Set blocks update preparation without replacing ownership. No resource create, update, access grant or configuration write is authorized by this assessment.
