# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| UOM_INPUT_INVALID | Identify the affected profile/field: unknown/duplicate profile, wrong scope, missing or malformed code; customer corrects input |
| UOM_PROFILE_SCHEMA_UNAVAILABLE | Report exact missing/incompatible schema capability; implementation owner resolves provider mapping; mutation_dispatched=false |
| UOM_PROFILE_STATE_UNAVAILABLE | Report exact definition/levels/collection/item stage, ambiguity or failed/incomplete evidence; never infer absence |
| UOM_REFERENCE_UNAVAILABLE | Reader, pagination, required fields, conflicting duplicates or target parity qualification unavailable; implementation owner repairs/requalifies reader; do not label code invalid |
| UOM_CODE_NOT_ELIGIBLE | Complete target-qualified evidence proves changed code absent from eligible list; customer chooses an existing eligible exact code |
| UOM_CAPABILITY_BLOCKED | Definition inactive, Site capability contradicts policy or selected POST/PATCH unavailable for a changed create/update; report observed condition, not assumed missing privilege |
| UOM_APPROVAL_REQUIRED | No fresh exact provider operation approval; return preview only; validation can finish without mutation approval |
| UOM_BASELINE_CHANGED | Site presence/value, capabilities or eligibility materially drifted; invalidate preview/approval and refresh; no automatic write |
| UOM_MUTATION_UNCERTAIN | Transport failure or unknown mutation outcome; stop remaining writes, reconcile through configured reads, obtain new approval before any new attempt |
| UOM_CREATE_CONFLICT | POST reports existing/conflicting Site state; stop and reconcile through complete configured reads; no automatic PATCH, POST retry or upsert fallback |
| UOM_READBACK_UNVERIFIED | Write accepted but readback failed, differs or violates preservation; report separately from write success; stop without replay or compensation |
| UOM_PARTIAL_SUCCESS | Report the verified first result and actual second-profile failure or unverified state; stop remaining writes |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | UOM_INPUT_INVALID or proven UOM_CODE_NOT_ELIGIBLE | Correct exact affected field |
| Catalog/metadata mismatch | Schema/profile/level identity or capability inconsistency | Resolve owning metadata, without core/shared edits |
| Auth/authz | Actual provider authentication or authorization failure | Report observed status/stage; no invented privilege lookup or automatic write retry |
| Transport/environment or Fusion API | Failed/unavailable reads or uncertain/failed create or update | Retain sanitized status/request reference; reconcile via reads |
| Process timeout/failed | Owning workflow reports timeout/failure | Report environment, task, operation, request ID if any, last status, elapsed time and safe next-check action |
| Approval blocker | Missing, declined or invalidated operation approval | Stay in provider preview/approval workflow |
| Artifact persistence | Required evidence cannot be saved | Stop handoff; report intended artifact and corrective action |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Consolidated blockers | Deduplicate shared reader causes, list independent known causes and affected profiles/fields; mark dependent checks Not assessed; do not guess a downstream cause |
| Preview | Selected environment, each changed profile, SITE key, current/desired exact code, method/resource/body, preservation scope and unresolved prerequisites |
| Partial or uncertain outcome | Per-profile planned/submitted/accepted/verified status and safe error/correlation reference; never imply two-profile atomicity |
| Setup completion | Saved Site readback and preservation only; downstream invoice behavior remains a separate optional test |

For UOM_PARTIAL_SUCCESS report the verified first result, the second profile's
actual failed/unverified/not-submitted status and remaining work. Do not undo the
first or continue blindly. The provider owns technical diagnostics and read
authentication retries; no automatic mutation retries, including 401/403.
Do not store raw responses, credentials, tokens or customer configuration in this
reusable package.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBUOM.HANDLE_ERROR | step | 10 | error_handler | handled->PJBUOM.RETURN_ISSUES | none | continue | Any blocked or failed rule; consolidate established causes |
| PJBUOM.RETURN_VALIDATED | terminal | 11 | terminal | none | PJBUOM.ENFORCE_DESIGN | continue | View/no-op or validated preview only; no mutation dispatched by this graph |
| PJBUOM.RETURN_ISSUES | terminal | 12 | terminal | none | PJBUOM.HANDLE_ERROR | continue | Input issue, unsupported operation, unresolved reader or execution failure |
