# Authenticated account for Lookups and Profile Options

Apply this preflight to both Payables tasks before live reads, exports, imports
or REST writes. Keep authentication, cache storage, token renewal and HTTP in
[Core OAuth](../../../../../core/auth/fusion-oauth-authentication/SKILL.md) and
[Core REST](../../../../../core/fusion-api/rest-api-client/SKILL.md).

## Resolve and retain the acting account

Use [ActorGate](../scripts/authenticated_actor.py) with the exact task code.
Obtain a token through the selected Core workflow, then call
`gate.verify(properties, token)` before a standard Fusion business request. The gate delegates
this read to Core with that same token and selected standard Fusion context:

```http
GET /hcmRestApi/resources/11.13.18.05/selfDetails?fields=Username
```

Accept a nonblank root `Username`, or exactly one `items` entry with a nonblank
`Username` and `hasMore=false`. Reject conflicting response shapes, duplicate
JSON keys, missing or ambiguous identity, pagination and failed responses.
An input `user` property, a configured profile's target UserName, a token-cache
filename, browser state or a successful login is not authenticated-account
evidence. Do not decode tokens to infer the actor.

If the workflow already selects an account, supply that exact account as
`expected_username`. A mismatch stops execution; the supplied name is a check,
not an identity override. Otherwise the first successful read establishes the
acting account. Use `gate.username` in memory to retain it for subsequent
steps. Include this account in the existing operation preview and approval;
do not add a separate confirmation. The user whose profile value is being
configured may differ from the account performing the operation.

Keep the verified token in memory. The gate returns the identical token object
and binds all selected properties, including issuer/client, environment,
target and scope. Each replacement token must pass a fresh identity read and
match the established account before any business request. A changed context
requires restarting preflight; an account change requires a revised preview
and the applicable existing approval. Never reuse an old identity receipt to
authorize a different token.

## Read-only BOSS taxonomy exception

Manage Payables Lookups module resolution uses two separately acquired Core
sessions: Fusion scope from the canonical scope property for selfDetails, and
boss_scope for BOSS taxonomy. Invoke guarded_rest.py with --reference-service
boss and task code AP_MANAGE_PAYABLES_LOOKUPS. Only GET on the taxonomyNodes
collection declared by the task is allowed, including same-origin pagination
queries. Profile Options and all other BOSS endpoints or methods are rejected.

```bash
python3 pillars/erp/financials/payables/scripts/guarded_rest.py \
  --task-code AP_MANAGE_PAYABLES_LOOKUPS \
  --reference-service boss --expected-username '<verified-Fusion-account>' \
  /api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes
```

The local --reference-service option selects Core's BOSS client. Do not pass
--service boss to the standard Fusion client or combine the two service scopes.

The guard verifies the selected Fusion account before acquiring the BOSS token.
Both service contexts must derive from the same unchanged properties, including
environment, REST origin, issuer/client and scope configuration. Tokens and
their Core acquisition contexts remain distinct. Only automatic, scope-specific
Core caches are accepted; explicit tokens, authorization codes and custom cache
paths are not accepted by this exception. Each BOSS refresh repeats the Fusion
identity check and must retain the established Fusion account.

This verifies the Fusion account and the BOSS service context; it does not
independently establish the BOSS token's username. Treat taxonomy results as
read-only reference evidence, never as proof of a shared token subject or
permission to mutate. This exception replaces the same-token identity condition
only for this bounded reference read. Writes, exports, imports and status reads
retain their standard Fusion actor gate and existing approval requirements.

## Selected execution paths

- **Standard Fusion Lookup or Profile REST reads.** Use
  [Guarded REST](../scripts/guarded_rest.py) with the public Core client.
  Initial and refreshed tokens pass the gate before each business request.
  Retain the first account for later invocations.
- **Lookup BOSS taxonomy reference.** Use Guarded REST with
  `--reference-service boss` and the bounded read exception above.
  Fusion scope verifies `selfDetails` and `boss_scope` reads taxonomy.
  Do not infer BOSS actor identity or permission to mutate.
- **Payables lookup-type text PATCH.** Core Apps Common Lookups uses the
  guarded REST in-process entry point with the approved parent request,
  exact actor and explicit token. See
  [parent PATCH](../manage-payables-lookups/references/parent-patch.md).
- **Profile configured-value writes.** Use the same guarded REST in-process
  entry point with the exact approved actor and explicit token. Preserve
  Core's body, scope, approval and single-submission behavior.
- **Task exports.** Use [Guarded export](../scripts/guarded_task_export.py).
  It checks the token before task discovery and verifies the same context
  at creation, polling and download. Supply `--expected-username` when the
  workflow has selected or resolved the account.
- **Lookup view-200 FSM preflight, upload, initiation and status.** Use
  [Guarded Data Loader](../scripts/guarded_data_loader.py) with the native Core
  workflow and its exact-artifact approval. Verify every initial, explicit
  or refreshed session token before a business request. The retained preflight
  binds the acting account for file-based approval. With interactive approval,
  the authenticated Core session binds the account for preview and submission.

Run adapters in a dedicated single-threaded process. They restore wrapped public
entry points on success and failure. They do not authorize an action, broaden
the task's supported operations, add a second approval or replace native Core
preflight, Task Hook, archive integrity, privilege and diagnostic checks.
Use the gated routes for all delegated requests; an independent identity CLI
call followed by an ungated request does not preserve token identity.

For in-process requests, pass tokens only through memory. Do not put them in
shell commands, child-process arguments, logs, receipts or project artifacts.
Persist only the selected task, environment, verified account needed by the
existing approval, stage and sanitized outcome. Do not persist the selfDetails
response, Authorization headers or token values.

## Failure behavior

If identity cannot be read, is ambiguous or differs from the selected account,
stop before the business operation and return an authentication/authorization
diagnostic. Request an account or privilege correction through Core; do not
substitute a different endpoint, account or token. No identity error authorizes
login, another export or a mutation retry. Follow the active workflow's recovery
and approval rules. A successful identity read does not establish business
privileges or successful persistence.

These checks qualify the two selected Payables consumer paths. They do not
change the Core cache format or establish account verification for other skills.
