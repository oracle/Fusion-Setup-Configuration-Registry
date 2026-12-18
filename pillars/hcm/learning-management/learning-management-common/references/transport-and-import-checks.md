# Learning transport recovery and import checks

Apply this guidance on direct task invocation as well as offering-level routing.
It changes Learning pre-import orchestration, not the selected core client's
authentication, approval, metadata, or mutation contract.

Before environment prevalidation or task registration checks, apply
[Data Loader registration discovery](data-loader-registration-discovery.md).
Use Core's targeted finder for required Learning objects; broad collection
enumeration is not evidence that an omitted registration is missing.

For uploads, use [the live Learning import route](interactive-import.md). It
supersedes retired file-based preflight, preview and submission instructions in
older Learning task handoffs. Core Data Loader remains the item-creation write route. The declared SPL
large-file workflow may separately select Common's approved attachment-transfer
adapter before creation; it does not create a Learning item.

## Runtime and login preflight

Before a routed login, select Python 3.11+ (including the interpreter used by
owner subprocesses) and preflight Core's configured private token-cache
destination under the actual execution permissions. Resolve denied storage
access before launching browser sign-in; do not wait until a code is consumed.
Use Core's cache-path/security checks and preserve its managed private location.
Retain one login process and check its completion before requesting another
sign-in. Never inspect or log cache contents to perform this check.

## Proxy failures on internal hosts

When a routed login or request fails with proxy evidence (for example HTTP 407,
CONNECT/tunnel failure, or an error naming the configured proxy), check the
selected environment's configured destination. An internal-looking hostname
alone is not proof that the proxy caused the failure. Use configured environment
identity or user confirmation to establish that the destination is internal.

For a confirmed internal destination, retry an eligible read once with proxy
bypass limited to that process. Prefer the adapter's existing `--no-proxy`
option where supported. Otherwise, on macOS/Linux, wrap the **same routed
command** in:

```bash
env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY \
    -u http_proxy -u https_proxy -u all_proxy \
    NO_PROXY='*' no_proxy='*' <same-routed-command>
```

The wildcard applies only to this invocation; use this form only when all its
network destinations are approved internal services or loopback. For mixed
destinations, retain the proxy and set process-local `NO_PROXY` and `no_proxy`
to the exact configured internal hosts, preserving existing exclusions. On
Windows use the adapter option, or temporarily set these process environment
variables and restore their previous values in `finally`.

For Learning login, the selected provider remains
`core.auth.fusion-oauth-authentication` and its bundled `fusion_login.py`.
Preserve callback/state/PKCE checks and the gitignored, owner-only token cache.
Browser proxy settings are separate from the CLI environment: process bypass
does not change an already-running browser. Check whether the waiting login
process has already completed before starting another login or reusing a code.
If a code was consumed or token exchange has an uncertain outcome, follow the
auth provider's recovery instead of replaying it.

Do not change global proxy settings, edit environment identity, disable TLS
verification, add a direct REST/browser fallback, or classify every 401/403 as
a proxy failure. Authentication and privilege failures use the core provider's
existing recovery. Never automatically replay an upload, load initiation,
POST/PATCH/DELETE, or ESS submission after a transport failure; reconcile its
outcome and follow the provider's idempotency/approval contract first. Retain
only sanitized host, stage, error class and attempted recovery in the existing
run diagnostics; never record proxy credentials or token values.

## Import matching is object-specific

Do not promise that Data Loader universally ignores duplicates. Oracle's
[MERGE documentation](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/the-merge-instruction.html)
describes creating **or updating** a record, and its
[key documentation](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/supported-key-types.html)
explains which supplied identity is used. This depends on the selected object's
supported keys and operations; a display name is not automatically a key.

Learning also uses REST-backed registered objects. For example, the CAP
[`cap_create_validation.py`](../../learning-catalog/manage-catalog-administration-profiles/scripts/cap_create_validation.py)
contract requires `RestAction=POST`; a DAT `MERGE` wrapper does not turn that
POST into an upsert. The instructor
[source evidence](../../learning-resources/manage-instructors/references/person-resolution.md#backend-evidence)
records backend duplicate rejection, not silent ignore. Supplier names and
classroom titles are not guaranteed unique. Repeated creates with generated
identities therefore must not be presented as idempotent.

These are documentation and repository-contract findings, reviewed 2026-10-01;
they do not certify each target's deployed adapter behavior.

## Keep optional duplicate checks inexpensive

- Do not start an FSM export, baseline export, or export job solely to discover
  duplicates before an import. Do not turn an optional failed REST check into
  an export fallback. Explicit export/baseline requests, configuration evidence,
  DFF inspection and migration artifacts retain their owning workflows.
- Reuse current, target-bound evidence. For an optional same-name/title hint,
  use only an already-declared REST finder or filter. Keep fields narrow and
  use at most two pages of 100 rows and a 20-second overall budget per check
  (local orchestration limits, not Oracle limits). If the adapter cannot bound
  the request or has no efficient supported query, skip this optional check.
  Do not invent a `q` field or scan an entire tenant.
- Optional-check timeout, unavailable endpoint, denied read, malformed response
  or partial paging produces `not_checked` or `incomplete` and a short warning.
  Continue independent preparation and the normal import gates; never report
  zero matches, uniqueness or verified absence from failed/partial evidence.
  A denied optional collection read does not establish loader denial; a known
  denial of the actual selected operation still blocks it.
- Disclose returned same-name candidates and preserve existing user intent.
  Resolve a known create-versus-reuse ambiguity in the ordinary proposal;
  do not add another load-approval round. Never silently change create to update.
- Keep local source/schema/key checks, contradictory rows, required references,
  security and the exact-artifact approval. Exact-target reads for update/delete,
  explicit stable-key collisions and existing task-specific create-only guards
  remain required. CAP's complete duplicate evidence and instructor's per-person
  guard are not optional hints in their current adapters. Do not fabricate
  passing evidence or bypass those helpers on a lookup failure; report the
  specific affected guard, without launching an export.

## Report outcomes after import

Follow [automatic Data Loader monitoring](data-loader-monitoring.md) after an
accepted Learning load. Core submission returns its in-progress report, then the
Learning orchestrator selects the read-only status stage automatically every
30 seconds. Honor an explicit submit-only request or a request to stop monitoring.

Use returned data-set status, total/loaded/failed counts, row diagnostics and
the task's declared readback to explain results. Distinguish `created`,
`updated`, `ignored/skipped existing`, `rejected duplicate`, `failed` and
`unknown` **only where evidence supports that distinction**. Keep skipped and
rejected duplicates separate, preserve partial successes, and show the supplied
business key/name where permitted. If only aggregate loaded counts exist, say
that the create/update/skip breakdown is unavailable; do not infer it from
success or from finding a record after the load. Post-import readback failure
leaves verification unknown without turning a completed load into failure.
An unknown outcome never authorizes a second create.
