# Seeded Owner Export Coverage

Use this reference when an already supplied native Profile Types reference
omits the owning profile. A populated reference or current-data export is
not required for the normal GET-based candidate preparation route.

## Separate the three checks

- **Native structure:** a template/spec ZIP is expected to have headers and no
  data rows. It supplies the native marker, members, and column contract.
- **Export coverage:** a current-data export contains only exportable rows.
  Zero rows can be legitimate on a new instance; it does not prove empty setup.
- **Owner readiness:** verify the existing owner separately by its exact seeded
  ID/code through the declared read. A successful export does not guarantee
  complete owner metadata, and unsuccessful extraction does not make the export
  process itself a failure.

## Coverage and serialization limits

The Profile Types exporter can exclude unchanged seeded rows. Do not claim this
is the cause of a particular omitted row without applicable runtime evidence,
or infer that the target owner is absent or cannot receive section children.
Owner identity resolution alone does not certify a key-only CSV package.
Missing values, verified nulls and approved defaults are distinct; omitted
fields and explicitly empty fields must not be treated as interchangeable.

## Recovery

If a valid export already omits the owner, retain its hash and coverage result;
do not export again expecting different coverage, change the seeded owner to
make it exportable, create another parent, or ask the user to manufacture values.
Preserve resolved template, property, Person subscriber and duplicate evidence.
Keep target-specific diagnostics in the selected project workspace, not in
reusable skill instructions.

Continue the normal empty-template and GET-based preparation route through
`resolve_profile_type_owner.py` and [Owner attribute resolution](owner-metadata-intake.md).
Build exactly one native owner row from verified identity, available GET values,
approved answers and documented defaults. Preserve field-level provenance.
DateTo and ModuleId may remain blank when unavailable under the optional-field
policy; their blank values must not be inferred from export omission.

An already supplied trusted native reference can still be inspected or used in
the optional preservation mode, but populated references and additional exports
are not prerequisites. If required preparation values remain unresolved, retain
the draft and ask the resolver's specific descriptive questions. Enforce the
existing owner serialization, duplicate and import-readiness gates; neither a
coverage result nor package preparation authorizes submission or a duplicate
rerun. Core Data Loader retains its immutable-artifact approval workflow.
