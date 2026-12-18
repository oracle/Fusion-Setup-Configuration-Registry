# Performance Template Section UI labels

Use this reference whenever an answer mentions a Performance Template Section attribute.
This inventory documents the labels and field context for **New Performance Template Section**.
It is a standalone wording reference, not a source of business defaults or native
import mappings.

## Response wording

- Use the exact UI wording, capitalization, punctuation, and singular or plural
  form. Preserve Worker and Manager; for example, keep the **Section Type**
  value **Worker final feedback**, without substituting Employee for Worker.
- Accept synonyms in the user's input, then use the corresponding UI label in
  the response. Preserve literal quotations, source evidence, and record names;
  do not apply global word replacement to their values.
- Qualify repeated labels with their displayed section or item context. For
  example, **Section details > Name** and **Section content > Content Items >
  Name** identify different fields. Keep the label itself unchanged.
- Distinguish section settings, item-processing settings, and fields on an
  individual Content Item. **Section Weight**, **Enable weight**, and **Weight**
  are different labels. **Section Rating Model** and **Performance Rating Model**
  are also different labels.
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

## Section details

The section fields are:

| Exact UI label |
| --- |
| Name |
| Description |
| Comments |
| From Date |
| To Date |
| Status |

**Description** and **Comments** are separate fields. **Active** is a displayed
**Status** value. Resolve dates from the target record or requested configuration.
**Required** below **Name**, **Description**, and **To Date** is
helper text. The **Required** checkboxes documented below are separate controls.

## Section processing

The helper text is **Specify the settings that control section processing.**

| Exact UI label | Context |
| --- | --- |
| Section Type | General field |
| Competencies Section Name | shown with Competencies |
| Synchronized goals section | shown with Performance goals and Development goals |
| Evaluation Type | shown with Performance goals |

Preserve the spelling and case of these **Section Type** values:

| Exact displayed value |
| --- |
| Competencies |
| Performance goals |
| Development goals |
| Overall summary |
| Worker final feedback |
| Manager final feedback |
| Questionnaire |
| Dynamic skills |

**Default** is an **Evaluation Type** value, distinct from the attribute label
and its technical lookup code. Verify available options in the target environment;
this label inventory does not define an exhaustive option list.

### Ratings

| Exact UI label |
| --- |
| Section Rating Model |

### Rating calculations

Keep the heading **Rating calculations** distinct from the item-processing
heading **Ratings and Calculations**.

| Exact UI label |
| --- |
| Calculation Rule for Section |
| Fast Formula Rule |
| Decimal Places |
| Decimal Rounding Rule |
| Mapping Metric |
| Mapping Method |
| Use section weights in calculation |
| Enable manual section rating |
| Require manager justification if manual and calculated ratings are different |

**Use section weights in calculation** is associated with **Overall summary**.

### Comments

| Exact UI label |
| --- |
| Enable section comments |

### Scoring

This group applies to **Section Type** **Questionnaire**:

| Exact UI label |
| --- |
| Enable scoring |
| Include total score in overall summary calculation |

### Weighting

The helper text is **Specify whether to enable section weighting and assign a
section weight and a minimum section weight.**

| Exact UI label |
| --- |
| Weight section |
| Section Weight |
| Section Minimum Weight |

## Item processing

The helper text is **Settings that control the processing of the items.**

| Exact UI label | Context |
| --- | --- |
| Enable items | General field |
| Lock evaluation during goal setting period | Performance goals |

### Skill Development and Skill Type

These groups apply to **Section Type** **Dynamic skills**. Keep each option
under its displayed group:

| Exact UI group label | Exact option label | Control type |
| --- | --- | --- |
| Skill Development | All | Radio option |
| Skill Development | Developing | Radio option |
| Skill Development | Attained | Radio option |
| Skill Type | Role | Checkbox |
| Skill Type | Core | Checkbox |
| Skill Type | Self-added | Checkbox |
| Skill Type | Capability | Checkbox |

### Ratings and Calculations

| Exact UI label | Context |
| --- | --- |
| Rate items | General field |
| Rating Type | General field |
| Enable target performance rating | General field |
| Target Proficiency Level | checkbox |
| Use section rating model for performance rating | General field |
| Performance Rating Model | General field |
| Item Calculation | General field |
| Rate skills | Dynamic skills |
| Display required level | Dynamic skills |

Keep **Rate items** and **Rate skills** as displayed in their respective
contexts. The **Target Proficiency Level** checkbox is distinct from the
**Target Performance Rating** field on a Content Item.

### Comments

| Exact UI label |
| --- |
| Enable item comments |

Keep **Enable item comments**, **Enable section comments**, and the
**Section details > Comments** field distinct.

### Properties

The helper text is **Specify the fields to display or control each item.**

| Exact UI label |
| --- |
| Enable minimum weight |
| Enable weight |
| Required |

## Section content

| Exact UI label |
| --- |
| Populate with competencies using profile |
| Profile Type |
| Use specific content items |

### Content Items

The individual item editor uses these labels:

| Exact UI label | Context |
| --- | --- |
| Name | Content Item selection |
| Description | Item description display |
| Performance Rating Model | Item-level field |
| Target Performance Rating | Item-level field |
| Weight | Item-level field |
| Minimum Weight | Item-level field |
| Required | Item-level checkbox |

Use **Section content > Content Items > Required** for the item checkbox and
**Item processing > Properties > Required** for the earlier checkbox. Likewise,
qualify **Performance Rating Model** with **Content Items** or **Item processing
> Ratings and Calculations** when needed. Selected content-item and rating-model
names are record values, not labels; preserve actual names when reporting them.

## Page actions and messages

The page title is **New Performance Template Section**, with **Cancel** and
**Submit** actions. The Content Item editor has **Cancel** and **Save** actions;
qualify the context when referring to **Cancel**.

Refer to the plus icon in **Content Items** by its location; a text button label
is not established here. **After items are added, you can see them here.** is an
empty-state message, not an attribute.
