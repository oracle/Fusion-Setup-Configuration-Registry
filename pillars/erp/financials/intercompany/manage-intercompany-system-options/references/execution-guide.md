# Manage Intercompany System Options Execution Guide

## Scope and Runtime Contracts

Use this guide for `FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS` — Manage
Intercompany System Options. The task provides assisted validation and a handoff
to Data Loader for an update of the existing configuration. Its registry does
not perform an import or authorize a write.

Use the release-visible [Task Hook](../../../../../../core/data-loader/task-hook/SKILL.md)
and its [task rule execution contract](../../../../../../core/data-loader/references/task-rule-registry-execution.md)
for rule resolution and evaluation. Follow the existing
[Intercompany Data Loader handoff](../../references/data-loader-handoff.md)
for captured inputs, ordered results, preview, approval and submission. These
core contracts own generic execution controls; this guide supplies the task
boundary and node-specific handoff requirements.

For an attached CSV, ZIP, PDF, TXT or spreadsheet, complete the
[attached-file intake](file-intake-and-test-guide.md) before selecting a source.
Check the configured environment and active Run Book's actual server binding;
a project folder name or source export environment does not select the target.

## Partial Updates from Requested Values

Use this preparation flow when the user supplies one or a few system-option
values to change instead of a complete supported input file. When the user
provides a complete file, use the normal source-validation and Data Loader
workflow; this partial-update flow does not require an additional export.

1. Confirm the requested options and new values against the selected task and
   target environment. Keep unspecified options unchanged in the prepared
   source; do not infer Reset or treat an omitted value as a request to clear it.
2. Export the current setup values through
   [task-level export](../../../../../../shared/setup-export/task-level-export/SKILL.md)
   for `FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS`, Financials / Intercompany,
   using `--data`. Complete that workflow's identity, privilege, catalog and
   destination checks first. A `--template-only` export contains a template,
   not the current values, and cannot supply this update source. Stop if the
   populated export fails or lacks the required task data.
3. Retain the original populated export unchanged under the active project's
   exports directory. Prepare a separate edited copy under that project,
   recording its relationship to the original and the requested changes.
   Change only the requested values using the actual supported field mappings.
   Preserve all other exported values and the supported package structure,
   members and metadata. Do not guess headers, fabricate identifiers or rebuild
   the package from internal XML names. If a requested edit cannot be expressed
   through the supported package contract, stop with the mapping blocker.
   Surface any required dependent business change for user resolution rather
   than silently changing another option.
4. Start the selected Data Loader workflow with the edited copy as its source.
   Complete source validation and Task Hook evaluation using the workflow's
   captured data, then obtain approval through its normal preview. Do not load
   the unchanged original by mistake or edit the source after capture. Further
   corrections require a new prepared copy and fresh preflight and Task Hook validation.
5. Submit through the approved Data Loader workflow and return its accepted
   initiation report immediately. Retrieve native import status and results only
   after a later explicit status request through Core's declared workflow.
   Report failure or uncertainty through that workflow's diagnostics and
   recovery; do not automatically retry to discover accepted values.

Here, the populated FSM export supplies the current values for preparing the
partial update. References below to avoiding a separate baseline read mean
that no additional current-options API/database lookup or independent runtime
before/after/no-change check is required. They do not prohibit this populated
export or comparison of the original and edited files during preparation.
Exported values are a preparation snapshot, not a concurrency guarantee; native
FSM handling remains authoritative for conflicts and application of the update.

## Required Context and Readiness

1. Load the [task manifest](../SKILL.md), the exact task entry in the
   [compiled registry](../ora-resource/ora_rule_registry.json), and each reachable
   node's source file and heading. Confirm the requested task code and name,
   source artifact, target environment and active project context agree.
   For a partial update supplied as requested values, complete the preparation
   flow above before opening the Data Loader workflow.
2. Enter through the active project workflow and its selected Data Loader
   session. Task Hook resolves the task from the existing task context after
   source validation. Require the returned `taskCode` and `taskName` to match
   this task and `taskValidationStatus` to be `ready`. A resolved plan means
   checks can begin; it does not mean those checks have passed.
3. Require the registry's task readiness to be `ready`. Verify the start node,
   prerequisites, transitions, source anchors and named resolver definitions.
   Stop on missing or inconsistent guidance, an unresolved `TBD`, ambiguous
   identity or unsupported input. Do not repair the graph during execution.
   Any explicit validation waiver must use the owning Task Hook contract,
   retain the failure and waiver reason, and preserve the separate mutation
   approval gate.
4. Inspect the exact immutable artifact before Task Hook approval. Do not modify
   that artifact, reopen original sources during approved submission, fabricate FSM headers, infer outer ZIP members from internal
   XML names, or acquire an additional current-options baseline through a
   separate lookup. Use the populated export for partial-update preparation as
   described above; use the manifest's shared task-export workflow and checks.
   Standard export success alone does not prove import completeness.

Task Hook and the registry provide the runtime plan. Execution does not require
a developer authoring tool. If runtime resolution fails, disclose the blocker
and safe next action rather than substituting a browser, direct API or loader.

## Task Node Flow

Begin at `ICSO.VALIDATE_INPUT`. Follow only the outcome actually observed and
its registry transition. Each node's prerequisites must have passed in the
current run. The table describes the current graph; the selected registry and
its source rules remain authoritative if the package changes.

| Node | Owning source | Required action and evidence | Declared outcomes |
| --- | --- | --- | --- |
| `ICSO.VALIDATE_INPUT` | [Input validation](../ora-resource/ora_input_validation.md) | Validate supplied options, native artifact identity, supported mappings and applicable completeness evidence. Keep omitted, blank and explicit values distinct. | `valid` to `ICSO.RESOLVE_REFERENCES`; `invalid` to `ICSO.ERROR` |
| `ICSO.RESOLVE_REFERENCES` | [Reference lookups](../ora-resource/ora_reference_lookups.md) | Resolve applicable currencies, conversion rate, accounting calendar and default transaction type through the declared core client. Require exact unique matches, complete pagination and required fields. Preserve provenance and distinguish access failure from absence. | `resolved` to `ICSO.DERIVE_DEFAULTS`; `blocked` to `ICSO.ERROR` |
| `ICSO.DERIVE_DEFAULTS` | [Defaulting rules](../ora-resource/ora_defaulting_rules.md) | Evaluate only evidenced conditional derivations; record their source and applicability. Do not infer Reset, fill omitted native options, fabricate identities or overwrite explicit business choices. | `derived` to `ICSO.CHECK_DEPENDENCIES`; `blocked` to `ICSO.ERROR` |
| `ICSO.CHECK_DEPENDENCIES` | [Dependency readiness](../ora-resource/ora_dependency_readiness.md) | Confirm all applicable references and native-source prerequisites have current evidence. Calendar replacement eligibility belongs to native import; do not add a period-status scan. | `ready` to `ICSO.ENFORCE_DESIGN`; `blocked` to `ICSO.ERROR` |
| `ICSO.ENFORCE_DESIGN` | [Design enforcement](../ora-resource/ora_design_enforcement.md) | Apply amount, currency, precision, reference eligibility and update-only rules to captured facts. No create/delete, no independent before/after comparison and no no-change shortcut. | `passed` to `ICSO.READINESS_GATE`; `blocked` to `ICSO.ERROR` |
| `ICSO.READINESS_GATE` | [Error handling and handoff gates](../ora-resource/ora_error_handling.md) | Require applicable source-validation, task-rule, completeness and transformation evidence. Record the Core preflight state; actual live approval follows its preview and remains pending at validation handoff. | `ready` to `ICSO.HANDOFF`; `blocked` to `ICSO.ERROR` |
| `ICSO.HANDOFF` | [Error handling and handoff gates](../ora-resource/ora_error_handling.md) | Return the validation result to the existing Data Loader preview/approval workflow. State that import has not run. | Terminal |
| `ICSO.ERROR` | [Error handling and handoff gates](../ora-resource/ora_error_handling.md) | Classify the failure, preserve sanitized evidence and disclose one safe next action. Do not invent a fallback or retry an uncertain mutation. | `reported` to `RETURN_ISSUES` |
| `RETURN_ISSUES` | [Error handling and handoff gates](../ora-resource/ora_error_handling.md) | Return the blocking issues and safe resume stage. | Terminal; validation is blocked |

The success path contains the first seven nodes. Failure branches enter
`ICSO.ERROR` and end at `RETURN_ISSUES`; do not execute failure handlers merely
because they appear later in sequence. An outcome absent from the graph is a
contract failure and stops the run.

## Evidence, Preview and Import Handoff

Retain node IDs, applicable checks, observed outcomes and sanitized evidence
references during evaluation. Aggregate one `ruleResults` entry per planned
resource in the order returned by Task Hook, using `source`, `status`, `issues`
and `changes`. Retain explicit not-applicable reasons and authorized waivers.
Do not mark an unevaluated check passed.

Rules cannot modify the validated artifact. Corrections require a separate
source, fresh Core preflight and new Task Hook evaluation. Follow the branch
handoff above for persisted preflight, Task Hook preview/approval/archive
verification and the unchanged taskValidationEnvelope used for submission.
Persist only actual Core outputs under the project's prescribed evidence paths;
never manufacture approval material. Changed artifact, target or scope
invalidates earlier approval.

Only the selected Data Loader workflow may submit the approved native source.
Report its actual status and diagnostics; an upload, readiness terminal or
successful HTTP response is not proof that setup was applied. Do not
automatically replay an uncertain import or alter calendar periods to force
acceptance. Reconcile uncertain outcomes through the owning workflow before
considering another submission.

## Failure, Persistence and Resume

Use the classifications and recovery rules in the task's error-handling
resource. On a timeout, report the permitted environment and operation
context, task/job identifier, last status, elapsed wait and declared next-check
path. For failed jobs, preserve available sanitized status/ProcessLog evidence
and partial successes through the owning executor. Do not treat unavailable
evidence as successful validation.

Persist only permitted sanitized validation, artifact references, run history
and token usage under the manifest's project paths. Credentials, tokens,
full sensitive payloads or fabricated approval
material must not enter those records or reusable task files. Native exports
belong in the selected project's exports directory under its workflow policy.

Return the exact task code and name, current or terminal node, validation
status, completed path and outcomes, blocking issues, verified side effects,
one safe next action and resume context. `ICSO.HANDOFF` means ready for the
owning preview/approval workflow, not applied configuration. On resume,
recheck changed evidence and resolve the task again; missing or invalid retained evidence requires
fresh validation and approval.
