<!-- Standalone audience-only and dependent two-BO workflows are documented in
catalog-visibility-and-audience.md. This contract applies to explicit single-DAT
complete creation, not to adding audiences to an existing path. -->

# Complete Learning Path creation in one DAT

For a request to create multiple sections with a private User Group audience,
plan the complete definition before submitting anything. Prefer one registered
`learningPaths` load, one Core preview and one approval. Do not silently omit
an audience, create a partial path or substitute a REST follow-up when the user
requested one payload/DAT. A single load is not a promise of transactional rollback.

## Resolve the complete registration first

Run [`learning_path_single_dat.assess`](../../scripts/learning_path_single_dat.py) with the fresh Core-resolved schema, requested section/audience counts
and, when present, the registration owner's exact audience discriminator.
The helper is a coverage precheck, not a writer or execution authorization.

Require the path, sections and nested activities in the same hierarchy and the
published `PathImportKey`/`PathSectionImportKey` correlations. Multiple sections
are rows, not separate submissions. Keep server-generated identities omitted.

An audience requires an actual registered component: its target REST endpoint,
full ancestry, source-type/group-ID fields, generated-parent reference derivation,
create action, temporary-key exclusions and processing order must all be verified
by the loader registration owner. Validate its fields against that endpoint's
current Describe. Do not invent a `learningItemAudiences` DAT component or assume
that the independent REST resource is a child of `learningPaths`.

If that component is absent, return `audience_registration_missing` **before any
parent submission**. The next step is an owner-reviewed registration enhancement,
publication and template refresh, followed by a complete test load and readback.
Skill edits alone cannot install a server-side loader mapping. No existing
published audience component or live combined-load acceptance is claimed here.

## Section rules, not unnecessary stages

Keep display order, completion requirements and access dependencies separate.
Use `section_access` for already selected Anytime, Previous or Specific rules,
then validate the resulting codes against the target lookup.

- Anytime: `ORA_SECTION_ANYTIME`, no explicit predecessor.
- Previous: `ORA_SECTION_PREVIOUS`, valid prior section in display order; no
  generated predecessor number is needed. Validate its implicit graph edges.
- Specific: `ORA_SECTION_AFTER_COMPL` with the selected predecessor identity.
  For a newly created predecessor in the same DAT, require a verified loader
  reference derivation. Never put an import key into a Number field or silently
  replace Specific with Previous; the behavior differs after reordering.

Do not infer that every multi-section request needs staged creation. When a
specific new-section reference cannot be serialized in one load, report that
exact mapping gap and preserve the full requested definition. Staging is an
explicitly selected alternative, not the default response to missing evidence.

## Evidence discovery and validation

Before reporting an unsupported mapping, search applicable project run records,
including ignored project directories (`rg --hidden --no-ignore` scoped to
`project/<project_id>/state/runs`, then relevant prior Learning Path projects).
Match environment, business object, operation and registration version where
available. Reuse verified execution history with fresh schema and current-state
checks; a missing exposed PostUrl is not by itself an unsupported operation.
Do not treat a successful section-add receipt as audience or specific-predecessor
same-load acceptance. Record which relationship each piece of evidence proves.

Capture all rows in one live Core Data Loader session. Validate exact coverage
of every requested section, activity, dependency and selected audience against
the retained definition; all existing access, eligibility, CAP, lookup and Task
Hook gates still apply. Do not mark a captured parent-only load complete when
an audience was requested. Core alone converts the workbook into one DAT after
approval; never hand-edit DAT or persist approval recovery files.

After processing, verify parent visibility, every section/activity, completion
rules, resolved predecessor edges and each audience association through the
CAP-excluding audience finder. Retain partial results, keep the task incomplete
on a missing child/link and never automatically replay successful creates.
