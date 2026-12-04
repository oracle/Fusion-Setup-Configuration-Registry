# Burden Cost Base Type Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCBT.DEPENDENCIES | step | 20 | resolve_dependency | ready->PJFBCBT.LOOKUP_TYPE;issues->PJFBCBT.ISSUES | PJFBCBT.VALIDATE | stop | Every supported request; evaluate only applicable dependencies |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| runbook | Active project runbook | Yes | Routed project work | Verify | Selected task context and core runbook preflight | verify_pjf_task_context | A task plan is not a runbook | Stop on missing or mismatched binding; do not substitute a standalone route | Runbook binding and selected task |
| environment | Environment and operation readiness | Yes | Before selected route's external step | Verify | Configured target/authentication context, current operation metadata and owning capability checks | verify_pjf_capability_preflight | Avoid wrong target or unsupported operation without inventing a privilege receipt | Preserve real privilege requirements and known denials; no direct login fallback | Target identity, readiness facts and authorization enforcement stage |
| parent | Existing PJF standard lookup parent | Yes | Review, REST mutation, import, prepare_create | Lookup | Selected Apps Common read-only route | resolve_pjf_cost_base_type | Parent must already exist | Resolve in LOOKUP_TYPE; never create a parent | Parent state |
| maintenance_metadata | Current deployed native field contract | Conditional | Ordinary/parent/DFF maintenance or fractional business create | Lookup | Owning lookup describe workflow | read_pjf_lookup_metadata | Match the requested business profile to current native metadata | Resolve before preparation; historical test artifacts do not replace current metadata | Field descriptors and metadata authority |
| parent_module | Independently resolved Module reference | Conditional | Explicit parent-update supplies Module | Lookup | Owning BOSS taxonomy read workflow | find_pjf_module_reference | Resolve business labels without native-ID input | Resolve complete collection and exact selected item through the declared read nodes | Unique Module identity and business-reference authority |
| code | Exact code current state | Conditional | Specific-code review, REST mutation, each import delta or prepare_create row | Lookup | Selected Apps Common read-only route | find_pjf_cost_base_type_code | Prevent ambiguity and upsert | Resolve in LOOKUP_CODE; absence is valid only for create | Current row or confirmed absence |
| package | Native FSM archive | Conditional | Supplied-package import; after construction for prepare_create | Verify | Immutable archive and current native baseline | inspect_pjf_cost_base_type_package | Import must preserve scope and baseline | Inspect supplied archive before code lookups or newly built original at DESIGN; reject unavailable baseline or unknown deltas | Package fingerprint and complete requested delta list |
| dff_values | Deployed lookup DFF metadata and current value state | Conditional | Global-only DFF values through Apps Common | Lookup | Owning lookup and value-set read evidence | resolve_pjf_lookup_dff_values | Resolve labels and validate values independently | Skip omitted DFF; unknown metadata is a blocker, not an invalid business value | Minimal DFF PATCH, source bindings and mappings |
| context_values | Deployed context LOV, subtype, current child and complete value sets | Conditional | Explicit context label or contextual values | Lookup | Same-target fresh deployed responses and query receipts | resolve_pjf_lookup_context_values | Resolve business labels without guessing context codes; avoid old-context data loss | Preserve the whole request and old DFF values on missing constraints, ambiguity or a populated-context switch | Resolved context intent, preserved global/omitted values and unresolved-field handoff when blocked |

For prepare_create, the native candidate is not a dependency at intake. Require
the active task binding and current native populated baseline before local
construction. Obtain the baseline through the declared task-level export route;
use the same task, environment and release, and retain its process/read-time/hash
authority. Resolve parent/code state in the following lookup nodes, apply
defaults, then construct and inspect the candidate at DESIGN. The package row
above applies once construction completes. Never reuse manual counterpart
comparison exports or bypass unavailable baseline/current-state evidence.

Dependency resolution records applicability. Parent/code lookup evidence is
produced by the following lookup nodes, not a duplicate call from this node.
For export/template planning, use the selected export route's task/catalog
preflight; no existing ZIP or Apps Common parent/code read is required.

## Framework handoff and source revisions

The router, shared.validation.prevalidation and core.runbook own project
planning, the accepted prevalidation/explicit-skip handoff and active Run Book
binding. Follow those skills' documented workflows or Codex directives; never
import their implementation modules. This task consumes the exact selected
project/environment/task context and their actual outputs through
verify_pjf_task_context. A flag invented by this task cannot prove a framework
guard, authentication, privilege, execution or saved-state result.

For Data Loader, use its documented live interactive-session workflow after
normal source validation. Evaluate the taskValidation plan and ordered
ruleResources returned by its Task Hook handoff, following
core/data-loader/references/task-rule-registry-execution.md. The framework
owns graph/source validation and active Run Book checks. Read and evaluate the
owning source rules as Codex directives; do not call the framework's Python
functions or parse around a failed framework handoff. For Apps Common and
export, follow the selected capability's defined preflight and the same
task-local node/source directives; do not substitute a Data Loader execution
route for another operation.

For an authorized task-source revision on an existing project, preserve the
original planning, skip/assessment, creation receipt and active binding.
Through the declared project artifact/version/state manager workflows, record
the revision, authorization, before/current shipped-file hashes and source
validation evidence. Re-evaluate the current graph and applicable rules through
the owning workflow before the next operation; stale prior results do not
authorize new work. A revision does not reset a Run Book, rewrite historical
evidence, override readiness or grant mutation approval. No additional custom
before-runbook receipt or task-owned source-change decision schema is required.

The former task-specific check_readiness.py stages are retired. Historical
receipts remain evidence of their original runs. Resume through the defined
framework workflows rather than recreating the removed helper or importing its
old framework dependencies. If a required supported handoff or contract is
missing, report the precise blocker and safe next action.

## Acceptance tooling boundary

Separately authorized acceptance tooling consumes the supervising workflow's
selected project, environment, target, run identity and test-record identity.
For tooling that can call Fusion, require this context explicitly rather than
embedding pod URLs or run-specific defaults. Use
documented public commands selected by the owning workflow or Codex directives,
never internal framework Python functions. When invoking the standard REST
client, use the selected absolute HTTPS origin so its configured-origin check
prevents requests and recorded receipts from identifying different targets.
A command-line correlation binding or authorization reference records the
supervising workflow's actual handoff; it does not create approval or replace
the owning workflow's gates. Normal business execution never starts acceptance.
