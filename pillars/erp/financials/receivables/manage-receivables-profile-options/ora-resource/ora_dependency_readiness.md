# Target readiness and Core handoff

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arprof_definition | Current profile definition with the selected level enabled and updatable | Yes | Every create | Verify | Current task and Core metadata | resolve_receivables_profile_definition | A selectable definition can expose different level capabilities | Select an existing eligible Receivables definition and level | Parent, owner and level flags |
| arprof_scope | Exact configured-value child | Yes | Every create | Verify | Authorized Core Profile Options read | read_receivables_configured_value | Core uses scoped absence to plan a create | Resolve current state of the exact level and scope | Scoped presence and value, or confirmed absence |
| arprof_product | Release-specific create support for the exact Product assignment | Yes | Product only | Verify | Oracle product guidance and current target capability | resolve_receivables_profile_scope | A visible legacy level or child is insufficient | Establish Oracle-supported new Product assignments for this task and target release before resolving the product | Resolved application short name and create eligibility |

Require `Y` for both flags, the exact active definition and scope, and the
advertised Core child create route. Read the level-specific child even when
a separate provider or export found no matching value. Reuse a complete
current Core read for the unchanged request. Resolve the approved User
assignment's exact create GUID during Core preflight. When Core cannot establish
absence or rejects authorization, keep the diagnostic and block creation
even if the export contains no match. Current export is duplicate evidence.
It cannot establish REST authorization or supply the approved write.

When Core's definition response exposes capability flags through the
`profileOptionLevels` child, match the exact `LevelName` and require
`EnabledFlag=Y` and `UpdateableFlag=Y`. Qualify the child collection's
advertised `create` action. An advertised upsert is a different operation.
For Site, apply Core's `SITE` default only when the target describes that
default. Validate any required inputs against the selected create contract.

Use the [independently enrolled Core OAuth profile](../../../../../../core/auth/fusion-oauth-authentication/SKILL.md#independent-oauth-trust-enrollment).
Verify the acting account through the [shared REST client](../../../../../../core/fusion-api/rest-api-client/SKILL.md)
with `GET /hcmRestApi/resources/11.13.18.05/selfDetails?fields=Username`
for the same token and environment. Require a single, unambiguous returned
username that matches the selected account. An identity mismatch or failed
verification blocks business requests. Reauthenticate as the selected account,
verify its identity, and restart preflight before requesting approval.
An environment property, the assignment username, and a successful browser
session alone cannot authorize a Core API write. Keep tokens in Core's
approved storage and pass the verified token only in memory.

Oracle's Financials 26D instructions state that Product is deprecated and can
remain visible for legacy values. By default, block new Product assignments.
Only permit the Product create branch with positive release-specific Oracle
support and a qualified create capability for the exact task and target.
An enabled/updatable flag pair, existing legacy Product row, or the presence
of a child collection alone is insufficient. [Oracle Set Profile Option Values](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/set-profile-option-values.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPROF.CORE | decision | 70 | resolve_dependency | ready->ARPROF.DESIGN;blocked->ARPROF.ERROR | ARPROF.DEFINITION | stop | Apply Core metadata and exact authorized configured-child preflight |
