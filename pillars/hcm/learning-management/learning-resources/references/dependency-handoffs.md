# Learning Resources Dependency Handoffs

Applicable behavior and dependencies are defined in the local operational contracts.

## Baseline Dependency Map

Read [Foundation assessment](foundation-assessment.md) for the applicable profile-option,
lookup, DFF and security preflight. This baseline map supplies provider handoffs,
not evidence that a provider ran. No foundation changes are implicit in resource
creation approval.

| Baseline dependency | Current FDOS provider | Status | Activation condition | Evidence required before Learning Resources resumes |
|---|---|---|---|---|
| Application Value Set Foundation Skill | `core.fusion-api.apps-common.value-sets` | Reads and supported child-value writes; no root-definition creation/update | An applicable resource DFF segment references a value set | Resolved value-set code, validation metadata and accepted value evidence; shared-use impact before change |
| Application Flexfield Foundation Skill | `core.fusion-api.apps-common.descriptive-flexfields` | Eligible FSM setup export/import and separately approved deployment | A resource DFF context or segment is configured, required, or supplied | Exact catalog-eligible setup task, deployed context, segment metadata, loader mapping and accepted value evidence |
| HCM Security Profile Setup Skill | `hcm.hcm-security.hcm-security-profile` | Manual baseline handoff | Instructor person visibility, or a supplied optional contact/owner is outside approved person scope | Approved Public Person scope and accessible person/assignment readback; not a remedy for location or Set access |
| Locations Setup Skill | `hcm.global-human-resources.locations.manage-locations` | Assisted discovery; separately approved creation | Every classroom location search or explicit reusable-location request | Same-target/project selected or exact-key identity; active/effective accessible location with usable address and fresh locationsLov readback |
| Visual Builder and Redwood Extension Foundation Skill | No exact provider skill delivered | Manual baseline gap | The requested outcome changes Redwood page properties, layouts, or business rules | Explicitly selected manual provider route and verified deployed behavior; do not substitute another skill automatically |
| HCM Data Role Setup Skill | `hcm.hcm-security.hcm-data-role.assign-security-profiles-to-role` | Local security facade assesses existing access; provider owns separately approved remediation | Every create preflight assesses existing access; remediation activates only when access is missing | Current SCIM user-role assignment and verified delivered Learning Specialist resource-access evidence, or exact assigned-role resolution, mapping action and expanded profile readback for custom/explicit scope paths. Every instructor and supplied contact needs separate person visibility. After remediation refresh all evidence. This is not user-role provisioning. |

The baseline site's dependency and `Cleared` labels select these routes only;
they do not attest to any tenant user's current access. The two access assessors
must run before `functional_access` is resolved. Data Role evidence cannot
satisfy Set-filtering or DFF requirements.

## Handoff Rules

1. Query and validate the current dependency before proposing a change.
2. Do not run an unrelated dependency merely because it appears in the baseline.
3. Preserve the blocked Learning Resources row and its user-supplied values while a dependency is resolved.
4. A manual dependency requires an explicit routed subflow; it is not permission for the consuming skill to mutate the provider's setup.
5. Resume the consuming task only after the provider returns the evidence in the table and the consuming task independently reads back the resolved reference.
6. Record unavailable providers as a blocker with one concrete next action. Do not replace a missing provider with a similarly named skill or direct REST mutation.
7. Follow the [provider handoff gates](foundation-assessment.md#provider-handoff-gates)
   for DFF import/deployment, value-set limits and explicit security selections.
   Provider declarations alone do not establish a callable implementation.

## Classroom-to-Location Handoff

`Manage Classrooms` owns the preserved classroom request. `Manage Locations` owns discovery and separately approved reusable-location creation.

Follow [Classroom location handoff](classroom-location-handoff.md) for discovery, numbered selection, refinement, creation and return. Invoke the provider for discovery even when matches exist. Classroom independently verifies the chosen identity through locationsLov before resuming.

An ad hoc classroom address is not permission to create a reusable location. Preserve it and require the user's explicit choice of that separate alternative.
