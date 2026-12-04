# Review the proposed transmission-format design

1. Record the proposed operation, target environment, release, task, format, record context and requested field differences. Preserve the user's intended line layout and the original identities.
2. Compare parent and child references as a unit. Review a field in the context of its record and format; preserve unchanged field rows, sibling records and unrelated formats. Never interpret omitted children as deletions.
3. Preflight the entire design before considering a batch. A conflicting operation, unresolved parent or invalid member blocks the batch. Avoid promising import atomicity or safe retries.
4. Return a planning assessment with the request, missing evidence and any discrepancies. Creation, update, lifecycle changes, physical deletion and bulk/mixed imports remain unqualified on the target release. A terminal planning result does not unlock candidate creation.
5. Require evidence for alternate-key component attributes and matching behavior, scope, create/update mutability, and preservation before narrowing the execution blocker. Operator approval, clean local validation and a matching column list cannot replace this evidence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LBOX_DESIGN | step | 40 | design_enforcement | success->LBOX_GATE | LBOX_LOOKUP | stop | true |
