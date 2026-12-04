# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_pjc_supplier_date_context | After shape validation; refresh before a mutation and independently after it | PJC_DEFAULT_EI_DATE; ApplicationId 10036; SITE / SITE; supplied choice if any | Through core.fusion-api.apps-common.profile-options and its shared REST client, GET in order: /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DEFAULT_EI_DATE; /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DEFAULT_EI_DATE/child/profileOptionLevels; /fscmRestApi/resources/11.13.18.05/standardLookups/PJC_EI_DATE_DEFAULT/child/lookupCodes; /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DEFAULT_EI_DATE/child/siteProfileOptionValues; for a mutation also GET /fscmRestApi/resources/11.13.18.05/profileOptions/describe | Parent identity, activation dates and SqlValidation; LevelName, EnabledFlag, UpdateableFlag; LookupCode, Meaning, EnabledFlag and active dates; Site LevelValue, raw ProfileOptionValue and item links; Site create/update methods and field metadata | Exact parent/application and fixed choice lookup. Complete all pages before deciding absence/uniqueness. Zero or one Site row is valid observation; keep row presence distinct from null/blank value. Reject multiple Site rows or non-SITE key. Compare target choice map with the expected four codes. Record eligibility and metadata discrepancies for View; a mutation requires an active parent, SITE Y/Y, exact selected mapping and effective enabled selected choice. Reject returned links outside the configured HTTPS origin/effective port or exact resource identity; percent-encoded or alternate paths cannot broaden scope | Verified identity; profile/level eligibility; complete four-code map and diagnostics; Site count, raw current value and canonical item identity; selected code; native method/field contract; baseline fingerprint | Missing parent, unreadable context or duplicates hold the request. Missing Site permits View or the separately gated creation branch only. Never equate read failure with absence or default evidence |
| resolve_pjc_supplier_date_write_access | Changed Set or Create preflight, including preview; refresh for execution | Actual configured OAuth subject; FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV | Through existing Core authentication and the standard shared REST client, GET /hcmRestApi/resources/11.13.18.05/userAccounts with exact Username query, then GET /hcmRestApi/resources/11.13.18.05/userAccounts/{returned GUID}/child/userAccountRoles; see Write Access Evidence | Account GUID, Username and SuspendedFlag; role RoleCode; public Oracle seeded-role hierarchy | Same authenticated subject, exactly one non-suspended own account, complete role pages, exact supported seeded role plus documented inheritance or authoritative current effective-privilege evidence; no privilege inference from profile reads | Current access status and sanitized evidence kind/time/release; keep subject, GUID and raw role rows protected outside project | Hold access on denial, absent/duplicate/suspended identity, incomplete pages, unsupported custom-role mapping or contradictory evidence. Report exact missing evidence only after attempting this declared resolver; never grant roles or test access with a write |

## Write Access Evidence

Run resolve_pjc_supplier_date_write_access after context identifies a changed Set
or Create, including while preparing its preview. These are declared read-only
preflight calls through core.auth.fusion-oauth-authentication and
core.fusion-api.rest-api-client; profile submission remains owned by the
profile-options capability. Do not stop at a generic demand for proof when these
reads can resolve it.

1. Obtain the token only through the configured shared authentication helper.
   Keep it in process memory. Use its subject to identify the account, not to
   infer a privilege. Do not parse the cache, print claims/tokens or put a token
   in a shell argument. If the helper's token has no usable subject, report
   that identity limitation instead of guessing from prior runs or usernames.
2. GET /hcmRestApi/resources/11.13.18.05/userAccounts with an exact safely
   encoded q=Username='<subject>', fields=GUID,Username,SuspendedFlag and complete
   pagination. Require exactly one case-exact account for that subject and
   SuspendedFlag=false. A duplicate, missing or suspended account holds access.
3. From the returned GUID or validated child link, GET
   /hcmRestApi/resources/11.13.18.05/userAccounts/{GUID}/child/userAccountRoles
   with fields=RoleCode. Complete pages using supported offset/limit until
   hasMore=false. Use the returned key; never invent a hash or inspect another
   account. Validate any used link against the configured HTTPS origin and exact
   own-account resource. A failed/partial read never establishes a grant.
4. Accept a current assignment of ORA_FND_APPLICATION_ADMINISTRATOR_JOB with its
   documented Manage All Application Profile Values privilege, or
   ORA_ASM_APPLICATION_IMPLEMENTATION_CONSULTANT_JOB with the documented inherited
   Application Administrator role. Match exact seeded role codes, not a display
   label or a username containing ADMIN. This establishes preflight through
   current assignments and Oracle's standard seeded hierarchy; disclose that
   evidence kind and reference release, not full tenant privilege introspection.
   Do not request assignment of a broad role merely to pass this check.
5. Current authoritative effective-privilege evidence for the same principal,
   target and required privilege is also acceptable. A custom role without its
   verified privilege mapping, known contradictory tenant evidence, missing
   seeded assignment, identity ambiguity or denied identity API requires the
   specific missing evidence. Never treat HTTP 200 on a profile/describe read
   or a historical successful PATCH as a current privilege grant. A native 403
   overrides preflight; stop without retrying or changing permissions.
6. Recheck this evidence for the same principal/target before execution. Keep
   GUIDs, subject claims and raw role payloads private outside the project.
   Persist only sanitized access status, evidence kind, checked time and public
   reference/release; bind protected identity evidence to the current preview.
   Preview can return the exact unresolved access item without a mutation.

Public contracts: [Get user accounts](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-useraccounts-get.html),
[Get role assignments](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-useraccounts-guid-child-useraccountroles-get.html),
[Application Administrator privileges, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oacsm/Application_Administrator_job_roles.html),
[Implementation Consultant hierarchy, 26B reference](https://docs.oracle.com/en/cloud/saas/applications-common/26b/oacsm/Application_Implementation_Consultant_job_roles.html),
and [current seeded Consultant role code and scope](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/who-uses-the-functional-setup-manager.html).
The older hierarchy reference is explicit because the later Consultant pages
may be unavailable through the documentation client. Record that limitation;
do not present it as same-release tenant introspection.

## Lookup Execution Rules

The observed parent SqlValidation selects Meaning and LookupCode from
FND_LOOKUPS for this lookup type without explicit EnabledFlag or active-date
predicates. The task's enabled/effective check is a conservative eligibility
guard. Do not represent it as proven native UI validation; the framework may
apply additional behavior that requires separate verification. All four
current target choices are enabled and effective.

| Situation | What Happens |
|---|---|
| Read-only resolution | Use the shared capability/client; do not change category, scope, lookup, profile definition or privileges |
| Pagination | Follow only validated same-origin next links, or supported offset/limit, until hasMore=false; partial results never establish zero rows |
| Reference multiplicity | Require exactly one SITE capability row and exactly one row per expected LookupCode before constructing a map. Reject duplicate code rows even if identical, duplicate level identities and duplicate target meanings; never deduplicate or select a favorable row |
| Task-specific level fields | Use child/profileOptionLevels LevelName, EnabledFlag and UpdateableFlag for this target. Missing flattened flags on the parent neither fail nor satisfy capability validation |
| Desired choice | Exact uppercase code or unique exact target meaning; explicit shipped-default intent maps to POTRNSDT; no approximate match |
| Create contract | Require Site collection POST, LevelValue writable inCreate/default SITE, and ProfileOptionValue writable. Audit fields marked mandatory but never writable remain server-owned |
| Update contract | Require exact existing-Site item PATCH and writable ProfileOptionValue; do not resend LevelValue or audit/parent fields |
| Readback | Independently GET the exact Site item, require one SITE value equal to desired code, and reread definition/levels for preservation. Ignore expected system audit timestamp changes |
| Effective value | Through the shared capability GET /fscmRestApi/resources/11.13.18.05/profileValues with finder=ProfileOptionNameFinder;ProfileOptionName=PJC_DEFAULT_EI_DATE. Complete pages and require one exact ProfileOptionName/ApplicationId match; use its validated returned item link, never generate its hash key. Zero rows means unavailable through this interface, not missing Site; multiple/wrong matches hold verification. Token refresh alone does not establish a fresh consumer session; do not change categories to make the read pass |
| Empty FSM export | No inference about Site existence, current value or product defaults |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCEID.READ_CONTEXT | step | 2 | reference_lookup | resolved->PJCEID.DEPENDENCIES;unresolved->PJCEID.ERROR | PJCEID.VALIDATE_REQUEST | stop | Execute resolve_pjc_supplier_date_context; preserve observed presence and eligibility separately |
