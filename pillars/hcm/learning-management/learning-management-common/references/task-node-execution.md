# Learning Task Node Execution

Use this guide for a selected Learning task that has an
`ora-resource/ora_rule_registry.json` graph. A graph describes task-local
validation and evidence flow. It does not authorize a Fusion write.

## Load and readiness gate

1. Read the selected nested `SKILL.md` or flat task Markdown and confirm its
   exact task code, name, supported operation, and approval boundary.
2. Read its registry entry and run the Learning rule reader:

   ```sh
   python3 pillars/hcm/learning-management/learning-management-common/scripts/rule_execution_plan.py \
     --pillar-skill-path <functional-area> --setup-task <exact-task>
   ```
3. Require `status: planned` and `validation.status: ready`. The reader checks
   task identity, graph structure, source anchors, and every Task Nodes row
   against the checked-in registry. It rejects incomplete readiness; it offers
   no runtime override.
4. Read only the selected task's reachable source rows and named resolver
   definitions. For a flat task, filter every shared resource table by both
   Task Code and Task Name. Stop if a required source, resolver, or supported
   execution route is missing or ambiguous.

The local reader validates released artifacts. Updating source rules or
regenerating a registry is a repository maintainer activity; do not repair a
graph during a user run.

## Execute the selected graph

Begin at `start_node`. Confirm each prerequisite succeeded in this run, apply
only the node's owning rule, record sanitized evidence, and follow one declared
transition outcome. If no outcome fits, stop and report the contract gap. End
only at a terminal node.

`reference_lookup` is read-only unless the selected task separately declares a
write route. A mutation also requires that task's exact target, payload or
immutable artifact, current approval, authorized executor, and verification.
Never infer a direct REST write from the graph. Do not replay an uncertain
write; reconcile it with safe reads first.

For each run, retain task identity, request fingerprint, current and completed
nodes, sanitized evidence, unresolved facts, approval and preview fingerprints,
verified effects, and one safe resume action in the declared project workspace.
Do not persist credentials, tokens, sensitive payloads, or protected runtime
material. Report the task code and name, status, completed path, blockers,
verified effects, and next action.
