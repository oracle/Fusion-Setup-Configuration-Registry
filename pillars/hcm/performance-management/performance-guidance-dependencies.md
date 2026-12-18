# Performance guidance dependency planning

Use this reference for the consuming tasks Performance Templates
(HRA_MANAGE_PERFORMANCE_TEMPLATES), Performance Template Sections
(HRA_MANAGE_SECTIONS) and Performance Process Flows
(HRA_MANAGE_PROCESS_FLOW_DEFINITIONS). Document Types and Roles remain reusable
providers; do not add reverse dependencies on their consuming templates.

## Planning versus readiness

Use [Task Dependency Resolver](../../../shared/implementation-planning/task-dependency-resolver/SKILL.md)
for cross-task sequencing with the published [HCM dependency graph](../../../knowledge/dependency-graphs/hcm-dependency-graph.json).
The pillar-local dependency input below is not published to that graph or
automatically discovered by the resolver. Do not claim its proposed enrichment
has been applied. The existing catalog-first workflow and graph-gap diagnostics
remain authoritative until a separately authorized graph-owner change.
Release/FSM occurrences remain the sequence baseline;
effective-catalog task code, name, offering, functional area and stable task-list
item identity remain authoritative. Never replace CUSTOM_CONFIGURE_RULES or
CUSTOM_CONFIGURE_TASK with the different ORA_PER_MANAGE_APPROVAL_TRANSACTIONS
task merely because an older graph uses that identity.

Select owner work from the approved design and explicit requested creation or
configuration scope before graph enrichment. A reference already satisfied by
existing setup does not queue its creation task. Graph dependsOn relationships
are ordering information between selected tasks, not feature enablement or
requirements to run all listed tasks. Do not pull out-of-scope providers into a
sequence. If a graph cannot map an exact effective task or occurrence, diagnose
and skip only that enrichment; never guess a provider task, erase the catalog
baseline, or treat graph ordering as actual-reference verification.

Task-local Dependency Rules own applicability and readiness. Run their declared
reference checks for each actual selected identity even after an owner reports
completion. Keep questionnaire/eligibility period associations and role/section
associations in the template's parent-child graph, not as invented setup tasks.

## Dependency intent

| Kind | Permitted action | Boundary |
|---|---|---|
| Reference resolution | Resolve existing setup through its declared read contract | Require one exact identity, active/usable state and applicable date coverage; no fuzzy substitution or creation on zero matches |
| Prerequisite creation | Return missing setup to the owner only when creation is explicitly requested | Owner duplicate checks, supported operation, preview and existing approval apply; consumer approval is not provider approval |
| Configuration delegation | Route an explicitly requested setting/association change to its owner | Preserve existing values and unrelated setup; a downstream consumer is not enabled merely by being listed |
| Profile-option check | Read the applicable effective value for the exact target/session | Configured value or successful earlier task is insufficient; never enable a profile as a side effect of checking it |

Skip inapplicable branches before requesting evidence. Unknown applicability
requires the missing design decision, not automatic enablement. Report missing,
ambiguous, inactive, ineffective, incomplete and unsupported separately. Preserve
dependency ID, source/version, task identity and catalog occurrence, applicability,
target/release, selected business key, verification time, evidence reference,
result and next owning action using the existing sanitized project run records.
Never persist secrets or raw customer payloads. A partial lookup is not absence.

## Source provenance

The 2026-10-23 user-requested conditional relationships refine PMDOC02-PMDOC10;
the public Oracle source links remain at their single owning definitions in the
five task design resources, with source applicability in the
[task product references](performance-product-guidance.md). This is PM
implementation guidance, not Oracle approval of the draft practices.
Existing task-local resolvers and provider
contracts establish execution capability; documentation or a graph edge does not.

The proposed graph input is [performance-guidance-dependencies.json](performance-guidance-dependencies.json)
alongside this file, kept within Performance Management ownership.
It preserves a catalog snapshot and adds task-code ordering for selected owner
work. Before validation or a separately authorized graph-owner publication, run
[prepare_guidance_dependencies.py](performance-template/performance-templates/scripts/prepare_guidance_dependencies.py)
to print a candidate bound to the checkout's effective catalog. The helper
requires exactly one task in each recorded offering/functional-area context,
refreshes occurrence names, sequences and catalog hashes, and preserves the
selected context, dependency intent and call order. Missing or ambiguous matches
fail closed. It writes no files and publishes nothing; use its JSON output as
the existing graph manager's input rather than importing the snapshot directly.
This preparation accommodates catalog refreshes between development and
integration branches without changing the shared catalogs.
Its provenance identifies conditional readiness separately;
the graph does not evaluate those conditions. The consuming manifests and
task-local readiness rules apply independently of publication. Do not edit
knowledge/ or publish this input as part of a Performance Management-only change.
Any publication needs separate authorization and graph-owner review using the
existing manager; do not substitute this partial input for the shared graph.
Retain unresolved graph mappings as diagnostics, not fabricated task identities.

Offline validation uses the prepared candidate with the existing dependency-graph
manager's validate and update --dry-run modes. Keep --dry-run on the update command; its output describes
a candidate merge, not published dependencies or live Fusion readiness. The
pillar-local dependency tests verify that the candidate preserves unrelated
nodes and edges and that preview leaves the shared graph unchanged.
