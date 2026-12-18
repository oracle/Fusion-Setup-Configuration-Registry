# Learning Paths lookup and preparation guidance

This packaged contract supplies the rules needed on customer pods. Use the
selected task's declared Core clients and current target evidence. Local source
checkouts and private authoring documents are not execution prerequisites.

## Lookup validation

Resolve status `ORA_WLF_ELEARNING_STATUS` and visibility
`ORA_WLF_SS_LI_VISIBILITY` through the declared FSCM common lookup route.
Send `ORA_DRAFT` explicitly for Draft creation. Validate enabled values and
effective dates; lookup membership does not establish provider/role privileges.

Run the existing resolver from the repository root after the routed workflow
reaches its reference-read step:

```text
python pillars/hcm/learning-management/learning-catalog/scripts/learning_path_lookup_resolver.py --status ORA_DRAFT --visibility PUBLIC
```

The helper validates live parent/lookup Describe, paginated LOV membership and
code-detail evidence using Core REST and authentication. A `validated` result
covers lookup values only. Identity, profile/CAP, privileges, registration,
component support, Task Hook and exact-artifact approval remain required.
Use `--no-proxy` only when the configured environment requires it; it applies
to the child process and does not change configuration files.

## Structured creation

For new sections, use the [source-backed section status mapping](section-status-source.md):
`activitySectionStatus=ORA_ACTIVE`, independently of a Draft parent. Validate
`ORA_WLF_LI_STATUS` through the declared common lookup route and verify section
status on readback. Mandatory metadata alone is not evidence that no server
default exists.

Preserve the hierarchy `learningPaths/activitySections/activities`. Use verified
existing Course/Self-Paced identities for activity references; never substitute
an existing item's number for the new activity's number. New root, section and
activity IDs/numbers are server-generated. Use only the current registered
import-key linkage and validate transport-key exclusion separately; successful
readback does not prove exclusion from the outbound payload.

For new paths, use the bounded duplicate-title resolver with complete paging
and no status filter. Resolve any duplicate decision before creation. For an
existing path use the separate identity resolver, reverify its number/ID, and
follow returned `@context.links` or `links`. Ambiguous, incomplete or changed
results block preparation. Apply the Title Search Policy's escaping limits.

Validate section order, activity order within each section, completion rules
and all predecessor edges. For sequential sections, apply the packaged
previous-section rules; do not infer first-section Previous support. Validate
requested completion-workflow and access fields against current registration.

Submit through Data Loader and use its automatic monitoring stage unless the
user selects submit-only or stops monitoring. Read back every child, existing
item reference, order, completion/access rule and generated identity. Parent
success alone does not establish structured-load success or atomicity.

## Activation preparation

Activation is a separate existing-root PATCH with `learningItemStatus=ORA_ACTIVE`
and `effectiveOf=RangeMode=UPDATE`. Preserve existing supported languages unless
an explicit change is requested; serialize the selected language list using
the task's activation helper. Do not repeat children, create a new root, or
substitute a UI batch/upsert route. Follow the packaged activation access
mapping and current graph, content, language, lifecycle and impact checks.
Refresh expired authentication through Core and repeat freshness checks; cached
metadata does not establish current readiness. Read back Active and unchanged
structure after success.

## Existing-object URL mapping

Compare the exact returned item self link with the published operation URL and
registered placeholder attributes. Numeric surrogate IDs and number-based REST
keys serve different purposes. Do not infer interchangeability. A failed load
reporting `Not Found` requires row diagnostics and current mapping inspection;
without the attempted URL, its cause is not proven. Registration changes require
the selected workflow, publication/attribute refresh and fresh template checks.
Never fall back to a direct mutation or automatically repeat an uncertain load.

## Minimal loader columns

Prepare only selected business fields, required operation controls and
registered linkage keys. A generated template can contain fields the deployed
importer does not accept. An unknown-attribute error requires refreshing metadata,
reviewing exact failed headers and regenerating the source. Omit unused optional
columns; never silently drop an explicitly requested value. Preserve the user's
intent and use the existing approval gate for a corrected retry. The rule is
field/target-dependent, not a permanent ban on particular attribute names.
See [minimal loader columns](../ora-resource/ora_input_validation.md#minimal-loader-columns).
