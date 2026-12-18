# Performance Role UI labels

Use this reference whenever an answer mentions a Performance Role attribute.
This inventory documents the labels and field context for **New Performance Role**.
It is a standalone wording reference, not a source of business defaults or native
import mappings.

## Response wording

- Use the exact UI wording, capitalization, punctuation, and singular or plural
  form. Preserve worker, manager, and participant as written in the label; do
  not replace worker with employee or capitalize words inside a label differently.
- Accept synonyms in the user's input, then use the corresponding UI label in
  the response. Preserve literal quotations, source evidence, and record names;
  do not apply global word replacement to their values.
- Keep labels distinct from values: **Role Type** is a label; **Participant**
  and **Manager** are displayed values. Preserve the full checkbox label when
  discussing that setting, including ratings, comments and questionnaires.
- Preserve native CSV headers, JSON keys, lookup codes, and code identifiers in
  technical artifacts. Use verified UI labels in explanations, with the
  identifier alongside the label when discussing a technical mapping. Consult
  the existing [input contract](../ora-resource/ora_input_validation.md) and
  [defaulting rules](../ora-resource/ora_defaulting_rules.md) for technical
  context. UI labels alone do not establish transport mappings.
- If a label or mapping is not established, state the gap and use verified UI
  context. Do not invent a label by expanding a technical identifier.
- Selection and availability are separate from labels. Use existing task rules
  and verified target configuration for defaults, dependencies, and entitlements.

## Attribute labels

The form has no separate section headings on this page.

| Exact UI label | Context |
| --- | --- |
| Name | General field |
| Description | General field |
| Role Type | General field |
| Allow role to view worker, manager and participant ratings, comments and questionnaires | checkbox shown with Role Type set to Participant |
| Default Manager Type | field shown with Role Type set to Manager |
| Status | General field |
| From Date | General field |
| To Date | General field |

The long checkbox text is one label; preserve it in full.
**Default Manager Type** is distinct from **Role Type**. Do not shorten either
label to a generic role or manager setting.

## Values and annotations

**Participant** and **Manager** are **Role Type** values; **Active** is a
**Status** value. Resolve selected values and dates from the target record or
requested configuration. This inventory does not define exhaustive option lists
or configuration defaults.

**Required** beneath **Name** and **Default Manager Type** is field helper text,
not a separate attribute or checkbox.

## Page title and actions

The page title is **New Performance Role**, with **Cancel** and **Submit**
actions. These are page text and actions, not configuration attributes.
