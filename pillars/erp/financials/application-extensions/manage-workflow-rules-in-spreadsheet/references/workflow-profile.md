# Common workflow profile

[workflow-profile-defaults.json](workflow-profile-defaults.json) owns shared SRC
runtime requirements, contract identity and path conventions. [workflow-directory.json](workflow-directory.json) registers each
workflow's code, display name, aliases, owner/reviewers and product directory.

`--profile` selects that registered directory:
`pillars/<pillar>/<offering>/<product>/references/workflows/<workflow-slug>/`.
It no longer accepts a product JSON profile. The loader derives:

- Product references: the selected workflow directory itself (`productReferences: "."`).
  Attribute indexing and knowledge digests include only this directory. Product-wide
  references remain at their existing locations and are not implicitly indexed.
- Templates: `seeded-templates/` inside the selected workflow directory.
- Basic template: `<workflow display name> Basic Template.xlsm`.
- Reference paths: fixed workflow-local category paths. All required targets must
  exist inside the selected workflow directory.
- Output contract: the SRC skill's `interpretation-contract.md`.

The directory uses `schemaVersion: 1` to identify its format. The skill-local
[directory validator](../scripts/workflow_directory.py) enforces its structure,
unique workflow/profile identities, shared selection phrases, safe paths and task
defaults. It is the executable contract; no separate JSON Schema is required.
Every registration declares a nonempty `allowedOriginatingTaskCodes` list and a
`defaultOriginatingTaskCode` from that list. Include the common spreadsheet task
explicitly wherever it is permitted. An unknown workflow never inherits access
from the common task.

`defaultOriginatingTaskCode` chooses the origin when the caller does not supply
`--task-code`. The resolved profile and execution evidence retain `fsmTaskCode`
for the actual selected origin. `securityTask` identifies the product security
owner independently of that origin. These registration field names replace
`taskCodes` and the registration-level `fsmTaskCode`, respectively.

`preparation.assisted` retains `bounded` or `unsupported` for directory-format
compatibility; `preparation.limitations` supplies onboarding context. Selection
offers policy interpretation and template-copy options. The
[operation assessment](operation-capabilities.md) of the actual authored document
determines dependent native eligibility. Neither field certifies native Excel
execution or target availability.

Selection matches the workflow before loading its product package. Structural
registration errors block discovery; unrelated missing product files block that
product's selection and the full package check, rather than every valid selection.
Run `python3 <common-skill>/scripts/workflow_directory.py` for the full local
registration/package/template/security check. This command makes no live calls.

Regenerate preparation evidence after a directory change; registration keys are
included in the profile digest. Do not rewrite saved evidence or approval hashes.

## Product exceptions

An optional `workflow-exceptions.md` in the selected workflow directory holds
exceptions. The loader recognizes tables under these exact headings:

| Heading | Columns | Allowed values |
| --- | --- | --- |
| Profile settings | Setting, Value | `seededTemplates` or `basicTemplate`, with safe relative paths |
| Reference paths | Category, Path | Existing common navigation category; path within the selected workflow directory |
| Native dataset serialization | Template version, Template SHA256, Routing, Imported key, Exported key | Exact template version and SHA-256; routing-specific recipient-key mapping |
| Native import interface | Template version, Template SHA256, Argument count, Interaction | Exact version and SHA-256; argument count `0` or `1`; interaction `message-box` or `file-dialog` |
| Native import action restrictions | Template version, Template SHA256, Routing, Reason | Exact source identity and declared routing whose import has a known limitation |

Unknown or duplicate settings, malformed rows, unsafe paths, missing references
and ambiguous registrations block resolution. Native serialization exceptions
apply only when workflow identity, template version and template hash all match.
Free-form notes guide interpretation and verification; the loader does not treat
them as executable configuration.

Native import declarations record inspected source signatures, not successful
Excel execution. The common adapter passes one JSON text argument. A matching
one-argument/message-box declaration is eligible for assisted desktop import;
file-dialog or zero-argument interfaces are unsupported. Missing, changed or
ambiguous template evidence leaves desktop import unresolved. JSON preparation,
manual use, saved-cell verification and package comparison retain their separate
assessments. The calling workflow checks this interface before planning or
dispatching import. It never substitutes an undeclared macro or changes VBA.

Hash-bound action restrictions appear in selection's interface report before a
policy is supplied. Actual `nativeImport` assessment blocks only a requested
routing covered by that restriction. JSON authoring/preparation and independent
manual-workbook verification retain their separate statuses; unrelated actions
do not inherit the block. Unknown restriction routings leave import unresolved.
Use source/observed evidence for restrictions and retain a failed attempt rather
than editing the template or weakening readback. The External Bank Account Role
limitation is a populated example.

See [Invoice Approval exceptions](../../../payables/references/workflows/invoice-approval/workflow-exceptions.md)
for a populated example. Workflows following the defaults need no exception file.

## Attribute dictionary integration

The indexer accepts both the Invoice Approval five-column dictionaries with an
explicit workflow fact alias and the product tables containing separate exact
spreadsheet labels, registered labels, codes, types and workflow scope. Expanded
tables may also carry NER guidance; it remains product knowledge, not a live
entity-resolution route.

Bind a selected-template attribute using its explicit configuration code when
available. Otherwise use the workbook's exact fact code and the dictionary's
exact spreadsheet attribute label. A registered display name does not establish
a workbook fact alias. Legacy explicit fact aliases remain available for those
dictionaries. Missing or ambiguous bindings remain unavailable; sibling workflow
references are never a fallback.

Binding evidence records code, declared type, sheet exposure and runtime status
independently. Optional product-owned `runtime-restrictions.md` data is indexed
and hashed with this package's Markdown sources. See the
[restriction table contract](operation-capabilities.md#product-owned-runtime-restrictions).
Known code resolution does not clear a declared runtime restriction.

## Product-task security

Each registration must provide `securityTask`, the repository-relative path to
its owning task's `references/security-requirements.json`. It declares
`schemaVersion: 1`, exact `taskCode`/`taskName`, `seededRole: {name, code}` and a
nonempty `configurationPrivileges: [{name, code}]` list. Paths must remain in the
repository without symlinks or traversal; the owning task must be registered for
that workflow. Missing or mismatched security contracts block selection.

The resolved profile and selection expose `securityRequirements`, including the
source path/hash, owning task manifest hash and a digest bound to workflow and
originating task. These hashes participate in profile integrity, so security edits invalidate preparation
evidence. Common execution mechanics do not replace product configuration access.
See [security requirements and downstream troubleshooting](manage-workflow-rules-security.md).
Selection also returns `securityGuidance` with the role or custom-role privileges,
required BOSS policies, and `assessmentStatus: not_checked`. The customer confirms
the listed requirements with exact ZIP deployment approval.

## Profile integrity

The resolved profile is saved as `resolved-workflow-profile.json` in intake
artifacts. Its digest binds shared defaults, the selected registration and the
entire exception file. Preparation and subsequent verification recompute that
digest; changes invalidate saved preparation evidence. Product Markdown content
is independently bound through the existing knowledge digest.

Preparations saved with the former `references/workflow-semantics/` layout must
be regenerated using the registered `references/workflows/<workflow-slug>/`
directory. Do not rewrite saved paths or hashes to bypass evidence validation.

## Onboarding and maintenance

For a compatible workflow, keep business knowledge and source assets in its
product-owned directory and reuse the common engine:

1. Establish its catalog-backed task entry and explicit originating-task
   allowlist, default and security owner. A workflow name or alias cannot grant
   another task access. Parent product skills list the dedicated workflow skill.
2. Supply workflow-local semantics, qualified dictionaries, associations,
   dependent objects, flexfields, enablement and acceptance cases. Preserve
   exact codes and workbook display labels. Business synonyms are interpretation
   aids; they do not replace source identities.
3. Supply maintained immutable source templates, select one Basic Template and
   record source provenance. The consumer does not choose routine release
   versions. Register paths and only genuine exceptions through the supported
   profile tables above; do not add a handwritten duplicate template schema.
4. Run the full directory check and inspect the compiled contract. Required
   metadata headers, stage identities, action aliases, facts allowed and layout
   profiles must be source-grounded. Unknown layouts remain explicit gaps;
   adding a registration does not make them executable.
5. Record known field restrictions in the product-owned restriction table and
   retain source evidence. Do not repair product runtime bindings by renaming
   codes or substituting a similarly named attribute.
6. Exercise realistic complete policies through authoring, operation assessment,
   native JSON coverage and independent synthetic saved-cell controls. Include
   negative cases for scope, enums, disabled actions, extra content and ordering.
   Keep sample policies separate from defaults and customer configuration.
7. Derive a capability report for those exact documents. Record actual native
   import/save/export evidence separately by template hash, platform, adapter,
   operation and exercised features. Promote new feature coverage only with
   matching validation, saved-content and export evidence; source declarations
   alone do not prove native behavior. Inspect the bundled import signature and
   record its hash-bound native import interface before offering programmatic
   import. A compatible JSON layout alone is insufficient.
8. Recompute contracts and create fresh preparation after relevant source or
   compiler changes. Preserve historical evidence and external operation IDs;
   use the existing upload/attachment/ESS recovery route without replay.

Changes confined to a compatible product package should require no
Invoice-specific engine branch. A new representation needs a common layout or
feature component with explicit coverage and regression evidence. See
[operation capabilities](operation-capabilities.md) and
[local validation limits](local-validation-limits.md).
