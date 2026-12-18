# Internal-environment routing for Learning resources

Learning Resources uses its own `scripts/learning_resources_transport.py` adapter.
Core authentication, cache storage, REST clients, Data Loader, task catalog and
project generators remain unchanged. Do not copy core files from another checkout
or replace core functions in memory.

## Routing on every run

1. Pin the configured environment and project before login or resource reads.
   Delegate enrollment, login, tokens and private cache storage to the installed
   `core.auth.fusion-oauth-authentication` workflow. Use `--token-cache auto`.
   The Learning adapter does not change core's sign-in or browser behavior.
2. After Core authorizes the destination, classify the actual HTTPS hostname
   using the version 1 routing policy. The bundled
   [internal-domain-policy.json](internal-domain-policy.json) has an empty
   `directHttpsSuffixes` list, so normal proxy routing is the default.
   For environments requiring direct connections, an operator must configure
   `FSCR_LEARNING_ROUTING_POLICY` to the absolute path of a reviewed local JSON
   file with `version: 1` and `directHttpsSuffixes` containing the approved DNS
   suffixes. Keep environment-specific values outside the repository and project
   artifacts. Only exact suffixes and their dot-delimited subdomains receive
   `ProxyHandler({})` per request. A missing, unreadable or malformed selected
   policy blocks the request; it never silently falls back to another policy.
   External tenants, lookalike hosts and unbound utility URLs keep normal routing.
   Classify identity endpoints independently: an internal Fusion origin does not
   make a public identity host internal. Domain-policy additions require review.
   Never use wildcard proxy environment overrides, disable TLS verification, or
   change machine/parent-process proxy settings. The policy grants no access.
3. Core still validates the selected service origin and token acquisition context
   before constructing a request opener. Preserve its redirect and Host-header
   guards. Routing success never grants authorization.
4. Identity discovery and signing-key reads use the enrolled identity authority
   from core's trust policy and a no-redirect opener. Token exchange uses core's
   unchanged exact-token-endpoint policy. Never send an identity token to a URL
   outside the enrolled identity origin.
5. Security reads use the stable `learning_resources_security.py` entry point.
   Contact and classroom-DFF reads use the GET-only `learning_resource_read.py`
   adapter, which delegates profile loading and URL validation to core.
   Related Materials retain core's same-origin redirect guard with local direct
   routing; never replay redirected writes.
6. Resource create/update preparation reuses Learning Common's assembly of Core source
   capture, metadata validation, Task Hook and live `LoadSession` APIs. The local
   bridge supplies only its read, upload and initiation routing callbacks. Core's
   metadata client has no per-request opener hook, so that routing shim remains
   local and reuses Core authorization, framework constants, JSON decoding and
   multipart encoding. No Core function is replaced. Payloads and approval remain
   in the current Core session; disk receipts cannot restore authority.
7. Ordinary GET authentication failures may refresh once using Core's existing
   login route. Core's FSCR metadata-regeneration finder is an action-like GET;
   attempt it once, without an authentication refresh/replay.
   POST/PATCH/DELETE calls are never automatically retried. Report connection,
   TLS, authentication and authorization failures distinctly from zero matches.
   A closed connection retains its failed stage and an uncertain-outcome message;
   do not infer whether a write was accepted or replay it.
   Preserve answers, selected identity and pending changes through blockers.
8. After login, run fresh Security and scope checks and applicable DFF/Set checks.
   A successful lookup is not approval for an update. Continue through the exact
   current proposal, user approval, accepted request monitoring and readback.

## Validation and limits

Each update requires current target/access validation, exact-artifact approval
and independent readback. Treat earlier target observations as operation-specific;
they do not authorize a new update. Preserve the shared transport and its existing
retry and failure behavior.

Supplier creation uses the [packaged coordinator](supplier-creation.md) and the
same routing callbacks for discovery, schema/template downloads, upload,
initiation, monitoring and readback. Core OAuth login and token exchange retain
their existing routing and trust policy. Routing diagnostics contain only the
selected route and reason, never credentials or business payloads.

Keep Core source unchanged. This is the Learning compatibility boundary for the
currently missing hooks, not permission to duplicate other Core capabilities.
Read [Core reuse and Learning compatibility](../../learning-management-common/references/interactive-import.md#core-reuse-and-learning-compatibility)
before changing the adapters.

## Packaging without changes outside Learning Resources

Ship the empty default `internal-domain-policy.json` with
`learning_resources_transport.py` and `learning_resources_identity.py`.
Existing deployments that relied on bundled direct-routing suffixes must select
an equivalent reviewed local policy before their next run. No host reconfiguration
is required for offline validation or normal proxy routing.

A local policy has this shape (the domain below is a reserved example):

```json
{"version": 1, "directHttpsSuffixes": ["direct.example.test"]}
```

Set `FSCR_LEARNING_ROUTING_POLICY` in the Learning process environment to the
absolute file path. This selects routing only; it grants no target access and
contains no credentials. Do not set global proxy bypasses as a substitute.
Ship `resource_foundation_discovery.py` with `resource_update_foundations.py`,
which re-exports that shared read-only discovery contract.

Resource coordinators call `resource_load_session.create_session` in process.
That Learning Resources bridge supplies all four local transport callbacks to
the existing Common session factory, so it does not depend on changes to Common's
default routing functions or its process launcher. Core retains source capture,
validation, approval and upload/initiation behavior.

Use `learning_resource_workbook.py` for Windows-safe Learning workbook writing;
it closes ZIP handles before replacement without requiring Core serializer edits.
Core, Learning Common, environment settings, token caches and run artifacts are
not part of this Learning Resources compatibility package.

Supplier status validation reads a framework-4 describe projection only to obtain
the live root LOV mapping. The local transport permits this header override only
for GET of the exact supplier describe path, with no body or query. Normal item
reads, status LOV reads, writes and Data Loader traffic keep their existing
framework version and Core authorization/redirect guards. No global version or
proxy setting changes are required.
