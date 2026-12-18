# Data Loader registration discovery for Learning

Apply this offering-wide rule before Learning environment prevalidation, Run
Book readiness assessment and task-level Data Loader registration checks,
including direct invocation. The selected project workflow still owns the
operation, environment, authentication, privileges and evidence persistence.
This guidance does not independently authorize external calls.

## Use the targeted Core finder

For required Learning business objects, this rule replaces shared
prevalidation's full-catalog enumeration and equality gate. Keep the shared
workflow's other checks, run-or-skip choice, reporting and Run Book gates.

A broad `dataLoaderBusinessObjects` collection can be capped at 500 records
while the server has more registrations. A terminal `hasMore: false`, an
estimated `totalResults`, or scanning every returned row therefore does not
establish that a required object is absent. Do not enumerate the whole catalog
as a prerequisite or report a registration missing solely from that result.

1. Collect the exact `businessObject` and `businessObjects` values declared by
   the selected Learning skills, preserving each task-to-object mapping. Reuse
   one lookup for tasks that require the same discriminator.
2. Delegate registration discovery to `core.data-loader`'s public
   `resolve_business_object` helper in `scripts/data_loader_metadata.py`, with
   `allow_aliases=False` and the selected workflow's Core-authenticated GET
   adapter. Its normal `findDataLoaderBos` finder searches the discriminator,
   template filename and display name. Paginate the filtered results through
   Core; do not implement a separate HTTP client or matching algorithm.
3. Require one distinct registered identity whose `BusObjTopDiscriminator`
   exactly equals the required value, including case. Search candidates and
   display names are discovery aids, not substitutes for that equality check.
   For example, a display name of `Learning Topics` can be correct when its
   discriminator is `learningCommunities` and its template is
   `learningCommunities.dat`. Official Communities, Categories and Topics share
   that canonical object; their task-specific subtype checks remain required.
4. Continue through Core's strict `load_business_object_schema` reader with
   `allow_aliases=False` and `allow_attribute_schema_fallback=False`. Validate
   the same registration identity, accessible current template, component
   ancestry and attributes, then apply the selected task's required object
   type, supported operation, subtype and requested-field checks. Finding a
   registration alone does not establish readiness to create or update data.

Keep `sample_attribute_lookup=False` and `fscr_business_object_lookup=False`
for read-only prevalidation. Do not call `refresh_fscr_business_object` or the
`findBusinessObjectsForFSCR` finder: that GET regenerates metadata. Normal load
validation retains Core's separately declared regeneration and approval policy;
this registration rule does not change it.

## Outcomes and evidence

- A unique exact finder match establishes registration visibility only. Keep
  template access, schema compatibility, task capability and write privileges
  as separate results.
- A complete targeted search with no exact match means the required
  registration was not visible through that finder for the selected target
  and authenticated user. Ask the registration owner to verify deployment and
  visibility; do not claim global deletion or infer a specific missing role.
- Distinct matching identities are ambiguous. Incomplete pagination, denied
  access, malformed results or transport failures leave registration unverified
  and block dependent checks. Preserve Core's error and retry policies.
- If enumeration omitted an object that the targeted finder resolves, retain
  both observations and correct the missing-registration assessment. Diagnose
  the collection limit or visibility discrepancy without weakening validation.

Persist sanitized target, exact requested discriminator, finder/query, page
counts/completeness, matched BusinessObjectId and discriminator, metadata
outcomes and remediation in the active project's assessment. Never persist
credentials, tokens or unrelated business records. Do not upload, initiate a
load, refresh metadata, create a Run Book or use a direct REST write to repair
a registration lookup result.
