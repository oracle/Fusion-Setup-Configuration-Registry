# Burden Schedule Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJFBSC.STRUCTURE | Existing structure and included cost code | Yes | New hierarchy | Verify | Current standard owning exports or supported lookups | resolve_burden_schedule_structure | Referenced setup must exist; server eligibility belongs to Fusion | Resolve known missing/invalid references; disclose eligibility not exposed by standard sources | Exact requested structure/code and available evidence |
| PJFBSC.ORG | Existing hierarchy and organization identities | Yes | Hierarchy-based operations | Verify | Standard owning exports or supported lookups | resolve_burden_schedule_organization | Preserve supplied hierarchy and organization identities while Fusion enforces business eligibility | Resolve known invalid/ambiguous references; delegate unexposed eligibility without inventing values | Exact native values and available evidence |
| PJFBSC.NATIVE | Standard task export and native execution/status route | Yes | Every execution | Verify | Current native task template, populated baseline and installed Loader workflow | inspect_burden_schedule_artifacts | Native shape, duplicate protection, approval and post-export verification remain required | No custom report installation or compiled-state reader is needed; disclose global-build and compilation verification limits | Complete baseline, exact artifact and owning status/error route |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required standard evidence and local checks pass; remaining server-only checks are explicitly delegated | Continue normal Loader validation and immutable preview/approval |
| Blocked | Required native evidence is unavailable, a known reference is invalid/ambiguous, package invalid or operation unsupported | No import or automatic prerequisite creation |
| Verification limited | Standard exports cannot expose compiled state, rates or global pending effects | Supported execution may proceed with that limitation in the approval preview; never claim independently verified builds |
| Downstream | Schedule requested for another setup assignment | Follow the owning task; provide exported configuration result and compilation verification limits |

A missing custom report is not a task dependency failure. Server-side
validation may still reject the request; preserve its actual diagnostics.
A structurally ready registry grants no mutation approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBSC.DEPENDENCIES | step | 40 | resolve_dependency | satisfied->PJFBSC.DEFAULTS;blocked->PJFBSC.ERROR | PJFBSC.REFERENCES | stop | Verify required standard native/reference dependencies; unavailable custom reports or server-only build state are disclosed limits rather than blockers |
