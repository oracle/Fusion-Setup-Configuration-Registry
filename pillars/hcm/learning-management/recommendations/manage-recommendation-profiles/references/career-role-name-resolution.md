# Specific Career Role name resolution

At REC-LOOKUPS, creation of a `specific` profile in `Career role recommendations`
selects `recommendation_career_roles.prepare_and_capture_resources(project, unit,
scope)`. Preserve the original `Specific resource` / `Career Roles` selection and
name. Do not ask the customer for an internal ID when this route can resolve it.
This entry is separate from Learning Item title federation and automatic
career-role objectives; it does not change their owners or payloads.

## Route and prerequisites

Use the existing project, active Run Book binding, configured environment and
current authenticated administrator. Complete REC-DEPENDENCIES, recommendation
creation privilege and profile-consumer availability checks first. Access to a
model-profile LOV is identity-read evidence, not authority to create a
recommendation profile or proof of recipient access. Core Data Loader still owns
current registration, immutable preview, approval and submission.

The adapter uses the existing Recommendations `CoreReads` transport and its
configured-target/current-user checks through
`core/fusion-api/rest-api-client/scripts/fusion_rest_client.py`. No independent
HTTP client, credentials or token cache is introduced. Collection and Describe
GETs use REST-Framework-Version 9 and no-cache headers. No create, load, ESS or
cleanup request is selected by this reader.

1. GET `/hcmRestApi/resources/11.13.18.05/profilesLov/describe`. Require collection
   GET, `ProfileId`, `ProfileCode`, `Description`, queryable `ProfileId`, and
   `findByWord` parameters `SearchTerms`, `FilterAttributes`, `ProfileTypeId`,
   `ProfileUsageCode`. Missing metadata is a classified blocker, not an alternate
   endpoint search.
2. Read that collection with structured Core parameters:
   `finder=findByWord;FilterAttributes=Description,ProfileTypeId=2,ProfileUsageCode=M,SearchTerms=<name>`
   and `fields=ProfileId,ProfileCode,Description`, `onlyData=true`, `limit=100`.
   The adapter validates literals before composing the finder. Names are at most
   250 characters; controls, apostrophe, backslash and finder delimiters `; , =`
   require a separately qualified escaping/exact-reference path. Do not strip,
   reinterpret or silently truncate the requested name.
3. Follow at most two contiguous pages and 200 candidates within one 20-second
   budget for the whole capture, including initial identity, Describe and exact
   reads. Require integer counts/offsets, terminal `hasMore=false`, unique
   positive lossless ProfileIds and unique profile codes. A partial, denied,
   malformed or late read cannot prove uniqueness or absence.
4. One exact displayed name can select automatically. Multiple exact names or
   nonexact suggestions require the customer's explicit ID selection from the
   retained review with its exact `reviewedFingerprint`. Display name and profile
   code together. A zero result triggers one bounded diagnostic lookup using the same Core
   reader and deadline: `q=Description='<exact requested name>'`, without a
   finder. Require current queryable Description metadata; include SetId only
   when exposed by target Describe. Validate complete pagination and exact
   names. These broad rows carry no inferred type, active status or Career Role
   qualification and can never be mapped or chosen. If an exact profile exists,
   return the `career_role_scope_excluded` blocker with its diagnostic identity
   and observed set; retain the original request rather than ask for a renamed
   role. Missing/denied/incomplete diagnostics are blockers. If no exact broad
   row is observed, retain the normal refine-name question without claiming
   global absence.
5. Independently reread current Describe and the same scoped finder with
   `q=ProfileId=<selected ID>`. Require exactly one row with the same ID, profile
   code and displayed name. Do not use an unscoped primary-key lookup to admit a
   different profile type. Disappearance or drift requires rediscovery.

The underlying public profile LOV filters active model profiles. Its model
finder scope (`ProfileTypeId=2`, `ProfileUsageCode=M`) matches the inspected
Career Role consumer's Job model scope. `status=A` in the normalized candidate
records this source-qualified active-model predicate; it is not a fabricated
returned field. The public LOV need not expose its hidden status/type/usage
attributes. If they are returned, they must corroborate the scoped predicates.
Target metadata/read support is checked on every capture; indexed source is not
proof of target implementation parity or recipient security parity.

## Host result and continuation

`scope` contains exactly `environment`, HTTPS `host`, `principal`, `runbook_ref`.
`unit` is the unchanged local intake unit. Its mapping fingerprint and selection
index bind every review and exact identity. `capture_resources(unit, scope,
reads)` is the injectable adapter for the selected Core reader, not permission
to use arbitrary transports as authenticated evidence.

Results contain `status`, `resources`, `resourceScope`, indexed `reviews`,
`questions`, `blockers` and `liveReady=false`. Only `status=resolved_locally`
releases a complete ordered `resources` list; any question or blocker suppresses
all mapped resources. Retain the same-process reviews for choice continuation.
For an answer, call `capture_resources` again with
`reviews={index: retained_review}` and
`choices={index: {'selected_id': displayed_id,
'reviewed_fingerprint': displayed_fingerprint}}`, using the same Core reader.
An unanswered choice is never an approval.

Map the returned `resources` and `resourceScope` into that unit's reference
evidence, then use ordinary mapping/preparation. Each row is
`{'input': original_selection, 'discovery': sealed_proof}`. The mapper verifies
that proof and maps the selected **JobProfileId** to
`{'objectCategory': 'CAREER_ROLES', 'objectId': profile_id}`. It never substitutes
Worker JobId, Growth guide IDs or careerRoleId/careerRoleType.

The seal retains original input, unit fingerprint, index, target, principal,
Run Book, metadata fingerprint, exact identity and observation times. Mapping,
proposal construction and validation check it. Expiry is five minutes from the
oldest required observation. Changed inputs, scope, metadata, identity, expiry
or process restart require rediscovery. Do not persist this seal as an execution
grant; archive safe identity/status/hash diagnostics only. Existing explicitly
qualified ID mappings remain compatible and gain no new authenticity claim.

Active Job model identity is the bounded resource qualification established by
this route. Consumer enablement, current lookup/template metadata, other
references and ordinary creation gates still apply before Core preview. Recipient
access, existing career interests/engagement, processing and delivered outcomes
remain independently qualified business results. Do not require a fabricated
per-recipient snapshot merely to resolve the role's name, or claim delivery
from a prepared/saved profile.

## Contract provenance

On 22 November 2026, the current rolling Oracle HCM REST guide (index last
updated October 2026) documents
[profilesLov and its finder/query fields](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-profileslov-get.html).
The versioned 26D topic URL was unavailable; the current rolling API topic is
used. Its API resource version `11.13.18.05` does not identify a tenant release.
The documented function privilege is
[Use REST Service - Model Profiles List of Values](https://docs.oracle.com/en/cloud/saas/hcmsecurityguide/index.html)
(`HRT_REST_SERVICE_ACCESS_MODEL_PROFILES_LOV_PRIV`); it does not replace
Recommendations creation authorization.

Read-only Code Search inspection used series
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, index updated 21 November 2026; resolved
label and target deployment correspondence were not exposed. Paths relative to
`fusionapps/hcm/components/`:

- `hcmCoreSetup/profiles/restModel/adfmsrc/oracle/apps/hcm/profiles/restModel/lov/applicationModule/rest/r13/ProfileAM_ProfileVOResources.xml`,
  lines 9–24: public read-only `profilesLov` binding to `ProfileVO`.
- `hcmCoreSetup/profiles/restModel/src/oracle/apps/hcm/profiles/restModel/lov/view/ProfileVO.xml`,
  lines 9–38: `HRT_PROFILES_VL`, ProfileId/code/description and active model
  predicate; lines 401–446 and 615–662: name finder with type and usage scope.
- `hcmLearn/wlf/common/model/src/oracle/apps/hcm/wlf/common/model/genai/summary/job/view/CareerRoleDetailsVO.xml`,
  lines 23–34: same profile identity, `PROFILE_TYPE_ID=2`, `PROFILE_USAGE_CODE='M'`.

These establish the local read/mapping design. They do not certify a live
FaaS4 lookup, deployed correction, profile creation or recipient delivery.


## Reference-data set filtering and empty results

The indexed `ProfileVOImpl.java`, lines 205–225, adds a predicate to
`findByWord` for Job/Position/Organization model types when both
`ORA_PER_FILTERING_OF_HCM_SETS_BY_USER_SET_MAPPING_ENABLED` and
`ORA_HRA_ENABLE_TALENT_MANAGEMENT_SET_MAPPING` evaluate to Y:
`SET_ID = 0 OR SET_ID IN (<caller supplied allowed sets>)`. A null profile
SetId fails that predicate even when allowed sets are supplied. An omitted
SetId finder parameter also prevents non-common sets from matching under that
predicate. The unrestricted exact Description lookup does not invoke this
finder predicate. Therefore broad existence does not establish Career Role
selectability.

A diagnostic null set is an observed fact, not proof of current effective
profile-option values, profile type, recipient access or deployed source
parity. Report set filtering as a supported explanation when separately
corroborated; do not automatically supply the row's own SetId as an allowed
set, relax Job model scope, disable options, assign a set or load the broad ID.
A non-common set requires a separately qualified current-principal allowed-set
contract before adding caller context. Route profile/set correction to its
owner; this reader performs GETs only.
