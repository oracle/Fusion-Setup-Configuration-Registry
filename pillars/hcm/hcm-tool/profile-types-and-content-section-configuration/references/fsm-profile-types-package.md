# Native Profile Types FSM Package Contract

> For FSM imports, [existing-record policy](fsm-existing-record-policy.md) governs duplicate-only checks and reporting: no duplicate-check exports, REST failures are advisory, and users may continue with existing records or optionally remove them. Older duplicate-only blocking rules in this resource are superseded; required payload/provider checks and non-FSM contracts still apply.


Use a validated native FSM CSV export for the `HRT_MANAGE_PROFILE_TYPES` setup
object as the package-shape template. The archive must contain exactly one
`ASM_SETUP_CSV_METADATA.xml` marker identifying that setup object. Do not use a
handmade blank ZIP, rename unrelated CSV files, or treat example rows as
configuration defaults.

## Governed unchanged XLSX round trip

An Excel view previously generated from one complete candidate ZIP may be
restored only by validating it against that exact source ZIP. Require the
`Summary` worksheet to map every governed worksheet to one required CSV member
and to carry the exact source filename and SHA-256. Require the `FSM Metadata
XML` worksheet and all mapped CSV cells to equal the source archive content.
Reject formulas and any changed, missing, duplicate, extra, or unsafe mapping.

Use `scripts/rebuild_fsm_zip_from_excel.py` in `--dry-run` mode before writing.
On an exact match, copy the validated source ZIP bytes to a new path and verify
the output SHA-256 is identical. Do not regenerate CSV quoting or the metadata
marker. Any workbook edit leaves this narrow round-trip route and requires the
full normalization, metadata, duplicate, package, preview, and approval gates.

The validated native metadata marker is also the provider-registration
evidence for this task. Require it to declare `HRT_MANAGE_PROFILE_TYPES`, the
task-owned business-object graph and node paths, and a nonblank migration
service registration. Preserve the marker byte-for-byte in the candidate.
Confirm the target environment exposes `ImportSupportedFlag=Y` through the
documented task CSV import capability GET before preview. These checks support
the create-only FSM route; they do not authorize a direct HCM REST write,
update, delete, merge, or overwrite.

## Recognized Members

The validated package shape can include these task-owned members. Include only
the members and rows required by the approved scope while preserving the native
filenames and metadata relationships.

- `HRT_PROFILE_TYPES_B.csv`
- `HRT_PROFILE_TYPES_B_TRANSLATION.csv`
- `ORA_HRT_PROFILE_TYPE_SECTIONS.csv`
- `ORA_HRT_PROFILE_TYPE_SECTIONS_TRANSLATION.csv`
- `ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE.csv`
- `ORA_HRT_PROFILE_TYPE_SECTION_PROPS.csv`
- `ORA_HRT_PROFILE_TYPE_SECTION_PROPS_TRANSLATION.csv`
- `ORA_HRT_PROFILE_TYPE_SUBSCRIBER_PROFILE_TYPE_SECTION_PROP.csv`
- `ORA_HRT_PROFILE_TYPE_SUBSCRIBER_PROFILE_TYPE_SECTION_PROP_TRANSLATION.csv`
- `ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_SET.csv`
- `ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_SET_TRANSLATION.csv`
- `ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER.csv`
- `ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_TRANSLATION.csv`
- `ASM_SETUP_CSV_METADATA.xml`

## Validation Rules

- Confirm the ZIP is structurally valid and contains no unsafe member paths.
- Confirm the metadata setup object is exactly `HRT_MANAGE_PROFILE_TYPES`.
- Require `ASM_SETUP_CSV_METADATA.xml` content to remain byte-for-byte identical
  to the selected native source-template archive during candidate construction;
  renaming or copying a candidate does not satisfy semantic validation.
- Inspect every parent, section, property, content-source, qualifier,
  subscriber-property, and translation row against the approved business
  scope. Structural validity alone is not sufficient.
- Clear the [owning-profile parent serialization gate](#owning-profile-parent-serialization-gate)
  before Task Hook preview or import. An existing-owner GET and an ownerless
  archive do not satisfy the native parent relationship.
- Run subscriber-closure validation for every candidate, including supplied
  ZIPs. Model profiles do not support subscribers: reject their assignment,
  subscriber-property or subscriber-property translation rows; preserve native
  header-only members. No subscriber choice or explicit decline is needed for
  models. For Person, retain the recorded selection or explicit decline and
  compare it to the exact assignment set before preview.
- Treat `ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE.csv` as the Person section-to-subscriber
  assignment. When a subscriber is explicitly supplied, require exactly one
  content-source row matching its exact profile type, content context, section
  context, and predefined source code. Subscriber-property rows configure that
  relationship; they do not create it.
- Reject every subscriber-property row without exactly one matching content-
  source relationship and every subscriber-property translation without
  exactly one matching base subscriber-property row. A content-source
  relationship may omit subscriber-property rows only when the request supplied
  no subscriber attribute selections.
- Reject a custom parent profile type for a Profiles V2 outcome. Do not rewrite
  `ProfileTypeCode` or `ProfileUsageCode` into a seeded profile-type key.
- Apply [FSM existing-record policy](fsm-existing-record-policy.md). Efficient
  REST checks are advisory; do not export for duplicates. Existing records may
  continue in the ZIP with the user's normal immutable approval, including the
  possible unchanged/update effects. Removing selected records is optional.
- Preserve the exact validated archive bytes and SHA-256 from preview through
  submission. Any content change requires a new validation and approval cycle.
- Use the archive only through Core Data Loader's Task Hook and authorized
  task-level adapter. A reusable example must never contain customer-specific
  or production-sensitive values.

## Owning-Profile Parent Serialization Gate

Every candidate section requires its owning profile-type row in
`HRT_PROFILE_TYPES_B.csv`, even when the owner already exists in Fusion.
An ownerless package can skip section rows while the aggregate loader reports
success. Header-only unused members and a supported task do not clear this gate.

The normal source is an **empty native template plus the actual Profile Types
GET**, not a populated owner-reference ZIP. Resolve the exact seeded ID/code
and all supported returned attributes. Use `resolve_profile_type_owner.py`
to apply supported mappings, prior approved owner answers and explicit skill
defaults. See [Owner attribute resolution](owner-metadata-intake.md) for the
field-by-field contract and descriptive questions.

Require exactly one resolved owner row and consistent owner keys on the section
and all applicable children. Preserve native headers, inventory and metadata.
Require a nonblank owner `Description`; use the configured seeded-name mapping
only for GET-based preparation when the name is missing/blank. Preserve a
nonblank observed name or approved override. An optional native reference with
a blank name cannot pass import readiness; do not silently repair that archive.
Show provenance for observed, derived, approved, defaulted and unavailable
values; defaults are not saved-state evidence. Missing optional DateTo/ModuleId
remain blank. Native headers/types alone do not make every column mandatory.
Do not invent owner identity, copy section answers into owner fields, or claim
the parent's complete saved state is unchanged when some fields are unobserved.
Present potential owner effects with the exact package for approval.

For submission preparation, use `--require-import-ready`. Unresolved preparation
values must produce descriptive questions and stop before output creation.
Draft mode may retain an unresolved package with `import_ready=false`, never
promote it merely because a dry-run succeeded.

Before Task Hook preview, recompute and validate the owner independently:

```text
python3 scripts/validate_fsm_owner_parent.py <candidate.zip> \
  --source-template-zip <native-empty-template.zip> \
  --profile-types-response <actual-profile-types-get.json> \
  --owner-values-json <approved-owner-answers.json> \
  --profile-type-id <seeded-id> --profile-type-code <seeded-code>
```

Omit `--owner-values-json` if no additional approved answers are needed.
The validator compares the candidate to the resolver's expected owner row,
checks native structure and all parent/child relationships, and rejects missing
or altered rows. It never synthesizes a populated source archive to pass a gate.

An already supplied trusted current `--owner-reference-zip` remains an optional
preservation mode: copy exactly one matching native owner row, preserve every
cell, and validate ID/code, headers, environment and provenance. Do not combine
this mode with owner-value overrides, require a populated archive, or silently
acquire a current-data export. Seeded owners may not be included in such exports.

`import_ready=true` denotes a local package gate only. Source currentness,
provider support, duplicate and subscriber/model-parent checks, Task Hook,
immutable artifact approval and Core Data Loader execution remain independent.
`execution_authorized` and `live_acceptance_verified` remain false until their
separate workflow steps establish them. Inspect detailed import logs and
perform declared readback before reporting successful creation.

This is distinct from the corresponding Person **section** required by a model
section. A Person-only request needs no corresponding Person-section lookup,
but still requires its owner row. A model request requires both relationships.

## New Person Section Key Resolution

The new-section builder owns `SectionContext`; it is not an editable workbook
or JSON input. It derives a repeatable template-context-prefixed identity and
binds all section/DFF/security/child keys to it. Its numeric suffix is an FSCR
digest, not the database-generated SectionId. Preserve the returned preparation
receipt and immutable ZIP; a known existing generated context requires
reconciliation or an explicit existing-data workflow, not another create.
This rule does not rewrite contexts carried by existing native migration
archives or selected Person-parent references.

After independently resolving the exact existing seeded profile type, retain
its verified `HRT_PROFILE_TYPES_B.ProfileTypeCode` business key on every
generated section and child. Missing, conflicting, or ambiguous identity
blocks even draft preparation. The field rules below define draft relationship
shape; they do not bypass the owning-profile parent serialization gate above.

For a generated Person content section, leave the section row's `SectionId`,
`ProfileTypeId`, and `ContentTypeId` empty. Do not write the literal `#null` to
`ContentTypeId`: the FSM importer must resolve the new section from its business
keys and propagate that resolved parent identity to the property children.

Leave each property row's `SectionId`, `ProfileTypeId`, and `ContentTypeId`
empty, and require its four prefixed parent keys to match the generated section
exactly: parent `ProfileTypeCode`, `ContentTypeContextName`, `ProfileTypeCode`,
and `SectionContext`. Apply the same business-key relationship rule to section
and property translations. A mismatch or a literal-null parent relationship is
an input-validation blocker before immutable preview.

After an approved import passes the terminal-status and detailed-log checks in
[Status continuation](status-continuation.md), and the selected workflow includes
exact section verification, fully paginate the documented
`profileTypeSectionsLOV` `findByProfileTypeId` read and require exactly one row
with the approved `ProfileTypeId` and `SectionContext`. Compare the returned
name, content type, template flag, approval flag, and default flag when exposed.
Missing, ambiguous, incomplete, or different readback is not successful
persistence. A status-only or submission-only request does not start this
readback; state its absence without asking an optional follow-up question.
Saved-settings export
approval remains separate.

## Non-Person Content-Section Parent Anchors

### REST-derived alternative

For Model sections prepared from an empty native template and REST metadata,
validate with `validate_fsm_parent_anchors.py <candidate.zip>
--source-template-archive <native-empty-template.zip>
--parent-lookup-json <complete-person-sections.json>
--rest-parent-evidence <evidence.json>`. This validation-only mode must not use
`--output` or `--source-section-context`. The archive-derived mode below is
unchanged and applies when a populated source-template row is available.

The evidence object contains `parent_profile_type_id: 1`, the exact
`target_profile_type_id` and `target_profile_type_code`, `sections` entries with
`section_context` and the independently approved `person_section_context`, and
complete `content_types` and `target_sections` REST response objects. Capture
these through the declared core REST client: Person `contentSections` with
`findParentSections;ModelProfileTypeId=<target>`, `contentTypesLOV`, and the
target profile's `contentSections`. Each collection must report `hasMore=false`.
Bind the collection owner IDs to the actual requested paths; never infer them
from the candidate. Do not derive the approved parent selection from candidate
parent fields. Keep raw evidence in temporary storage outside project artifacts.

The validator checks every Model row, exact active Person match, content type
and context, seeded target identity, absence of existing target/parent use,
portable parent keys, empty parent surrogate IDs, and unchanged native metadata.
This clears only the Person-section parent-anchor gate; the owning-profile
parent serialization gate, template/property eligibility, archive scope,
environment, authentication, Task Hook and import approval remain independent.
For authorization, follow [Import access handling](../SKILL.md#import-access-handling);
the package validator does not require a separate role-inspection result.

### Archive-derived relationship

Before preview, validate each generated section for a seeded profile type other
than `PERSON` against exactly one active source-template row selected by the
explicit source `SectionContext`, with the same `ProfileTypeCode` and
`ContentTypeContextName`. This applies to every supported non-Person target, not
only `JOB`. The source row must have `ActiveFlag=Y`,
`TemplateBasedSectionFlag=Y`, and a nonblank
`ParentSectionSectionContext`. Do not erase those values while filtering or
renaming the section.

Resolve that parent section using the documented
`findByProfileTypeId;ProfileTypeId=1` finder. Consume the complete paginated
Person-section result and require exactly one row with `ProfileTypeId=1` and an
exact `SectionContext` match. Do not require `TemplateFlag=true` on the Person
parent: the live resource can return it as null for that row. When the provider
returns an explicit active flag, it must be true. Zero or multiple matches block
normalization and preview. `findTemplateSections` is not a substitute for this
parent check because it can return seeded `TEMPLATE_*` rows under profile type 5.

Normalize the generated row from the resolved business keys, never from a new
section name:

| CSV field | Required normalized value |
|---|---|
| ParentSectionProfileTypeCode | PERSON |
| ParentSectionContextName | Exact ContentTypeContextName of the resolved source template |
| ParentSectionSectionContext | Exact SectionContext returned for the Person template |
| TemplateBasedSectionFlag | Y |
| ParentSectionId | Empty; do not copy or invent a surrogate ID |
| ParentSectionContentTypeId | Empty; do not copy or invent a surrogate ID |

For the delivered competency relationship, the resulting business-key tuple is
`PERSON`, `COMPETENCY`, `PERSON_COMPETENCY`. A non-Person row must never reach
immutable preview when any of the three parent business-key fields or
`TemplateBasedSectionFlag` is blank or differs from the resolved parent.

When no exact active Person section exists, return the missing prerequisite to
the skill. The skill discloses it and requests explicit approval to add the
Person section to the implementation scope. After approval, it collects the
separate Person-section attributes and prepares a Person-only review draft.
Only after the owning-profile parent serialization gate is resolved may that
package proceed through its own immutable preview, final approval, submission,
and exact readback. Only that successful readback permits the separate model
package to be prepared; the model package must independently clear the same
owning-profile gate.
The FSM processing layer owns package construction, parent-before-target
ordering, and uniqueness controls. When the Person section already exists, the
REST-metadata candidate builder may construct one target section and must reject
a second use of that parent in the same target profile type. This validator does
not create the Person section by direct REST write, combine Person and model
archives, or replace Core Data Loader's final approval gate for either package.

Run `scripts/validate_fsm_parent_anchors.py` with the candidate ZIP, the current
source-template ZIP, the exact source section context, and the complete read-only
`findByProfileTypeId` Person response. Never choose among multiple active source
sections using content type alone.
Use `--output` only while constructing a new candidate before preview. The
normalizer restores and preserves the source-template metadata-marker content
byte-for-byte and preserves unrelated candidate member content; the new archive
must complete the full validation and approval cycle.
