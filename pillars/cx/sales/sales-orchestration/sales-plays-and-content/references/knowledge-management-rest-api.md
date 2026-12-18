# Sales Play Knowledge Management REST API Instructions

Use this instruction file for the Sales Play Content Intelligence semantic read:

```text
POST /api/knowledge-management/v2/contentIntelligence
```

Invoke this operation with the single token containing `knowledge-management`
from the whitespace-separated regular `scope` property in
`core/auth/fusionEnv.properties`. Use the task-local wrapper instead of the
BOSS client so the exact method, relative path, and Sales Play request contract
are validated before reading configuration or acquiring a token.

## Script

Run from the repository root:

```bash
python3 pillars/cx/sales/sales-orchestration/sales-plays-and-content/scripts/knowledge_rest_client.py \
  '/api/knowledge-management/v2/contentIntelligence' \
  --method POST \
  --header 'Content-Type=application/json' \
  --body '<serialized-request-body>'
```

## OAuth Scope and Cache

The script reads the regular `scope` from:

```text
core/auth/fusionEnv.properties
```

It splits `scope` on whitespace and uses exactly one token containing
`knowledge-management` to acquire the OAuth token. If `scope` is missing or blank,
or zero or multiple tokens match, stop before authentication and correct
`scope`. Do not send the complete combined scope or use a separate Knowledge
Management scope property.

The default `--token-cache auto` delegates storage to the shared OAuth service
at `~/.fusionaim/<profile-fingerprint>_token.json`, outside the repository. The
fingerprint binds the approved issuer/endpoints, client, target, and selected
scope, keeping the Knowledge Management profile separate from other scopes.
Use the same narrowed scope for token acquisition and every request, including
the single retry. Repository-local cache paths are rejected; never copy tokens
into the checkout or project workspace. For the declared CONTENT_SEARCH read,
the wrapper refreshes the managed cache and retries once after HTTP 401 or 403.

If the interactive authorization callback returns `unauthorized_client`, stop
without retrying. The configured OAuth client or selected Knowledge Management scope token is not accepted
by the target identity domain, and no Knowledge Management endpoint request was
sent. Require an approved OAuth client registration and regular `scope` containing
one approved Knowledge Management token; do not fall back to a separate scope
property or a pasted bearer token.

## Endpoint Rules

- The wrapper accepts only `POST` to the exact relative path
  `/api/knowledge-management/v2/contentIntelligence`. Absolute URLs, alternate
  paths, query strings, fragments, and other methods are rejected before authentication.
- The validated path is joined to the configured `restBaseUrl`; core transport
  enforces the selected HTTPS origin and OAuth profile on every request.
- Supply inline JSON through `--body`, following
  `sales-plays-content-intelligence-read.md`. The wrapper requires the fixed
  Sales Play connector, published-content filter, one exact Sales Play ID,
  non-empty question, empty additional filters, and disabled filter extraction.
- Only JSON `Accept` and `Content-Type` headers are allowed. Query, service,
  explicit-token, and custom token-cache overrides are rejected.
- `--body-file` and `--output` are unsupported and rejected before file,
  configuration, authentication, or transport access. Responses go to stdout.
  Persist sanitized evidence through the selected project's artifact workflow;
  the task wrapper does not read arbitrary request files or write response files.
- Never pass a bearer token or Authorization header from user input.
- Only this validated semantic read may refresh and retry once after 401/403.
  A second authentication error, another HTTP error, or a transport failure stops
  execution without another request. CLI HTTP failures suppress the response body.
