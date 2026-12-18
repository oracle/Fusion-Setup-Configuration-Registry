# Select project, product and entry mode

Part of the [shared SRC skill](../../SKILL.md). Load this step only when selected
by that flow. Script paths beginning with `scripts/` are relative to the skill;
full `pillars/...` commands run from the repository root.
Follow [the review and confirmation contract](workbook-review.md) for user interaction.

**Inputs:** Implementation objective, project and originating FSM task; selected workflow profile and template.

**Outputs / exit evidence:** Preserved task/workflow identity and selected product resources.

## Requirements at selection

Before continuing to policy intake, preparation or live execution, resolve the
workflow and originating FSM task, then load its `securityRequirements` and
[shared execution security](../manage-workflow-rules-security.md). Display directly
in chat the product task's seeded role name/code, each associated configuration
privilege name/code, and the option to provision an approved custom role containing
those privileges instead. Do not impose the Financials seeded role on Projects.

Also display every shared Read/Create/Update BOSS permission group, the
`oraErpCoreWorkflows` module, the `AllRowsAllFields` security view for every group,
and that no Delete policy is required. Product
configuration access comes from the selected task's security reference; technical
execution access comes from the common security reference. Do not infer additional
grants from task titles, example roles or another workflow's metadata.

Ask the customer to confirm the role or configuration privileges and BOSS
policies together with exact ZIP deployment approval. Wait for confirmation
before dispatch. On a downstream error, preserve the original failure and
present the same requirements as possible checks.

A link, tool output or generic permissions summary does not replace the display
in chat. Reuse a complete prior display while the selected task/workflow/security
source is unchanged; display changed requirements before advancing.

Present the [complete requirements checklist](../task-requirements.md) before
policy intake or preparation. Expand it with the selected product enablement
details, reuse known inputs, and identify missing inputs and known non-access
capability gaps. The security requirements do not add an evidence gate.

For Excel preparation, open the staged copy directly if Excel is closed. Inspect
only an already-running session before asking to save/close an actual unrelated
workbook. Keep isolation checks; never create a blank workbook as a readiness
probe, close consumer files, or add a routine readiness confirmation. Explain
file-access, macro and import-success prompts once and honor agreed assisted handling.
List later execution checks
now without running them early. On resume, show only changes. Technical
verification stays owned by this session; the checklist is not an administrator
sign-off request and does not establish readiness.

## Default environment

Use the Fusion environment already configured in `core/auth/fusionEnv.properties`
unless the consumer explicitly chooses another target for this run. Resolve the
name and base URL through the declared core helpers; display only the environment
name and sanitized HTTPS origin, never dump properties or credentials. Announce:
"I will use the configured environment <name> (<origin>). Tell me explicitly if
you want a different environment." Do not ask the consumer to select or confirm
that default. Continue with local preparation under its existing authorization.

Missing/invalid configuration or conflict with persisted project/run identity
requires clarification. Do not silently change a bound run, enroll/replace trust,
or edit configuration. An explicit environment change invalidates affected target
checks/approvals and must follow the declared context/authentication workflow.
Name the resolved environment and replacement scope at spreadsheet review and
when requesting approval of the exact ZIP deployment.

## Context and product resources

Begin with the [full-replacement notice](../../SKILL.md#full-replacement-tell-the-user-at-entry),
including for an existing ZIP or a resumed flow whose replacement scope has not
been established. Explain that applying the supplied rules replaces all existing
rules for the selected workflow; omitted rules are not preserved automatically.
Treat supplied rules as the complete replacement unless explicitly described as
a delta or incomplete draft. Do not ask full-versus-partial replacement. Only an
explicitly incomplete/delta request needs the complete desired configuration;
do not retrieve existing rules to fill omissions.
Record the supplied replacement scope during normal intake; do not ask for a
second approval solely to acknowledge this notice.

Enter implementation through `router.implementation-router`, select the project
and originating FSM task, then select the exact workflow from the
[supported workflow directory](../supported-workflows.md). Match the objective
and supplied template identity; resolve ambiguity before product interpretation.
Load the chosen entry's profile, reference root and policy semantics. Preserve
its `fsmTaskCode` and `workflowName` through all stages; there is no default
product profile. An unlisted workflow requires onboarding with
[the contribution template](../product-input-template.json), not substitution
of another product's references.
Use the [product onboarding checklist](../product-onboarding.md) to
distinguish product-owned semantics from metadata extracted from the template.

For guidance, load only relevant sections of [spreadsheet setup](../spreadsheet-rule-setup.md).
Use the selected entry's template contract, enablement guidance and acceptance
cases. Load its dictionaries, associations, flexfields and dependent objects only
as required by the policy. Record the selected profile path, reference root,
workflow code and template identity in the run evidence. On resume, verify that
the saved selection still matches; do not silently switch product or template.
Local interpretation does not require a tenant. The session binds exact plans
to the target and bundled contracts, reviews the complete supplied configuration,
and performs normal adapter checks at the owning live stages. No external
checkout or user certification of configured contracts is required.

An explicit request to resolve policy names may select
[registered read-only reference resolution](reference-resolution.md) before
JSON preparation. This exception permits only those declared GETs, not upload
or other exploratory API work. Preserve unresolved or failed binding evidence.

For the normal Invoice Approval policy flow, the product profile's
`seededTemplates` directory and `basicTemplate` declaration supply the template
automatically. `intake` and `prepare` select that maintained Basic Template when
`--template` is omitted. No release/version negotiation is required.
An explicit template remains an override. `prepare` records `templatePath` and
its hash; later native stages reuse that pinned source even if a newer bundled
template appears. Resolve the current Mac/Windows host internally. Reuse known
project/environment context rather than prompting for template paths, host,
workflow IDs or technical resource names.

`intake` also emits `template-selection.json`. When preparing from an existing
intake, pass its pinned path internally as `--template` and check the saved hash;
do not silently reselect a newer file midway through policy interpretation.

## Continue

Offer manual template-copy preparation or SOP-assisted preparation. For manual
preparation, list templates, deliver a fresh selected copy and persist its
workflow/task context. Wait for the user's generated ZIP, then use
[rule-upload entry](rule-upload-entry.md). For an SOP, continue to
[document-to-JSON conversion](doc-to-json.md). All import, review and generation
operations use copies; seeded files are immutable sources. Read
[persistence and recovery](persistence-and-recovery.md) before durable or live steps.
