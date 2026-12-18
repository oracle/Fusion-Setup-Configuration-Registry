# Learning resource Set access administrator handoff

## Purpose

Preserve a blocked resource request and prepare its Set-access question for the
security administrator. This is supporting guidance for Learning Resources,
not a generated setup-task skill or a live grant workflow. The effective Learning
catalog has no Set-assignment task here. Do not substitute direct REST, SCIM,
browser actions, or a Data Loader invocation for that missing execution route.

## Prepare the handoff

1. Retain the active project, Run Book, verified target and principal, exact
   target user, explicitly chosen existing Set, and blocked resource rows.
2. Keep the acting administrator's assignment privilege separate from the
   target user's role membership. A role or successful read does not authorize
   a grant. Missing or stale evidence remains unverified.
3. Preserve complete accessible-Set lookup results, effective filtering settings,
   and the intended Set identity. Empty or partial filtered results do not mean
   no Sets exist; never choose COMMON or an arbitrary Set as a fallback.
4. Ask the security owner to select a catalog-backed, separately approved
   administration workflow. That owner is responsible for supported context
   mapping, duplicates, privilege checks, the exact grant preview, approval,
   execution and readback. If no such workflow is available, retain the blocker
   and request administrator assistance; Learning performs no assignment.

## Verify before resuming

Follow the [verification contract](references/assignment-contract.md). Reuse the
target user's verified session for the declared accessible-Set read. An
administrator's visibility or a grant receipt alone cannot prove user access.
Preserve the selected Set and require a complete matching result before
regenerating resource intake or presenting a new load preview.

Record sanitized handoff and verification references through the active project's
existing services. Do not persist tokens, headers, raw user records or sensitive
grant payloads in the reusable package. A failed or uncertain owner operation
requires owner reconciliation; never replay a grant from Learning.
