# Design gates for create-only assignments

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every create | Blocking | | Definition outside Receivables, disabled or non-updatable level, or wrong scope type | Resolve an active Receivables definition and a supported scope | Yes |
| Every create | Blocking | | Duplicate code and scope in the same request or any existing exact configured assignment, including the same value or a blank assignment | Report the occupied scope; select distinct inputs for a new create | Yes |
| LOV-backed values | Blocking | | Display label is ambiguous or stored value is invalid or unverified | Use authorized target LOV or Oracle feature documentation and preserve the stored code | Yes |
| Core handoff | Blocking | | Definition, environment, acting account, intended scope or request differs from the validated operation | Refresh evidence and present the exact revised Core preview | Yes |

The assignment key is the resolved profile definition, level and canonical
scope in the selected environment. Two different users or products can hold
different assignments for the same profile. Site has one scope. Report batch
duplicates before submitting any affected row. The target supplies LOV and
applicability evidence. Treat SQL validation text as metadata and use only
authorized product interfaces to resolve allowed values.

The Receivables UI can continue to offer Site in the new-row selector when a
Site assignment already exists. A selectable level proves neither absence
nor eligibility to create another assignment.

An approved create uses one Core child POST for the exact scope and value.
When the service detects a race or duplicate, surface the conflict and retain
the original operation. Never switch to update or User upsert.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPROF.DESIGN | decision | 80 | design_enforcement | ready->ARPROF.READY;blocked->ARPROF.ERROR | ARPROF.CORE | stop | Verify create-only eligibility and bind the unchanged request to Core approval |
