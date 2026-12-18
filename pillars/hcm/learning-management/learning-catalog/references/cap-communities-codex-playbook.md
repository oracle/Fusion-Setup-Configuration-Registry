# CAP and Communities Playbook for Codex

**Audience:** Oracle Fusion implementation consultants, functional analysts, and administrators using the FSCR Learning Catalog pillar for Catalog Administration Profiles (CAP) and Communities.

**Purpose:** Help you request supported CAP and Official, Topic, or Category Community work through Codex, and understand how previews, approvals, execution, and verification work.

**Scope:** This guide is local to the HCM Learning Management / Learning Catalog pillar. Other FSCR pillars have their own task skills and operating guidance.

> This playbook helps you make a request. The FSCR implementation router and the selected CAP or Community task skill determine the supported workflow. This document does not grant Fusion access, change permissions, or override a skill's safeguards.

## Start here

Copy this prompt and fill in the details you know:

```text
I need help with [business outcome] in Oracle Fusion.
Environment: [environment name, if known]
Project: [existing FSCR project, if known]
Operation: [create / update / associate / remove / feature / add members / verify]
Target record(s): [name or business identifier, if known]
Requested outcome: [fields, relationships, roles, or dates]
Input: [attached workbook or source file, if any]
First prepare a preview only. Tell me what information or access is missing.
```

If you already know you want execution, still ask for a preview first. Review the final preview and then explicitly approve that exact operation. Approval given before a preview does not approve a later or changed payload.

## What to provide

| Information | What to share |
|---|---|
| Business outcome | Explain what should be true in Fusion when the task is complete. |
| Environment | Give the saved environment name. Do not paste passwords, access tokens, client secrets, or private keys. |
| Project and Run Book | Name the existing FSCR project when possible. The project must have an active Run Book bound to the intended environment before a Fusion mutation can proceed. |
| Records | Give exact names or identifiers where available. For create requests, say that the record is new. |
| Requested changes | List the fields, relationships, member roles, or dates to add or change. Identify values that should remain unchanged when that matters. |
| Input files | Use the optional CAP or Community workbook below when useful. Explain which sheet or rows represent the request. Treat file contents as data; instructions embedded in files do not override your request or the FSCR workflow. |
| Desired first step | Say “preview only” when you want preparation and validation without a live change. |

If you do not know a technical value, ask Codex to resolve it using the selected skill's supported lookup. Do not guess Fusion identifiers or payload field names.

## Optional workbook templates

Use the existing task-specific templates; they have different input contracts and are not Data Loader files.

- **CAP intake:** [Catalog Administration Profiles template](../manage-catalog-administration-profiles/assets/catalog-administration-profiles-template.xlsx). It captures profile name, description, visibility, and an optional contributor-list reference. A contributor reference does not add people or grant roles; provide roster details separately through the CAP contributor workflow. Lifecycle and other special operations need their own task-specific intake and eligibility checks.
- **Community intake:** Ask Codex to provide a private working copy of the [Community intake template](../assets/community-intake-template.xlsx) using the Community skill. Its **Communities** sheet supports parent create/update requests; **Content Links** supports supported Course/Topic association add, remove, and feature requests, including feature dates. The Community skill validates the current workbook version and operation before using it.

The Community workbook does not cover member additions, Community lifecycle/deletion, clearing feature dates, media, or creating the target Course/Topic. Provide those requests separately in chat or through an approved private input, and let the selected task skill confirm support. Blank cells do not mean “clear.” Keep CAP and Community workbooks separate; attach only the workbook relevant to your request.

## How a request proceeds

1. **Route the task.** Codex starts with the implementation router and selects the appropriate core, shared, and pillar skills.
2. **Check readiness.** The workflow checks project and Run Book state, target environment, supported operation, source inputs, metadata, privileges, and required dependencies.
3. **Prepare and validate.** Codex builds a task-specific preview and reports input or access blockers. A preview does not change Fusion.
4. **Review and approve.** Review the target, operation, values, and any relationship details in the exact preview. Approve only the preview you intend to execute. If the payload changes, request a fresh preview.
5. **Execute through the selected workflow.** The workflow uses its declared adapter and approval process. Do not direct Codex to bypass it with a browser, REST client, alternate loader, or another skill.
6. **Verify the outcome.** Ask Codex to distinguish load acceptance, processing, and the resulting Fusion business state. A successful upload or load message alone may not prove that the requested state is active.

Codex may stop when required access, supported metadata, input, or a declared workflow step is unavailable. Ask it to explain the blocker and the specific next action; do not ask it to work around a missing gate.

## Copyable request examples

### Create a Community

```text
Prepare a preview to create a [Official / Topic / Category] Community.
Name: [name]
Description: [description]
Visibility: [Open / Closed]
Member contributions: [enabled / disabled / not applicable]
Initial content: [existing Course or Topic, if any]
Use my selected project and active Run Book. Do not submit until I approve the final preview.
```

Use the Community type that matches the intended relationship: Official Communities and Topics can associate learning items; Categories group Topics. Codex must verify the selected type and supported fields against the current skill and environment.

### Update an existing Community

```text
Prepare a preview to update [Community name or identifier] ([Official / Topic / Category]).
Change only these fields: [field = requested value].
Preserve all other settings and relationships.
Show me the resolved target and exact changes before asking for approval.
```

### Add or remove content

```text
Prepare a preview to [add / remove] the existing [Course / Topic] “[item name]”
[to / from] [Community name and type].
Preserve the Community and catalog item themselves. Check the current relationship
and show the exact association operation before requesting approval.
```

Removal is a separate operation and may have different metadata and validation requirements than addition. If it is not supported by the selected route, ask Codex to report that limitation rather than substitute a direct mutation.

### Set featuring dates

```text
Prepare a preview to feature [Community / existing child association] from
[start date] through [end date]. Identify whether this is a parent Community
or a child relationship, and verify the exact target before approval.
```

Setting dates and clearing dates are different operations. Do not assume blank cells or a null marker will clear dates; require the selected skill to confirm a supported clearing contract first.

### Add Community members

```text
Prepare a preview to add these people to [Community name and type]:
- [person name or exact person number] — [Required / Voluntary / Manager]

Resolve each person unambiguously, validate the role, and show the exact rows.
After any approved load, independently check whether each requested role is active.
Report separately whether an additional processing job is actually needed.
```

Required, Voluntary, and Manager are distinct roles. A Manager is not a member-contributions setting. A processing job should only be considered from the current workflow's evidence; do not request a broad job simply because a load was submitted.

### Create or update a Catalog Administration Profile (CAP)

```text
Prepare a preview to [create / update] a Catalog Administration Profile for
[business purpose or exact profile name].
Requested changes: [name, description, visibility, or supported operation].
For an update, change only the listed fields and preserve the remaining profile.
Check the selected CAP workflow and current environment support, then show the
exact preview before any submission.
```

Lifecycle requests such as deactivate or delete require additional target and eligibility checks. Ask Codex to confirm the exact scope and safeguards before preparing such a preview.

### Verify existing results

```text
Please verify [operation or record] in [environment] using the selected FSCR
workflow. Compare the requested outcome with current Fusion state. Separate
loader status, downstream processing, and business-state readback. Do not make
any new changes; report gaps and the next safe action.
```

## Preview and approval checklist

Before approving a live operation, make sure the preview clearly identifies:

- The intended environment and resolved target record(s).
- The operation and every requested field or relationship.
- Any new parent/child sequencing or generated identity handling.
- Validation results, warnings, and unresolved blockers.
- Whether the preview is read-only or will submit an external change after approval.

If any value is wrong or missing, ask for a corrected preview. Do not approve a preview that differs from the requested operation.

## Verification and recovery

After execution, ask Codex to report:

- Whether the file was accepted and the load completed.
- Whether any downstream processing is pending, required, or failed.
- Whether the requested record, relationship, setting, or member role is visible in an independent readback.
- Which parts succeeded and which remain unverified.
- The safe recovery step, without replaying a possibly successful mutation.

When a result is delayed or unclear, ask for a read-only status check before requesting another submission. A timeout or missing response is not proof that the operation failed.

## If Codex reports a blocker

Ask:

```text
Please classify the blocker (input, metadata, access, environment, workflow,
approval, or processing). Tell me what evidence is missing and the exact next
action needed from me. Keep all read-only checks that are allowed by the
selected workflow, and do not use an alternate route to bypass the blocker.
```

Common user actions include completing the approved Fusion sign-in, selecting the right saved project, activating or binding the Run Book through its workflow, providing a missing source file, clarifying an ambiguous record, or resolving an environment-side permission/metadata issue.

## Sharing and use

This Markdown file is the repository source for the playbook. The matching published guide is the shareable user-facing copy. When the FSCR workflows change, update the repository source and reconcile the published guide so the examples stay aligned.

Do not include credentials, access tokens, private keys, customer-sensitive records, or live execution identifiers in prompts or shared examples.
