# Check-In Template UI labels

Use this reference whenever an answer mentions a Check-In Template attribute.
This inventory documents the labels and field context for **New Check-in
Template**. It is a standalone wording reference, not a source of business
defaults or native import mappings.

## Response wording

- Use the exact UI wording, capitalization, and punctuation. The role labels
  are **Worker** and **Manager**; do not rename Worker to Employee in a setting
  description, table, question, or validation finding.
- Keep repeated controls distinct with their displayed role or section. For
  example, write **Role actions > Worker > Create check-in** or **Worker —
  Enable mark as done**. The qualifier identifies the context; the control
  label itself stays unchanged.
- Accept the user's synonyms during intake, then report the corresponding UI
  label. Preserve literal quotations, source evidence, template names, and
  questionnaire names; do not apply a global word replacement to record values.
- Keep native CSV headers, JSON keys, lookup codes, and code identifiers exact.
  Translate them to UI labels in user-facing explanations. When the user asks
  about a technical mapping, show the UI label alongside its identifier.
- A label is distinct from its value. **Template Type**, for example, is a
  label; **Performance** and **Touchpoints** are displayed values.
- Selection and availability are separate from labels. Use the existing task
  rules and verified target configuration for defaults, dependencies, transport
  mappings, and entitlements.
- If the relevant label or transport mapping is not established, say so and use
  the verified surrounding UI context. Do not invent a label or field name.
- Present previews directly in the response using clear lists or Markdown
  tables as described in [Approval preview](approval-preview.md). Keep exact
  labels and role/section context without recreating UI controls or layout.
  Do not generate an HTML preview file unless explicitly requested.

## Template Type rendering

Use these confirmed rules when explaining field applicability or availability:

| UI control or section | Touchpoints | Performance |
| --- | --- | --- |
| Use in team sync | Shown | Hidden for this Template Type |
| General discussion topics | Shown, disabled | Shown, disabled |
| Suggested discussion topics, including Months | Shown | Touchpoints-only; not shown |
| Suggested actions based on check-in discussion | Shown | Touchpoints-only; not shown |

**General discussion topics** retains its actual selected, unselected, or
unknown value separately from its disabled availability; disabled does not imply
unchecked. Other availability remains dependent on the selected controls and
current target evidence. A false stored flag alone does not establish UI availability.
When **Use in team sync** is selected, verify the applicable Team Sync field
behavior for the target configuration. Do not infer it from ordinary Touchpoints
behavior.

[Oracle's configuration guidance](https://docs.oracle.com/en/cloud/saas/talent-management/faqat/configure-a-touchpoints-check-in-template.html)
identifies the suggested discussion topics and suggested actions as
Touchpoints-only. Keep the exact labels in this reference when Oracle's prose uses
different capitalization or wording. These rendering rules do not add transport
fields or establish business defaults.

## Template details

These controls appear at the top of the form, without a separate section heading.
Control types describe the visible widgets, not their current selection or
editability. A closed select does not always establish whether multiple values
are supported; that limitation is stated below where applicable.

| Exact UI label | Control type | Context |
| --- | --- | --- |
| Template Type | Select one | General field |
| Use in team sync | Checkbox | Shown with Touchpoints; hidden for Performance |
| Name | Text box | General field |
| Default template | Checkbox | General field |
| Comments | Multiline text box | General field |
| Status | Select one | General field |
| From Date | Date picker | General field |
| To Date | Date picker | General field |
| Review Period | Select; single/multiple not verified | General field |
| Manager Types | Select one | General field |
| Specific Manager Types | Select multiple | adjacent field when the Manager Types value is Specific Manager Types |
| Include in performance document | Checkbox | General field |
| Create meeting invite | Checkbox | General field |

## Role actions

The same four labels appear separately under **Manager** and **Worker**.
Preserve both the role and the control label.

| Manager | Worker | Control type for each role |
| --- | --- | --- |
| Create check-in | Create check-in | Checkbox |
| Delete check-in | Delete check-in | Checkbox |
| Close check-in | Close check-in | Checkbox |
| Reopen check-in | Reopen check-in | Checkbox |

## Check-in content

Under **Questionnaire visibility and rules**, the enabling checkbox is
**Questionnaire**. The role-specific controls are:

| Worker | Manager | Control type for each role |
| --- | --- | --- |
| Questionnaire for worker role | Questionnaire for manager role | Select one |
| Allow manager to see worker's questionnaire | Allow worker to see manager's questionnaire | Checkbox |
| Enable mark as done | Enable mark as done | Switch |
| Hide questionnaire from manager until it's marked as done | Hide questionnaire from worker until it's marked as done | Checkbox |

### Discussion topics

| UI subsection | Exact UI label | Control type |
| --- | --- | --- |
| No additional subsection | General discussion topics | Checkbox |
| Goals | Performance goals | Checkbox |
| Goals | Add default discussion topics for performance goals | Checkbox |
| Goals | Development goals | Checkbox |
| Goals | Add default discussion topics for development goals | Checkbox |
| Feedback | Anytime feedback | Checkbox |
| Feedback | Requested feedback | Checkbox |
| Competencies | Talent profile competencies | Checkbox |
| Competencies | Position profile competencies | Checkbox |
| Competencies | Job profile competencies | Checkbox |
| Skills | Skills in Skills Center | Checkbox |
| Suggested discussion topics | Include AI related topics | Checkbox |
| Suggested discussion topics | Include nudges | Checkbox |
| Suggested discussion topics | Include open topics from previous check-in | Checkbox |
| Suggested discussion topics | Months | Text box |

**Months** belongs to **Include open topics from previous check-in**.

## Suggested actions based on check-in discussion

For Touchpoints, this section follows **Discussion topics** and precedes
**Attachments**. Its controls are:

| UI subsection | Exact UI label | Control type |
| --- | --- | --- |
| Goals | Performance goals | Checkbox |
| Goals | Development goals | Checkbox |
| Learning | Learning | Checkbox |

The **Performance goals** and **Development goals** controls here are distinct
from their counterparts under **Discussion topics > Goals**. Resolve their
values from the requested configuration and task rules; verify native transport
mappings before import.

## Other visible sections and actions

Continue in UI order: **Attachments**, **Transcript and audio**, then
**Eligibility profiles**.

| Exact UI section or context | Exact UI label | Control type |
| --- | --- | --- |
| Attachments | Show Attachments | Checkbox |
| Transcript and audio | Upload meeting transcript and audio | Checkbox |
| Transcript and audio | Store transcript in the system | Checkbox |
| Eligibility profiles | Add Eligibility Profile | Button |
| New Check-in Template | Cancel | Button |
| New Check-in Template | Submit | Button |

Visible values include **Performance**, **Touchpoints**, **Inactive**,
**All Review Periods**, **All Manager Types**, and **Specific Manager Types**.
Selected questionnaire and manager-type names are record values, not labels.
**Required** is a field annotation, not a separate attribute.

## Existing technical references for response translation

The existing [defaulting rules](../ora-resource/ora_defaulting_rules.md),
[input contract](../ora-resource/ora_input_validation.md),
[reference lookups](../ora-resource/ora_reference_lookups.md), and
[semantic validator](../scripts/validate_check_in_configuration.py) establish
the technical concepts below. Use the labels in this reference to explain those
concepts. This table does not add CSV columns or replace export verification.

| Existing technical reference | UI label and context to use in responses |
| --- | --- |
| TemplateTypeCode | Template Type |
| TeamSyncFlag | Use in team sync |
| Name | Name |
| Comments | Comments |
| REST Status / verified exported status field | Status; do not invent a StatusCode CSV column |
| DateFrom | From Date |
| DateTo | To Date |
| AllReviewPeriodsFlag and review-period selection | Review Period; All Review Periods is the all-periods value |
| AllManagerTypesCode | Manager Types |
| ManagerTypes | Specific Manager Types |
| IncludeInPerfDocFlag | Include in performance document |
| CalendarInviteFlag | Create meeting invite |
| ManagerCanCreateFlag | Role actions > Manager > Create check-in |
| ManagerCanDeleteFlag | Role actions > Manager > Delete check-in |
| WorkerCanCreateFlag | Role actions > Worker > Create check-in |
| WorkerCanDeleteFlag | Role actions > Worker > Delete check-in |
| QuestionnaireFlag | Questionnaire |
| WorkerQuestionnaireId semantic alias; native QuestionnaireId or WorkerQuestionnaire with WkrQstnrSubscriberCode | Questionnaire for worker role |
| ManagerQuestionnaireId or ManagerQuestionnaire with MgrQstnrSubscriberCode | Questionnaire for manager role |
| MgrCanViewWkrQstnrFlag | Allow manager to see worker's questionnaire |
| WkrCanViewMgrQstnrFlag | Allow worker to see manager's questionnaire |
| ShowMarkAsDoneForWkrQstnrFlag | Worker > Enable mark as done |
| ShowMarkAsDoneForMgrQstnrFlag | Manager > Enable mark as done |
| HideWkrQstnrUntilWkrMarksAsDoneFlag | Hide questionnaire from manager until it's marked as done |
| HideMgrQstnrUntilMgrMarksAsDoneFlag | Hide questionnaire from worker until it's marked as done |
| PerformanceGoalsFlag | Discussion topics > Goals > Performance goals |
| DevelopmentGoalsFlag | Discussion topics > Goals > Development goals |
| AnytimeFeedbackFlag | Anytime feedback |
| RequestedFeedbackFlag | Requested feedback |
| NudgesFlag | Include nudges |
| TopicsPriorCheckInsFlag | Include open topics from previous check-in |
| OpenTopicsNoOfMonths | Months, under Include open topics from previous check-in |

### Mapping boundaries

- **Skills in Skills Center** is the visible label. The task's existing skills
  logic uses verified DevelopedSkillFlag and DevelopingSkillFlag mappings; the
  label alone does not establish a one-to-one mapping for either flag. Separate
  developed/developing UI labels are not established in this reference. Never
  invent an includeSkillFlag CSV column or rename the checkbox to a technical
  field name.
- **General discussion topics** appears in both template types.
  Existing rules mention GeneralDiscussionTopicFlag and DisplayGeneralTopicFlag;
  verify the applicable mapping rather than treating them as interchangeable.
- **Add default discussion topics for performance goals** and **Add default
  discussion topics for development goals** are verified labels. Their native
  mappings to PerfGoalsAutoPopulateFlag or DevGoalsAutoPopulateFlag must be verified.
- **Upload meeting transcript and audio** and **Store transcript in the system**
  are verified labels. They do not establish that AllowTranscriptFlag,
  StoreTranscriptFlag, or ShowConsentForTranscriptFlag implements either control;
  retain the existing distinction between upload and generated capture.
- **Talent profile competencies**, **Position profile competencies**, and
  **Job profile competencies** are separate labels. Generic CompetencyFlag is
  not evidence that all three share one setting.
- The current contract does not establish native mappings for **Default
  template**, **Close check-in**, **Reopen check-in**, **Show Attachments**, or
  **Include AI related topics**. Use their exact UI labels in explanations and
  verify the supported mapping before preparing an import.
- Scoring and other technical controls not listed here have no established UI
  label in this reference. Do not create one by humanizing a code name.

## Response examples

- **Create meeting invite:** Enabled; the required calendar configuration is
  still pending verification.
- **Role actions > Worker > Create check-in:** Enabled.
- **Worker — Enable mark as done:** Enabled.
- **Allow manager to see worker's questionnaire:** Enabled.
- **Discussion topics > Skills > Skills in Skills Center:** Requested;
  prerequisite verification is pending.

These are wording examples, not assertions about a customer's configuration.
