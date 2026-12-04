# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact configured target and profile | Resolve complete read context; do not infer production |
| 2 | Shared profile capability | Use existing shared services with Core source/configuration read-only; delegate approved writes to Apps Common Profile Options with its managed authentication and no mutation replay; no task-local client or UI fallback |
| 3 | Mutation controls | Owning project workflow, current access evidence, reviewed design, immutable preview and exact operation approval must be ready before submission |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJCEID.PROFILE_CONTEXT | Exact delivered profile and complete Site observation | Yes | Every request | Lookup | Configured profile, level, choice and Site resources | resolve_pjc_supplier_date_context | Distinguish zero rows, blank value, disabled capability and read failure | Resolve failed access or ambiguous identity; do not fabricate state | Identity, presence, current raw value, choice/eligibility diagnostics |
| PJCEID.RUNTIME_OWNER | Shared profile-options capability and REST client | Yes | Every request; mutation contract only on a change | Satisfied only when declared services are available | core.fusion-api.apps-common.profile-options | | This capability owns native profile access; Run Book does not submit task data | Hold unavailable operations rather than substitute a loader/browser | Declared executor and native operation capability |
| PJCEID.PROJECT_CONTROL | Routed project workflow and exact operation approval | Conditional | Create or changed Set | Required before submission | Existing project/*/state/project-state.json and canonical setup-task plans, plus the profile capability's own approval contract | | An active Run Book is a project gate, not approval or a profile executor | Apply the enclosing skill's existing-project selection before any initializer. Honor explicit context; otherwise prefer the unique exact-task active binding for the configured origin, then a sole active origin match. Ask on ambiguity; hold missing/inactive/mismatched bindings. Verify with read commands and the explicit bound journey ID. No project creation, dashboard/create/merge or Core property writes | Sanitized project readiness, preview fingerprint and current approval binding |
| PJCEID.WRITE_ACCESS | Current principal's profile-value write access | Conditional | Create or changed Set; attempt during preview | Resolve before asking for manual evidence; required for execution | Existing Core OAuth subject, live own-account role assignments and documented seeded-role inheritance, or current authoritative privilege evidence | resolve_pjc_supplier_date_write_access | Do not confuse readable profile metadata with a grant, or ask the consultant for evidence Codex can resolve | Run the declared read-only resolver first; report precise access/mapping limitations only if it cannot establish the required privilege. Never provision or broaden roles | Access status, evidence kind, source release and check time; protect principal/GUID/raw role data |
| PJCEID.DOWNSTREAM_FIXTURE | Separate eligible supplier transaction | Conditional | Downstream derivation success is requested | Required for that separate claim only | Separately authorized transaction workflow | | Profile persistence cannot prove derived transaction dates | Test that workflow independently; do not create transactions in this task | Separate result |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact complete read context and shared capability available | Declared read-only lookups; creation only after its design/execution gates |
| Blocked | Target, identity, references or declared service unavailable/ambiguous | No mutation or fallback |
| Mutation held | Read result is known but write eligibility, project, privilege, approval or live acceptance gate is unresolved | Read-only inspection may continue |
| Downstream unverified | Site configuration observed but transaction behavior not exercised | No transaction processing from this task |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCEID.DEPENDENCIES | decision | 3 | resolve_dependency | satisfied->PJCEID.APPLY_DEFAULTS;blocked->PJCEID.ERROR | PJCEID.READ_CONTEXT | stop | Require complete exact read context and shared service availability; leave mutation-only gates to its branch |
