# Performance Document Type UI labels

Use this reference whenever an answer mentions a Performance Document Type attribute.
This inventory documents the labels and field context for **New Performance Document Type**.
It is a standalone wording reference, not a source of business defaults or native
import mappings.

## Response wording

- Use the exact UI wording, capitalization, punctuation, and singular or plural
  form. For example, refer to **From Date** and **To Date** with those labels
  rather than replacing them with start date and end date.
- Accept synonyms in the user's input, then use the corresponding UI label in
  the response. Preserve literal quotations, source evidence, and record names;
  do not apply global word replacement to their values.
- Keep labels distinct from values: **Status** is a label and **Active** is a
  displayed value.
- Preserve native CSV headers, JSON keys, lookup codes, and code identifiers in
  technical artifacts. Use verified UI labels in explanations, with the
  identifier alongside the label when discussing a technical mapping. Consult
  the existing [input contract](../ora-resource/ora_input_validation.md) and
  [defaulting rules](../ora-resource/ora_defaulting_rules.md) for technical
  context. UI labels alone do not establish transport mappings.
- If a label or mapping is not established, state the gap and use verified UI
  context. Do not invent a label by expanding a technical identifier.
- Resolve values from existing task rules and verified target configuration;
  labels do not establish defaults or dependency rules.

## Attribute labels

These five fields have no separate section headings:

| Exact UI label |
| --- |
| Name |
| Description |
| Status |
| From Date |
| To Date |

## Values and annotations

**Active** is a **Status** value. Resolve selected values and dates from the
target record or requested configuration. This inventory does not define the
full **Status** option list or configuration defaults. **Required** below
**Name** is helper text, not a separate attribute or checkbox.

## Page title and actions

The page title is **New Performance Document Type**. **Cancel** and **Submit**
are action buttons, not configuration attributes.
