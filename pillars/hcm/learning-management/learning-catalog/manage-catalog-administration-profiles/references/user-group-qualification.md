# User group qualification

User group execution remains `workflow_gap`. The helpers below support read-only
identity qualification and offline row preparation. They do not start a load,
submit a criterion or certify effective contributors. Preserve every row of a
mixed request; do not flatten a group into people or silently execute its
individual subset.

## Source and deployment checks

The reviewed CAP UI selects a Learning user group and emits
`sourceType=ORA_LEARNING_ORGANIZATION` with its `sourceNumber`. A reviewed CAP
backend create resolver also accepts the canonical `learningOrganizationId` as
`sourceId`, validates that the selected object is a user group and rejects
conflicting ID/number inputs. This is a source contract; deployment and live
processing must be verified independently. Another Learning object's payload or
a UI option alone does not qualify the CAP write contract.

Before enabling execution, establish all of the following:

- Current exact group identity, eligible state and required principal access.
- A deployed CAP-specific identity resolver, readback mapping and criterion type.
- Current writable REST fields and exact Data Loader registration/parent keys.
- Group processing in every applicable reconciliation mode and contributor-diff
  query, using the product's group destination handler and membership semantics.
- A declared Core session adapter, task-rule coverage, duplicate checks, exact
  approval and independent criterion/processing/contributor verification.

A missing mapping is an implementation or deployment gap. Changing the group
name or repeating authentication does not repair it. Stop dependent writes and
continue independent source, preparation and regression work.

## Selected read-only qualification

For explicitly requested implementation qualification, confirm the environment
and active project Run Book. Use the shared Core metadata loader to inspect
`learningCatalogProfiles` with no attribute fallback. Use Core REST GET for
`/hcmRestApi/resources/11.13.18.05/learningOrganizations/describe` and the exact
CAP root/child Describe. Persist sanitized schema facts only. Authentication is
owned by the shared clients.

After metadata preflight, call
`cap_group_resolution.resolve(read, selector, project_root=...)`. The helper
checks target binding, selector queryability and bounded complete equality GETs,
then independently rereads the returned opaque item key. `name`, `number` and
`id` select title, learningOrganizationNumber and learningOrganizationId.
Ambiguous, partial or denied reads do not resolve an identity. No unfiltered scan
or search POST is selected. Current status is returned without inferring group
eligibility. Keep raw identity results private; record counts/status only.

## Offline payload qualification

`cap_group_contract.assess(schema, description)` selects the number contract by
default. Explicit `identity='id'` selects the source-backed canonical-ID contract.
There is no automatic fallback. Both check writable fields, unresolved mandatory
inputs, exact UCM template fields and parent/local loader keys. A read-only
sourceNumber or unresolved required sourceId blocks a number-only payload.
The known server-generated creator field may be omitted only when current
metadata confirms its default; unknown required inputs remain blockers.

`build_rows(..., identity='id')` accepts freshly resolved canonical group IDs;
it rejects opaque REST keys, invalid numeric IDs and duplicate aliases. Default
number preparation remains unchanged. These rows are offline artifacts only.
`metadata_compatible` never implies `backend_mapping_verified`, `write_eligible`
or `execution_ready`; all remain false. Do not submit an ID payload just because
its field metadata passes. Group dispatch remains disabled until the declared
execution and deployment checks above are complete.

## Regression and completion

Preserve existing person, native-file, root-create, sparse-update and Core
approval flows. Requalify backend changes that normalize native file criteria
as `ORA_DEST_PERSON_FILE`; the legacy workflow deliberately stops when that
combined type is observed rather than treating it as a missing file criterion.

Before release, verify the reported mixed request on an existing and a new CAP,
same-group no-op, individual/group overlap, processing errors, partial-stage
recovery and unchanged baseline criteria. Verify criterion persistence,
processing and effective membership separately. UI lookup, compatible metadata,
source-only checks or local test success cannot close live verification.
