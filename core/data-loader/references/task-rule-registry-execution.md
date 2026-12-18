# Task Rule Registry Execution

Use this guide after Task Hook's `data-load` route, or `resolve-task-rules`, selects a task. The registry controls
flow; its `ora_*.md` source contains the rule details. Do not infer an order
from Markdown headings or execute all nodes merely by sequence.

## Localization handoff

Read the selected task skill before validation. Run Book creation and task mapping
do not supply localization scope. At execution time the LLM resolves scope from
the current request, task data or a documented authorized lookup, then verifies
it against authoritative legislation and the task's declared scope mappings.
Do not infer legislation from an LDG name, UI language or a bank address.
If the task declares `scope_overlays`, pass the resolved exact label with `--scope`
to Task Hook `data-load` or Task Validator `resolve-task-rules`. Supply the same
`scope` in the Task Hook `build-data-load-preview` JSON input for that execution. Do not edit the persisted task context or reuse a historic
context.scope. Missing, ambiguous or conflicting evidence requires clarification
before country rules or preview. If scope changes, repeat validation and build a new preview and approval;
the old preview and approval cannot be reused for another scope.
Verify the exact declared mapping and overlay identity. A country folder alone does not select
or authorize that scope. Missing, ambiguous or inconsistent scope guidance blocks
validation; do not silently use base-only rules for a localized task.

For a plan with `scope`, read `scopeSkillPath` and every complete file listed in
`resourceLayers[].sourcePaths`, in base-then-country order. These are source paths,
including supporting lookup, defaulting and error-handling files. Python lists
paths and uses the authored registry workflow graph; it does not open or parse
the resource Markdown, extract business checks, or evaluate input data.

The LLM interprets the full files and applies their explicit `Rule Key`, `Task Node`,
`Operation`, `Replaces` and source-reference instructions. Retain independent base
checks; replace only the named base rule and apply only selected-country additions.
Never apply a sibling country's rules or execute the superseded base check.
Perform the checks and authorized lookups using the complete supporting context.
Confirm that source workflow instructions match the selected registry graph;
stop on inconsistent or incomplete guidance. The v4 snapshot's inline content and
fingerprints are authoring artifacts, not the runtime source-reading mechanism.

Keep the existing ordered, file-level `ruleResults`: one result per planned logical
resource in `ruleResources`, evaluating its base and country files together.
Keep the existing file-based preview, approval and archive-verification flow.
The preview and approval must carry the same selected scope. Keep the existing
archive SHA-256 and Run Book checks, and pass the returned verified envelope
unchanged to Data Loader. Localized guidance must be complete;
scoped registry readiness cannot be waived with `--allow-readiness-override`.


1. Read the returned `registryPath`, select the exact task, confirm its
   `readiness.status` is `ready`, and begin at `start_node`. A registry with
   missing Task Node references or other readiness blockers must not resolve
   into a rule plan.
2. Before executing a node, confirm each `prerequisite` passed and evaluate
   `applies_when`. Use only a declared outcome; never invent a transition.
3. Read the node's `source.file` and anchor, then execute its `action_type`:
   - `validate_input`: validate task data and the prepared load.
   - `resolve_dependency`: confirm the required dependency.
   - `reference_lookup`: perform only its declared read-only lookup, apply its
     match rule, save mapped values, and fail on no or ambiguous match.
   - `apply_default`: set only an unset value according to the rule.
   - `design_enforcement`: evaluate the stated policy against task state.
   - `error_handler`, `execution_gate`, or `evaluate_result`: apply the
     source-defined condition and result.
   - `terminal`: stop and return its outcome.
4. Record the node ID, evidence, change or output, and declared outcome. Follow
   exactly `transitions[outcome]`; a failure route or stop condition blocks the
   load unless the user explicitly waives that evaluated validation. For a user
   waiver, retain the failure evidence and record the affected rule resource as
   `status: "overridden"`, with an issue that identifies the user's waiver and
   reason. This may be used for any task-rule validation, including input,
   lookup, design-enforcement, and payload-contract rules. It does not alter the
   registry transition graph, erase the finding, or replace the separate
   approval required for a state-changing operation.
5. Aggregate evidence into one ordered `ruleResults` item per planned resource,
   with `source`, `status`, `issues`, and `changes`, before
   `build-task-preview`.

## Fusion GET Routing

Task Validation may perform a declared read-only Fusion `GET` when its selected
rule node requires it. Separately, when the user requests a read or query for
the selected task, the LLM may perform any declared read-only Fusion `GET` from
that task's `ora-resource` rules. This includes `reference_lookup` nodes and
declared GET operations in task REST-execution rules. In either case, route the
request through `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py`.
Use only the request path, query values, requested fields, and match behavior
documented by the selected task rule. If those declared lookups do not answer a
user-requested read query, the LLM may perform an additional read-only Fusion
`GET` through the same client. It must use a documented or otherwise confirmed
Fusion API contract; do not guess an unsupported endpoint, parameter, field, or
request method. Never bypass the shared client with a direct Fusion call.

For requests to `dataLoaderBusinessObjects`, `dataLoaderDataSets`, or
`dataSetErrors`, pass `--header REST-Framework-Version=9` on every delegated
client invocation. This includes their Describe, finder, child-resource, action,
and pagination requests, for both `latest` and versioned resource URLs, and
every retry permitted by the existing policy. This header requirement does not
authorize additional operations or retries.

`resolve-task-rules` is the gate. For an unscoped task, a user may explicitly waive a task-validation
failure, including missing or incomplete registry readiness, by using
`--allow-readiness-override`. The resulting preview must include an overridden
resource with the original failure evidence and the user's waiver reason; do not
silently parse around the error or omit it from the approval artifact.
