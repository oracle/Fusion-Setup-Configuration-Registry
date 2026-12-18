# Learning effective access check

Learning owns this check and delegates all HTTP and OAuth operations to the
existing Core REST client. It does not require an executable Core role-access
provider or modify shared Core behavior.

## Execute effective access checks

Use `scripts/check_learning_access.py`. Select `--provider fusion-acs` for the application
authorization evaluator. It checks resource/action permissions in the current
subject, including inherited grants, without changing grants or setup. Supply
one or more `--permission stripe::ResourceType:action:resource` arguments from
the owning workflow's verified permission contract. Do not supply a role label
or use a privilege-code string as a resource name. Each call checks exactly one
security stripe because the response omits the stripe.

The default deployed route is
`/fscmRestApi/mobileServices/atkRestAcs/authorization`, using the standard Fusion
OAuth service and configured target origin. The trusted environment profile may
provide `roleAccessAuthorizationEndpoint` for an independently verified deployment
binding ending in `/mobileServices/atkRestAcs/authorization`. No workbook-supplied
route is accepted. Do not probe candidate contexts on failure. An unavailable
endpoint is a provider/environment blocker, not a missing user grant.

The selected read-only sequence is:

1. Core standard REST GET `selfDetails`, requesting `Username` only. Require one
   current-user record with `hasMore=false`. No user-supplied principal is accepted.
2. Core standard REST POST the exact authorization endpoint with
   `userId`, `filterMask=["privilege"]` and `privilegeFilter` containing the exact
   requested resource/action expressions. This POST is a side-effect-free
   authorization query, not an update, upload or privilege grant. It is safe to
   repeat only as the same idempotent evaluation during Core authentication
   recovery; do not retry unknown failures.
3. Validate returned `userId` against the current identity. Validate `privileges`
   as a unique subset of the requested response tokens. Missing tokens mean
   denied; missing/malformed evidence means blocked. Re-read current identity
   after evaluation to detect identity changes during token renewal.

The result contains the exact permission decisions, principal fingerprint,
target, endpoint and check time. Never print raw identity responses, tokens,
Authorization headers or provider errors. Keep evidence in the active execution
session. Recheck after login/environment changes and before live submission;
if the principal or decision changes, invalidate the existing preview. A prior
successful GET or metadata action list is not proof of update permission.

Run `--help` and `--dry-run` before the first execution. Dry-run performs no
login or external requests and reports `accessVerified=false`; it never satisfies
a load gate. Example permission syntax for a synthetic resource:

```text
python3 -B pillars/hcm/learning-management/learning-management-common/scripts/check_learning_access.py \
  --provider fusion-acs \
  --permission 'hcm::RestServiceResourceType:update:exampleResource' --dry-run
```

For other effective-grant services, use an owner-verified entry in
`references/providers.json` and `--privilege`. The registry is intentionally
empty until an actual supported service contract is verified. Workbook input
cannot define endpoints, principal mappings or grants. The generic adapter
requires explicit Boolean decisions, principal identity and a current server
evaluation timestamp; it does not infer a grant from incomplete results.

## Failures and persistence

Return `passed`, `denied` or `blocked` distinctly; only `passed` satisfies the
exact checked access requirement. A contract-only dry-run is not passed access.
On timeout, transport/authentication failure, unknown provider, malformed evidence
or environment/principal drift, stop the dependent operation and preserve the
failure class and next action. There is no mutation or rollback in this skill.
The caller persists sanitized status, permission names, target and stage in its
project diagnostic/run record and records token usage. Do not persist raw user
profiles or reusable positive access claims for later sessions.

## REST response handling

The shared Core client remains unchanged. `scripts/learning_rest_response.py`
accepts its complete trailing JSON response when OAuth progress was printed
before it. It rejects malformed/incomplete responses and never prints or persists
the discarded authentication text. This handling is local to Learning; it does
not change Core token storage, security, requests or retries.
