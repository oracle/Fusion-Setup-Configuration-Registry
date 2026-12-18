# Read-only prerequisite inspection

Purpose: establish deployed metadata before evaluating creation. Explicitly
approved as a separate read-only route; not a readiness override for the create
Task Hook graph. The graph and all existing business-operation checks remain intact.

1. Require a user-requested prerequisite inspection, selected environment name,
   exact HTTPS origin, existing shared REST client and current properties matching
   both environment and origin. Do not print properties or credentials.
2. Use instructor_workflow.py inspect-prerequisites --expected-environment <name>
   --expected-origin <configured-origin>. Its only external operation is
   GET /hcmRestApi/resources/11.13.18.05/learningInstructors/describe through
   core/fusion-api/rest-api-client/scripts/fusion_rest_client.py, framework 9.
   This is the existing declared resource describe contract. No arbitrary endpoint,
   q query, person identifier, response-link traversal or mutation argument exists.
3. Shared authentication and host/redirect protections remain authoritative.
   If login is necessary, use the selected shared authentication workflow. Never
   substitute browser scraping, a private HTTP client or disabled TLS verification.
4. Report observed resourcesDFF flags and missing information separately. Root
   mandatory-on-create metadata alone cannot prove child/context requiredness,
   absence of required tenant configuration or safe omission/default behavior.
   Read response bytes using shared --output in a private temporary directory,
   separate from authentication/status chatter. Temporary responses are removed
   on completion, not copied into project history.
5. This command cannot satisfy Task Hook, approve an artifact or enable creation.
   Confirmed required values require a verified mapping; incomplete child metadata
   remains unverified, not implicitly optional. Set applicability is a separate check.

Local generated model evidence (not target configuration): WLF_RESOURCE_DFF,
application 10503, ResourceDFFVO customResource1 and __FLEX_Context lack IsNotNull
in the inspected jkaribee_v2 snapshot. ResourceId is system identity, not a custom
value the implementer must supply. Deployed segments may differ.

## Separate flexfield result

The inspection returns `flexfieldAssessment` independently of Set applicability.
It evaluates only the exact instructor resourcesDFF attribute list: required
custom fields/context block missing input or mapping; missing, malformed,
duplicate or conflicting flags remain unknown. ResourceId is parent identity,
not a required custom input. Optional fields return `exposed_fields_optional`,
not create readiness: context defaults and whole-child omission still require
verified contracts. No user-provided boolean can mark those contracts verified.

Set filtering cannot be deferred during create preflight. Its current applicability
must be resolved independently of DFF validation.

## Root-only configuration validation

Run `instructor_workflow.py validate-configuration --input <scope.json>
--expected-environment <name> --expected-origin <origin>`. The scope file contains
`setFiltering: "inspect"` for the normal route. The checker uses the shared client
to GET exactly `/fscmRestApi/resources/11.13.18.05/profileOptions/ORA_WLF_LEARN_FILTER_BY_SET_MAPPING`.
Its exact HTTP 404 means disabled, with `omitResourceSet=true`, the sanitized
profile evidence and the required user-facing notice. Do not ask for Set selection
or deferral in this case. On a successful matching definition, read the current
session value through `/fscmRestApi/resources/11.13.18.05/profileValues` using
`ProfileOptionNameFinder;ProfileOptionName=ORA_WLF_LEARN_FILTER_BY_SET_MAPPING`.
Use the [shared two-profile Set contract](../../references/resource-set-filtering.md):
enable resource filtering only when both effective HCM and Learning values are Y.
A successful, complete Learning lookup with no rows or an explicitly null/blank
value defaults to N for this opt-in feature; preserve that evidence and disclose
the default. A verified Learning N does not require an HCM lookup. For enabled filtering, the checker reads the live registered
root loader schema and requires setId, then lists complete accessible Set choices.
Pass its configuration_validated result to build_proposal(configuration=...) and
select a Set for every row. Missing mappings and inaccessible Sets remain blockers.
Do not substitute a configured site value for the current user/product precedence.
Unknown, ambiguous, incompletely paginated, denied or failed effective reads
remain unverified. Missing `ProfileOptionValue` is a response-contract error,
not an explicitly unset value. A 404 from the effective endpoint is not the definition-404 rule.
Include this profile evidence in the parent foundation gate.
The independent DFF checks below still run and no load is authorized.

Legacy `setFiltering: "deferred"` and caller-supplied disabled flags are rejected
before any read. No decision reference substitutes for current Set evidence.
Explicit Set selections are supported through the verified setId mapping. Supplied DFF inputs still require their declared provider and must never be silently discarded.

The effective-value contract follows the published
[Profile Values API](https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-servername-fscmrestapi-resources-11.13.18.05-profilevalues-get.html).

After the shared planner passes, the command performs the same fixed describe GET.
It requires WLF application 10503 DFF metadata, exact global-segment count, optional
custom/context fields, no advertised custom/context default, and a generated
ResourceId. Required, unknown, non-global, malformed or incomplete evidence blocks.
Success is `configuration_validated`, with target, scope and response fingerprints;
it is not `createReady`, approval, privilege evidence, or proof of live creation.
Task Hook must require this current result before preview, alongside all other rules.

Source basis (jkaribee_v2 core model src/oracle/apps):
`flex/hcm/engagement/learn/core/model/items/resourceDFF/view/ResourceDFFVO.xml`
declares FND_IsChildSharingParentEntity=true and uses ResourceDEO/WLF_RESOURCES_B.
`flexViewLink/hcm/engagement/learn/core/model/items/courses/instructorResourceDFF/view/flex/link/InstructorResourceVOTOResourceDFFVO.xml`
joins on ResourceId. The child represents attributes of the parent entity, not a
separate mandatory business record. Combined with current optional global fields
and optional context, no extra DFF input is required for this narrow preflight.
Do not claim omitted values will stay null: server defaults and actual effects
are verified after an approved load. Keep runtimeOmissionVerified=false until then.
