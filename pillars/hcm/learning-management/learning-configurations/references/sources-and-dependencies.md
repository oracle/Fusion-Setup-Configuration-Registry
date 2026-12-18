# Configuration contract and dependencies

The effective HCM catalog places both tasks under Learning Management > Learning
Configurations. Catalog export/import and CSV flags remain N; each nested task
explicitly selects learningConfigurations as its Data Loader REST business object.

Apply [availability and intake](availability-and-intake.md) before offering a field; API metadata alone does not establish delivered scope.

Use [configuration semantics](configuration-semantics.md) for the setup privilege,
singleton behavior, dependent values and target-specific discrepancies.

The supplied Learning Configurations Describe establishes collection GET, item
GET and item PATCH, configKeyId identity and 121 writable attributes. It does not
establish create/delete, effective privilege grants, current values, loader registration
mapping or target-environment execution success. The two sanitized field catalogs
preserve attribute names, wire types, length limits, descriptions and LOV type
names without retaining tenant links. Live metadata must confirm the actual update
mapping before submission. No administrative portal is a runtime dependency.

The configuration baseline and taxonomy establish task ownership, not additional
writable fields. Current public Oracle guidance reviewed for this change includes
Default Access and Enrollment for Oracle Learning Catalog Content, Scheduled
background processes for Oracle Learning, and Enhanced Content Processing.
Catalog default changes apply to newly created supported records. Processing
settings are distinct from submitting or scheduling jobs. UI and bulk eLearning
video concurrency is 1..5 and other content concurrency is 1..50. Video
transcoding is 1..5 and cover-art/package processing 1..50. Index rebuilding
configuration is editable using its verified current limits. Validate these exact fields; do not transfer limits to differently named
job/thread settings. The bundled field metadata records Describe attributes,
subject to value validation; Configure Evaluation is excluded and server-owned manager prerequisite evaluation type changes are rejected.

## Conditional providers

- Questionnaire provider: resolve eligible existing questionnaires when changing
  evaluation or enrollment questionnaire settings.
- HCM hierarchy provider: resolve the selected hierarchy and tree version.
- Artwork library provider: needs a verified supported contract; legacy cover-art learning item IDs are migration references, not a new upload route.
- HCM identity and the Learning-owned REST-backed access check: resolve run-as person and privileges.
- Common lookup provider or metadata-declared lookup resource: resolve exact
  codes for the field's specified lookup type.
- Core ESS: only for separately requested, fully specified process operations.
- Profile options, alert templates, approval rules/tasks, calendar templates (see [Calendar Templates](calendar-templates.md)) and
  search configuration remain with their existing owners. Do not invoke them
  merely because Learning configuration was requested.

If a provider has no supported read contract in the target, identify the affected
setting and required evidence. Do not replace it with a guessed API or ask for a
blanket readiness waiver. Other independently validated changes may be prepared.
