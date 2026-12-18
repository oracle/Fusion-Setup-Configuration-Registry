# Learning Resources foundation assessment

For Set applicability and choices across all three resource types, use the [shared two-profile Set contract](resource-set-filtering.md). This supersedes Learning-profile-only decisions below; the exact Learning-definition 404 exception remains.

Applicable behavior and dependencies are defined in the local operational contracts.
Assess the dependencies below before creation. Supported execution limits are
listed in [Capability boundaries](capability-boundaries.md).

## Customer-facing readiness summary

Before requesting business data, summarize only applicable findings that need
attention or establish an important prerequisite. Map internal outcomes as
follows:

| Internal outcome | Display state | Meaning |
|---|---|---|
| `satisfied` | Satisfied | Current attributable evidence meets the applicable requirement. |
| `change_proposed` or `blocked` | Change needed | A separately owned change or correction is required before dependent execution. |
| `unverified` or missing observation | Unverified | Evidence is unavailable, unreadable, incomplete or too old; it is not proof that setup is absent. |
| `not_applicable` | Not applicable | Current evidence proves the dependency does not apply to the selected rows. |

Show the dependency, state, business impact and one next action. Suppress
ordinary satisfied and not-applicable rows unless the user asks for the full
inventory. Never convert an empty response, denied read or unresolved provider
into `Change needed`.

## Runbook preflight

Before task artifact approval, assess applicable foundations for the selected
environment, user scope and resource rows. This is parent/runbook orchestration,
not a new API adapter or a fabricated Task Hook rule result. Load the referenced
provider SKILL.md and its required references before invoking it. Reuse its
declared read-only workflow; do not call an endpoint inferred from its name.

Record per dependency: applicability reason, provider, observed value/status,
sanitized evidence reference, target, observation time, affected row IDs,
missing information and next action. Distinguish satisfied, not applicable,
change proposed, blocked and unverified. Unknown is not disabled or satisfied,
except for the exact Set-profile HTTP 404 compatibility rule below.
No creation preview is ready while an applicable mandatory check is unverified.
An unavailable optional feature must not block unrelated rows.

| Foundation | Applicability and provider | Decision and evidence |
|---|---|---|
| Redwood resource enablement | All resources; core.fusion-api.apps-common.profile-options | Read ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED and its definition, scope and effective value. Compare with the source-verified enablement value; do not guess a literal or overwrite a correct setting. |
| Set filtering | Inspect current ORA_WLF_LEARN_FILTER_BY_SET_MAPPING through the same provider | If enabled, require an accessible user-selected resource Set and disclose immutability. If disabled or the exact profile definition GET returns HTTP 404, omit resource Set intake and payload. Never treat user deferral or other errors as disabled. Instructor creation requires the live root setId mapping and explicit accessible Set selection; the configuration adapter now supports that path. |
| Resource DFF | All resource types; core.fusion-api.apps-common.descriptive-flexfields | Discover WLF_RESOURCE_DFF, resourcesDFF, deployed global/context segments, label/API mapping, type, requiredness, default, sequence and value-set references. Suppress questions for absent segments; preserve supplied optional values. Required unmapped segments block. |
| Application value sets | Only applicable DFF segments that reference one; core.fusion-api.apps-common.value-sets | Validate type/length, validation mode, enabled/effective values, dependent parent and table filters where applicable. Show shared usages before proposing change. HCM people, locations and reference-data Sets are not application value sets. |
| Functional and data-role access | All resources; packaged `scripts/learning_resources_security.py` facade and local engines; HCM Security provider for separately approved remediation | Resolve the executing user exactly. Verified delivered Learning Specialist access follows the delivered resource-access path without extra job-role profile assignments; custom roles need current User and Role Access Audit proof for both WLF privileges and applicable role/profile scope. Independently verify every instructor and supplied contact. Compose both results; existing compliant access needs no reassignment. |
| Public Person security | Required for instructors; conditional for supplied classroom/supplier contacts or explicit owner; hcm.hcm-security.hcm-security-profile | Verify approved person visibility and needed assignment data. For optional inaccessible people, offer correction/removal. Never broaden to all people or expose inaccessible identities. This profile does not fix location or Set access. |
| Locations | Classrooms only; hcm.global-human-resources.locations.manage-locations | Reuse an accessible active/effective location with usable address. Missing reusable location creation is a separate approved proposal, followed by independent locationsLov readback. Ambiguity or denied access is not permission to create a replacement. |
| Lookups | Only a source-identified Learning Resources lookup; core.fusion-api.apps-common.lookups | No concrete lookup codes/values are mapped by this adapter. Record PM mapping gap; do not enumerate or modify unrelated lookups. Do not block basic creation solely for this unassigned mapping. |
| Booking search | Only requested classroom/instructor availability setup | Validate ORA_WLF_ORACLE_SEARCH_LEARNINGBOOKING_ENABLED and fa-hcm-learningbooking using an explicitly supported provider workflow. No ingestion ESS for basic creation or suppliers. No availability-ready claim without successful process and representative search. |
| Redwood extension | Explicit supported UI-extension requirement only | Existing baseline has no exact verified provider mapping. Record handoff gap; do not substitute a similarly named skill. Standard DFF exposure and Redwood enablement are not UI extensions. |

## Set-profile HTTP 404 compatibility rule

For suppliers, classrooms and instructors, consider Set filtering **disabled**
when the declared profile provider's exact definition GET for
`ORA_WLF_LEARN_FILTER_BY_SET_MAPPING` returns HTTP 404. Report the basis as
"Set-based filtering is not enabled for this workflow in this environment:
the ORA_WLF_LEARN_FILTER_BY_SET_MAPPING lookup returned HTTP 404, which this
skill treats as disabled. Set selection and resource Set fields will be skipped."
Show this notice immediately after discovery and retain it in the creation
proposal, including when all other checks pass. Do not silently skip Set intake;
do not
claim that a stored `N` value was read or modify the Fusion environment.
Do not ask for a resource Set, resolve resource Set access, or include resource
Set fields in the creation payload. Retain supplied inputs in the intake audit,
but disclose that a supplied resource Set will not be applied. This does not skip
HCM Location Set access, DFF, functional/security or approval checks.

Preserve the raw unresolved provider observation and attach one sanitized JSON
evidence file with `evidenceType: "profile_option_lookup"`,
`profileOptionCode: "ORA_WLF_LEARN_FILTER_BY_SET_MAPPING"`, `method: "GET"`,
`path: "/fscmRestApi/resources/11.13.18.05/profileOptions/ORA_WLF_LEARN_FILTER_BY_SET_MAPPING"`,
`httpStatus: 404`, and the actual `target`, `scope`, and `observedAt` matching
the observation. Use provider `core.fusion-api.apps-common.profile-options` and
the normal hashed `evidenceRefs`. Do not store tokens or full response bodies.
The foundation gate derives a satisfied discovery and emits
`setFilteringDecisions` with `enabled: false`, `omitResourceSet: true`, and the
404 basis for the affected rows without altering raw evidence.
The runbook must consume this decision before Set intake and payload assembly.

This definition-404 rule does not apply to a child-values endpoint, another
profile, a missing observation, 401/403, other HTTP errors, or a transport
failure. Those remain unresolved until the relevant provider check succeeds.
A complete successful effective-value lookup with no rows or an explicitly
null/blank value follows the separate unset-value default in the
[shared Set-filtering contract](resource-set-filtering.md#applicability).
Preserve its `learning_resource_set_assessment` evidence and default basis;
do not convert it into a definition-404 receipt or claim a stored N was read.
A verified combined HCM/Learning enabled decision continues through accessible Set selection; this
fallback never overrides it. Use fresh run/target/scope evidence as usual.

## Redwood profile verification

For `ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED`, use the existing Profile Options
provider and shared REST client. The requirements require current configuration validation,
not success from one particular effective-value API. Do not change an enabled
profile to clear a verification gap.

Use `redwood_profile_decision` in `scripts/foundation_assessment.py`. Inputs are
provider responses wrapped as `httpStatus` and `body`, bound through normal hashed
evidenceRefs to the exact profile, current target, principal and assessment epoch.
Read the definition and exact current-session profileValues finder first. A unique
Y/N is authoritative. Only a successful complete zero-row response permits fallback:
read the exact profile's siteProfileOptionValues, userProfileOptionValues and
productProfileOptionValues collections. Unique SITE Y and complete empty override
collections satisfy configuration verification; SITE N produces a nonblocking advisory.
When user overrides exist, pass `principal` from fresh verified login/security
evidence (`userName`, `active`), bound to the same target, scope and observation
epoch. Never accept a typed identity. Supply the complete unfiltered user collection.
A unique exact matching USER value takes precedence over SITE; other users' valid
overrides do not apply. With no matching user and no product overrides, SITE
applies. Verified Y needs no warning; verified N remains a visibility advisory.
Case-only identity differences, duplicate users, missing identities, invalid
values, pagination and failed reads remain unverified. Product overrides remain
unverified until the provider establishes applicable product scope; never guess
it from the profile's owning application. Effective-value responses remain authoritative.

Precedence basis: Oracle's public [Overview of Profile Options](https://docs.oracle.com/en/cloud/saas/fusion-service/faicm/overview-of-profile-options.html)
defines User above Product above Site, with User affecting only the current user.
Configured fallback retains `effectiveValueVerified=false`; it does not certify
the effective session value or actual page rendering.

Record the helper outcome and basis in the redwood_enablement observation.
Keep the empty effective lookup in diagnostics and effectiveValueVerified=false;
verified SITE Y without overrides needs no user-facing warning.
Always display the helper's `message` once in the prerequisite summary, including
for satisfied results: this informational confirmation is not a warning. Name
`ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED`, its verified Y/N value and the
verified applicable level. For an effective response without a verified level,
say current session and explicitly leave the source level unverified. Never
guess Site or User. Say that no applicable user/product override exists only
when the complete configured fallback establishes it. Do not expose other users'
identities or use internal language such as "the override no longer blocks".
For example: "Learning Resources pages are configured as enabled for your account.
Profile option ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED is set to Y at Site level,
with no applicable user or product override. No configuration change is needed."
Clarify that configuration verification is not actual page-visibility testing.
Unknown evidence must still be reported as unverified, without inventing a value.
This verifies configuration, not actual page availability, and does not waive
security, Set/DFF, template, loader or approval checks.

A verified N is `advisory`, with `applicable=true`, current evidenceRefs and the
helper's message in `reason`. Copy its enablement recommendation to `nextAction`.
Both the early prerequisite gate and complete foundation gate carry this notice
without blocking creation. Explain the verified scope: explicit USER N may hide
the pages from that user; SITE N may hide them from everyone unless an applicable
override enables them. When the effective response does not identify the source
level, say current-session disablement rather than guessing USER or SITE.
Recommend setting the profile to Y, but do not require acknowledgement, change
the profile automatically or turn the recommendation into another approval gate.
Missing, failed or ambiguous discovery remains unverified; do not label it disabled.
This advisory policy is a requested workflow change, not a new claim about requirements compliance.

## Change and resume

### Supplier DFF applicability before deployment

For training suppliers, inspect resource-specific current metadata for applicable
required business segments and retained user-supplied DFF values. The presence of
the shared `resourcesDFF` child alone does not make DFF entry or deployment a
prerequisite. Do not treat hidden generated identifiers as required user segments.
When no applicable required segment and no supplied DFF value exist, record the
discovery evidence and mark DFF processing and dependent value-set validation
`not_applicable`. Omit DFF data; offer shared custom fields once using the intake
contract, but do not ask field-definition questions or call deployment
status. Unknown metadata remains unverified, not evidence of non-applicability.

Use `supplier_dff_decision` in `scripts/foundation_assessment.py` to distinguish
these cases. Validate supplied or required fields against current metadata and
the loader contract. Only a separately requested DFF setup change introduces the
deployment-and-readback gate. A status response saying a deployment request was
not submitted describes a deployment job, not the usability of existing resource
metadata; it is not a basic supplier-creation blocker. Never deploy to clear it.

Read first. Show only differences and relevant missing data; suppress correctly
configured options and inapplicable questions. Suggest DFF/security setup when
applicable, not as prerequisites requiring changes in every tenant.

Route approved configuration changes through their own providers. Do not deploy
DFFs, assign security, create locations or run ESS under classroom approval.
Required DFF/value-set configuration changes need deployment and service/Redwood
verification before resuming. Resume only after fresh evidence; provider claims
alone do not prove reference availability. Changed target, inputs, dependencies
or artifacts invalidate the preapproval proposal. After immutable-artifact
approval, follow core.data-loader's integrity-only submission contract rather
than refreshing lookups or rebuilding the approved artifact.

## Offline evidence gate

Use [foundation_assessment.py](../scripts/foundation_assessment.py) before the
creation proposal is marked ready, including direct child-skill invocation.
The script is deliberately offline: it checks declared coverage, row scope,
identity, observation time and local evidence hashes. It cannot certify that
Fusion returned a fact, authenticate a user, validate business values against
Fusion, or grant approval. Do not fabricate a provider result to satisfy it.

Persist the following through the existing project artifact workflow under the
parent skill's declared artifact directory. Use versioned names for a new request
or reassessment; register and record the run through existing project services.

| Artifact | Contents |
|---|---|
| foundation-context-vN.json | Current run ID, exact confirmed target identity, request fingerprint, observation cutoff and requirements for each normalized resource row |
| foundation-assessment-vN.json | Provider observations, applicable scopes, affected rows, reasons, outcomes, next actions and references to sanitized evidence |
| foundation-validation-vN.json | Offline validator output, both input fingerprints, eligible/blocked row IDs and outstanding issues; never an approval envelope |

The [v1 schema](../schemas/foundation-assessment.schema.json) defines the assessment,
`$defs.context` defines the separate context, and `$defs.securityHandoff` defines
the security preflight artifact. The stdlib validator additionally enforces
coverage, timestamps, file containment/hashes and identity consistency.
The separate [access-assessment schema](../schemas/access-assessment.schema.json)
defines the read-only assessor input and composite evidence interfaces.

A satisfied `functional_access` observation must use provider
`learning_resources_access_assessment` and reference the v1 composite written by
`learning_resources_access_assessment.py`. The validator rejects stale target,
principal, privilege, row-scope, role-assignment, or profile-readback evidence.
`securityHandoff` remains a separate explicit-selection contract and never
authorizes mutation. Missing access routes to approved remediation; after it
completes, run both assessors again. Set filtering and DFF remain independent.

1. The calling runbook constructs context from the current normalized request,
   target and run, independently of provider observations. Hash the complete
   normalized request with the helper's canonical `fingerprint` function, including
   supplied optional inputs, resolved scope decisions and row IDs. Do not copy a
   stale fingerprint or cutoff from an old assessment to make it pass.
2. Include all seven baseline assessments for every row: `redwood_enablement`,
   `set_filtering`, `resource_dff`, `value_sets`, `functional_access`,
   `person_visibility`, and `locations`. `mandatory: true` means that an assessment
   is required, not that a field or configuration change is mandatory. Evidence of
   non-applicability completes an assessment without prompting for setup.
   Redwood enablement, Set-filtering-state discovery and functional access always
   apply; a disabled Set-filtering state is a satisfied discovery, not a skipped
   assessment. Classroom location and instructor person visibility also always
   apply for their respective resource types.
3. Add `lookups`, `booking_search` or `redwood_extension` only for an explicitly
   applicable requirement. A requested capability needed to fulfil the row is
   mandatory; informational gaps outside the requested creation scope are not.
   Supplied unsupported input cannot be silently made optional. Retain it pending
   explicit correction/removal/deferral under the capability-boundary rules.
4. `scope` must identify the actual observation scope. For environment settings,
   include the effective user/site scope. For DFF/value checks include resource
   type, context and segment where applicable; for security include the caller/role
   scope. Reuse a single observation across rows only when all these match. A row
   may require multiple observations for the same dependency with distinct scopes.
5. Record `applicable: true` with `satisfied`, `false` with `not_applicable`, or
   `true`/`null` with an unresolved outcome. Both resolved outcomes require evidence.
   For static non-applicability, such as locations for a supplier or absent optional
   contact, evidence may be the sanitized intake/applicability decision; label the
   provider `learning_resources_intake`, not a Fusion service that never ran.
6. Record the actual provider ID for provider observations. Keep sanitized facts
   such as settings, DFF mappings, value validation and process/readback results in
   referenced evidence, not credentials or personal data. `evidenceRefs` contains
   relative file paths under the selected evidence root and SHA-256 hashes.
7. `observedAfter` is the start of the current assessment epoch, with an explicit
   timezone. After a configuration change or a changed request/target, create a new
   context epoch and collect fresh relevant evidence. Never just relabel old
   observations. Cross-run evidence is not reused by this contract.

From the repository root, run:

```text
python pillars/hcm/learning-management/learning-resources/scripts/foundation_assessment.py --context <current-context.json> --assessment <assessment.json> --evidence-root <sanitized-run-evidence-directory>
```

The caller persists stdout through its normal artifact writer. Exit `0` means
all declared mandatory foundation assessments resolved; exit `1` returns blocked
rows alongside independently eligible rows; exit `2` rejects malformed, stale,
changed or mismatched evidence. Do not hand off an invalid assessment. Missing
observations become `unverified`, not satisfied. Optional unresolved checks are
reported as notices and never silently dropped.

`executionAuthorized: false` and `businessReadinessVerified: false` are intentional
even on success. Run the task's own validators and generated Run Book Task Hook,
then the authoritative Data Loader artifact approval. Do not inject this private
contract into shared schemas or replace generated `task-context.json` with it.

## Provider handoff gates

### DFF configuration and value sets

Read the current provider manifest and required references before routing. The
DFF provider supports eligible task-level FSM CSV export/import plus a separate
deployment workflow; its name alone is not a generic DFF discovery API.

- Resolve the exact DFF setup task, offering, functional area, positive sequence
  and export/import eligibility through its declared catalog workflow. Do not use
  the classroom task code as the DFF setup task, or guess an application ID.
- Use exported current setup metadata and declared resource metadata reads to
  discover `WLF_RESOURCE_DFF`. Verify active global/context segments, REST mapping,
  label, sequence, type, requiredness, defaults, value-set references and deployment
  state. A missing discovery contract stays unverified, not 'no DFF'.
- Validate required values and every supplied optional value. Check exact live
  loader columns before artifact generation; a REST attribute does not prove loader
  support. Keep unimplemented instructor mappings unavailable.
- Import eligible setup only via the provider's `core.data-loader` FSM workflow.
  Preserve its exact ZIP and Task Hook contract. After successful import, enter the
  provider's separately approved deployment workflow. Failed, incomplete or uncertain
  imports must not trigger deployment. Failed/timed-out deployment cannot satisfy
  readiness; preserve job ID and diagnostics and follow bounded provider monitoring.
- Require successful deployment plus evidence of resource REST and applicable
  Redwood exposure before resuming after a configuration change. If no supported
  verification route exists, record that limitation and keep affected rows blocked.
- The value-set provider supports definition/validation-table reads and documented
  child-value operations only. Do not create/alter a root definition through it.
  Validate effective values, parent dependencies and table rules where applicable;
  do not execute arbitrary table SQL. Before a child-value change, obtain evidence
  of shared segment usage and show its impact. Missing shared-usage discovery is a
  blocker to that change, not permission to assume no other consumers.

### Security handoff without implicit broadening

Run `../scripts/learning_resources_security.py`, the stable Learning Resources
entry point around the packaged local assessment engines. Its local role adapter obtains the
executing username from verified OAuth login evidence; request login when needed,
never ask the operator to type their username. Identity verification failures
remain blockers. Loading the manifest or successfully looking up one record
does not prove all functional privileges or full data visibility.

Use the local adapter's `requirements.txt` dependency (`cryptography`) for RS256
verification. Its optional `--username` is only an assertion against login;
ordinary intake omits it. The v1 access evidence remains compatible with the
HCM Data Role assessor and composite validator.

Run `../scripts/learning_resources_security.py --resource-type
learningTrainingSuppliers --row-id <row-id> --no-open-browser` (substitute the
actual resource type). This local adapter runs fresh login-derived functional
and data-role reads and returns `roleAccess` and `dataRoleAccess` v1 evidence.
Pass those individual objects to the existing composite validator. It reuses
the local scope engine and handles both string and object mapping lists,
including `{"result":["PERSON","PUBLIC_PERSON"]}`. Applicable types become
requirements for each candidate role independently; never combine partial roles.
When composing access evidence, supply `--observed-after` from the current
assessment start, before either read. The composer rejects missing/invalid
cutoffs and stale components; its v1 timestamp is the oldest component timestamp.

For suppliers, classrooms and instructors, verified delivered Learning Specialist access is recorded without
requiring a job-role profile readback. Pass `--contact-row-id` for each supplied
contact and its fresh workersLov evidence. Every instructor requires fresh
workersLov visibility; only supplier/classroom rows without contacts omit person
checks. Set access and resource record access stay independent. Other scope
roles require explicit `--role-code` selections proven assigned by SCIM; custom
functional access still requires `--audit-report`. Unknown mappings, incomplete
readbacks and empty profile rows for applicable types remain unverified, not
satisfied. Empty job-role readback does not prove the user lacks all data access;
obtain evidence for an explicitly selected existing assigned data role. The
adapter does not grant security or satisfy independent Set, DFF or person checks.
Keep implementation selection behind the facade; see the
[security adapter boundary](security-adapter-boundary.md) for foundation migration
and removal of the temporary implementation.
That reference also defines the explicit warned user exception to the local
data-scope preflight, via `--security-bypass-decision`. This is the only exception
to the normal local security gate: raw evidence remains unresolved, the result
is labeled bypassed, and all other provider and approval gates remain binding.

Reuse compliant Learning Specialist or equivalent access. A Public Person profile
covers instructor/contact selection, not location or Set access. Never grant access
to instructors or contacts merely because they appear on a resource.

The shared Assign Security Profiles to Role provider defaults unspecified types
to View All. Prevent that default at the Learning Resources boundary:

1. Through the provider's declared workflow, resolve the exact role and obtain all
   current `getSecurityProfileMappingsForRole` types. Preserve its active-job-role
   basis gate for data-role creation; do not infer types from previous exports.
2. Resolve one explicit user-approved profile selection for every returned type,
   reusing existing compliant scopes when chosen. Show affected administrators,
   target role, selected profiles and effective scope. If all-user scope is explicitly
   requested, disclose it and retain its decision; never generate that choice.
3. Build a `securityHandoff` artifact with current target/run/request identity,
   role ID, observation time, hashed mapping/selection-decision evidence,
   `returnedTypes` and `selections` keyed by exactly those types. Each selection has
   `profileId`, `selectionSource: "explicit"`, `decisionReference`, and `isViewAll`.
4. Run the local completeness check before invoking profile assignment:

   ```text
   python pillars/hcm/learning-management/learning-resources/scripts/foundation_assessment.py --context <current-context.json> --security-handoff <security-handoff.json> --evidence-root <sanitized-run-evidence-directory>
   ```

5. A passing local check is not authorization and does not verify the truth of the
   mapping response. Use the provider's validation and exact-artifact approval.
   Stop if it cannot preserve all explicit selections, or if fresh mapping differs;
   do not modify the shared provider or fall back to direct security writes.
6. Require assignment completion and independent scoped access verification before
   marking the foundation satisfied. Assigning profiles to a role does not provision
   that role to users. Missing user-role provisioning is a separate provider gap.

### Locations and unsupported common setup

For a separately requested reusable-location creation, use the Location skill's
own current metadata, country/address rules, code/name limits, effective date,
reference-data Set, MAIN-address placement and Data Loader approval. Do not hardcode
example business values, start a search-ingestion job, or convert an ad hoc classroom
address under classroom approval. Repeat the classroom's declared location resolver
after provider completion; a location-created result alone is insufficient.

Keep missing lookup mappings, unspecified Redwood extensions and missing verification
providers as explicit gaps. Only affected requested capabilities are blocked; do not
make unrelated creation contingent on inventing those mappings.
