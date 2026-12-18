# Configuration input validation

Apply [availability and intake](../../references/availability-and-intake.md). Exclude Configure Evaluation and server-owned manager prerequisite evaluation type changes. Offer every remaining cataloged property as editable; validate live types, lookup codes, references and dependent values.

## Calendar Templates branch

Read-only/help intent returns existing selected bodies through LCD.REFERENCES guidance without entering a load. Only an explicit edit proceeds to mutation validation.

Dispatch captured sections by their registered top-level business object before applying the tables below. **Calendar Templates** (`wlfCalendarEventTemplates`) belongs to this same Configure Learning Defaults task. For that branch, use [Calendar Templates](../../references/calendar-templates.md), not configKeyId, singleton fields.json or prepare_combined. Require existing EventTemplateId and metadata-discovered translation keys; update only selected TemplateBodyPlainString/TemplateBodyRichString values. Preserve EventTemplateCode, EventTemplateType, Language and SourceLang identities. Reject create/delete, unknown fields and unrelated writes. Resolve recipient/language/format and row provenance; identical duplicates consolidate, conflicting targets block. Omitted/blank bodies preserve; explicit clear requires supported semantics. Empty delta needs no load. The singleton rules below apply only to learningConfigurations.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Identity and operation | Require update of an existing configKeyId; no create/delete; preserve discovered item key separately | Every change | |
| Field ownership | Partition captured fields using prepare_combined; validate this task's partition against references/fields.json; reject unknown or ambiguous fields. A sibling partition requires the coordinated validation node before the execution gate | Every supplied field | |
| Sparse values | Omitted or blank spreadsheet cells mean unchanged; explicit clearing requires current nullable metadata and explicit user intent; do not synthesize null | Every change | |
| Types and choices | Use current wire types, length limits and exact live lookup codes; normalize yes/no only for YES_NO fields | Every change | |
| Conflicts | Collapse identical repeated intent with provenance; conflicting values need one targeted clarification | Repeated settings | |
| Known schema discrepancy | catalogLearnerPrerequisiteAssignmentsEnabled uses string YES_NO: map Yes/No to Y/N and reject Boolean/numeric/internal persistence values | That field only | |
| Local delta | Run the sparse-delta validator against the matching baseline; an empty delta is unchanged and requires no load | Every update | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCD.INPUT | step | 1 | validate_input | pass->LCD.REFERENCES;fail->RETURN_ISSUES | none | stop | Selected configuration update |
