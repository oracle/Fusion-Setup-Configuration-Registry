# GUIDE property selection

Use this branch for seeded profile type `12 GUIDE`. Person keeps P/B selection;
other model types keep their existing M-template/B-Person branch. Every branch
retains complete pagination, exact template/active-parent identity, native FSM
template validation and Core's immutable preview/approval gates.

## Read and resolve

After resolving the exact template and active corresponding Person section,
follow their canonical properties links through the declared Core GET client:

- Template properties: `SourceProfileTypeCode IN ('G')`.
- Selected Person properties: `SourceProfileTypeCode IN ('P','B') AND SourceCode is null`.

Use the complete property projection in REST Metadata to FSM Candidate ZIP;
retain FieldName, ColumnName, source, type, display, catalog/default values,
order and label keys. These are different inputs: do not pass M rows or the
Person-only B subset to GUIDE and do not fetch unrelated subscribers.

`select_guide_properties` is shared by metadata-populated workbook intake and
the native FSM builder via `select_model_properties`. It starts with G template
inventory, not a union of every P/B/G row. For each template FieldName, match at
most one selected Person field. Matching only a label or storage column is
unsafe: Education GPA/Required GPA and Graduated/Graduation Required share
storage columns but have separate field identities.

For matching fields, inherit ValueSetName, ValueSetDisplayName, DisplayOrder,
DefaultValue and DefaultListValue, preserving zero and false. Person Summary or
Detail becomes Show; Hidden stays Hidden. Preserve template labels, input types
and field identities. Fields without a Person match keep their G defaults.
Unmatched Person-only fields do not enter the GUIDE inventory. Sort by display
order and retain template order when values tie.

The source maps MASTERY_LEVEL_ID/READINESS_LEVEL_ID to the Person proficiency
field for Competency. It retains GUIDE source handling for those fields,
EDUCATIONAL_ESTABLISHMENT_ID and the reading/writing/speaking level fields;
other matching properties use B for inherited presentation. Native GUIDE
serialization always writes `PropertySource=G`, matching the UI create/update
payload's forced G source. Presentation B is not the native write source.

Run ordinary property/companion validation and supported explicit overrides
after inheritance. Keep all native storage companions, unique field-based keys,
translations and empty subscriber members. Do not generate a second business
row for Degree's blank-input storage companion. GUIDE has no subscribers.

For Education, the template supplies 13 logical fields: Degree, Required For,
Major, School, School Name, Country, State, Graduation Required, Required GPA,
GPA, Importance, Graduated and Title. This list is a regression example, not a
hardcoded field inventory; runtime metadata remains authoritative.

## Limits and prior workbooks

The UI's additional DSv2 Skills/container-catalog construction requires evidence
not currently accepted by this builder. GUIDE Skills properties fail with a
specific mapping limitation instead of silently omitting that branch. Do not
claim universal GUIDE content-type support from the Education regression.

Old GUIDE workbooks bound to M-only metadata were prepared with the wrong
source contract. Regenerate from fresh G/P+B evidence, preserve the user's
business answers, and re-read the new workbook. Do not attach changed evidence
to an old workbook or waive its provenance mismatch. Other profile-type
workbooks keep their existing compatibility behavior.

## Source evidence

Inspected through Claw dev-codespace on 2026-11-23:
[Profiles UI bundle 2607.5.260750305](https://static-stage.oracle.com/cdn/fa/oracle_hcm_profilesUI/2607.5.260750305/bundles/base-config-bundle.js).
SHA-256 `cb3538e863dac797a61f87a93f307d39ad2f6f0b867d6394b5943d06d43e1dcb`.
This is a pinned source sample, not proof of the connected target's deployed
version or migration-service acceptance. Core live validation and readback
remain required; these changes do not authorize a submission.

Under module prefix `vx/oracle_hcm_profilesUI/ui/self/`:

- `fragments/profile-type-subscriber-properties/chains/parentSectionIdChanged.json`:
  decoded JSON lines 378 and 424 select G and Person P/B; lines 443–460 dispatch
  GUIDE to its own preparation function. Decoded lines are not repository lines.
- `fragments/profile-type-subscriber-properties/profile-type-subscriber-properties-fragment`:
  `prepareGuidePropertyArray` defines matching, inherited values, source and
  visibility transformations; `prepareModelProfilePropertyArray` remains separate.
- `applications/profiles/flows/profile-types/pages/section-details-page`:
  creation and update force SourceProfileTypeCode G for profile ID 12.
