# Performance Process Flow UI labels

Use this reference whenever an answer mentions a Performance Process Flow attribute.
This inventory documents the labels and field context for **New Performance Process Flow**.
It is a standalone wording reference, not a source of business defaults or native
import mappings.

## Response wording

- Use the exact UI wording, capitalization, punctuation, and singular or plural
  form. Keep **Worker**, **Manager**, and **Participant** as shown; do not
  substitute Employee for Worker in setting descriptions, questions, or findings.
- Accept synonyms in the user's input, then use the corresponding UI label in
  the response. Preserve literal quotations, source evidence, and record names;
  do not apply global word replacement to their values.
- Distinguish a control label from a task name or field value. For example,
  **Include manager evaluation of worker task** is a checkbox label;
  **Manager Evaluation of Workers** is a displayed task name.
- Use the displayed section as context when needed, while leaving the label
  itself unchanged. Keep **Worker must acknowledge document** separate from
  **Worker must acknowledge review meeting**.
- Preserve native CSV headers, JSON keys, lookup codes, and code identifiers in
  technical artifacts. In explanations, use their verified UI labels; include
  the identifier alongside the label when the question concerns the mapping.
  Consult the existing [input contract](../ora-resource/ora_input_validation.md)
  and [defaulting rules](../ora-resource/ora_defaulting_rules.md) for technical
  context. UI labels alone do not establish transport mappings.
- If a label or mapping is not established, state the gap and use verified UI
  context. Do not invent a label by expanding a technical identifier.
- Selection and availability are separate from labels. Use existing task rules
  and verified target configuration for defaults, dependencies, and entitlements.

## General attributes

These general controls have no separate section heading:

| Exact UI label |
| --- |
| Name |
| Comments |
| Status |
| From Date |
| To Date |

**Active** is a **Status** value. Resolve dates from the target record or
requested configuration. **Required** is helper text beneath **Name** and
**To Date**, not a separate attribute.

## Evaluation preparation

| Exact UI label |
| --- |
| Include task to prepare for evaluation |
| Manager can prepare for evaluation |
| Worker can prepare for evaluation |
| Manager can complete evaluation preparation task |
| Worker can complete evaluation preparation task |

## Worker Self-Evaluation and Manager Evaluation

| Exact UI label |
| --- |
| Include worker self-evaluation task |
| Include manager evaluation of worker task |
| Don't allow additional edit of manager evaluation task when completed |
| Include Talent Review Calibration |
| Evaluation tasks can be performed concurrently |

## Participant feedback

| Exact UI label |
| --- |
| Include manage participant feedback task |
| Manager can select participant |
| Manager can add questions |
| Manager can track participants |
| Manager can reopen submitted feedback |
| Participant can reopen submitted feedback |
| Worker can select participants |
| Worker can add questions |
| Worker can request feedback |
| Worker can track participant feedback status |
| Worker can view feedback before evaluations are complete |
| Worker can reopen submitted feedback |

Preserve the singular **participant** in **Manager can select participant**
and the plural **participants** in **Worker can select participants**.

## Approval, Review and Meetings

| Exact UI label |
| --- |
| Include approval processing task |
| Include second approval processing task |
| Automatically submit approvals when preceding task is completed |
| Include manager document sharing task |
| Don't let the worker see the performance document before it's shared |
| Allow document sharing task to be locked for calibration |
| Worker must acknowledge document |
| Include review meeting task |
| Create meeting invite |
| Worker must acknowledge review meeting |
| Include worker provide final feedback task |
| Include manager provide final feedback task |

## Task table

The column labels are **Task**, **Sequence Number**, **Task Name for Manager
Role**, and **Task Name for Worker Role**.

Task names include:

- Prepare for Evaluation
- Worker Self-Evaluation
- Manager Evaluation of Workers
- Manage Participant Feedback
- First Approval
- Second Approval
- Share Performance Document
- Confirm Review Meeting Held
- Provide Final Feedback

Use actual record values for sequence numbers and role-specific task names.
This inventory does not require every task, impose a sequence, or override
custom task names. **Include review meeting task** is a control label and
**Confirm Review Meeting Held** is a task name; they are not interchangeable.

## Page actions and messages

The page title is **New Performance Process Flow**, with **Cancel** and
**Submit** actions. **We couldn't find any matches.** is an empty-task-table
message. These are page text and actions, not configuration attributes.
