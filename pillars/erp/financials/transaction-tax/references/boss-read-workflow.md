# Tax reads through the existing common-core BOSS client

This assisted procedure is selected by the active project workflow. Reuse
`core.fusion-api.rest-api-client` and the existing public call chain used by
`core/fusion-api/rest-api-client/scripts/boss-rest_client.py`. The routed agent
interprets task-specific metadata, iterates pages and validates evidence in one
in-memory read pass. No additional batch client or automatic contract resolver
is required. Do not invent batch/contract/paginate CLI flags or request-plan
inputs for the existing single-request CLI.

## Existing client interface and one-pass context

The existing `boss-rest_client.py` calls `rest_client_common.run_client` with
`scope_property="boss_scope"`. That implementation uses the following public
functions from the same core module: `read_properties`,
`props_with_scope_property`, `build_url`, `get_token`, and `request_bytes`.
Use that existing call chain directly in the assisted executor when a task needs
one bearer across metadata and all pages. The core client remains responsible
for authentication, URL encoding, TLS, origin binding, redirects and HTTP I/O.
The agent owns only the task's declared field mappings, query plan and decisions.
No generic networking, authentication, metadata-resolution or paging helper is
added to the Tax package.

Load the module only from the fixed repository-owned
`core/fusion-api/rest-api-client/scripts` directory, never from the current
working directory or an input-selected module root. Use public symbols only;
no private core helper is needed. This reference declares the Tax consumer's
call contract against the existing implementation; it adds no core API or mode.
After the active workflow's identity, privilege and authentication gates pass,
use the following existing calls in memory:

```python
from rest_client_common import (
    read_properties, props_with_scope_property, build_url, get_token, request_bytes,
)

props = read_properties(selected_properties_path)
scoped = props_with_scope_property(props, "boss_scope")
bearer = get_token(scoped, workflow_auth_options)
# For each metadata/data GET in this pass, after the checks below:
url = build_url(scoped, validated_relative_endpoint, exact_query)
content, headers, status = request_bytes(
    scoped, url, method="GET", access_token=bearer,
    headers={"Accept": "application/json", "REST-Framework-Version": "9"},
    json_body=None, timeout=remaining_socket_seconds,
)
```

`selected_properties_path` is the explicit workflow-selected profile.
`workflow_auth_options` uses the existing client's authentication option shape:
`access_token=None`, `token_cache="auto"`, `force_login=False`, and the governing
authentication workflow's `auth_code`, `redirect_url`, `open_browser` and
`callback_timeout` settings. Do not acquire a bearer per resource/page or call a
private cache reader. Keep the bearer in memory; never print, persist, hash it
into a receipt, pass it on a command line, use a token relay or select another
profile after failure. The managed cache remains restricted to the current
private signed-in session; a different named Fusion account is blocked until
independently verified by the authentication workflow.

Unlike `run_client`, `request_bytes` does not obtain/refresh a token or retry a
rejected request. On 401/403, stop this pass and return to the selected
authentication workflow. If it authorizes a recovery, discard all business-read
receipts and restart the complete preflight with its newly verified context;
permit at most one restart. No lookup failure authorizes changing privileges,
profiles, endpoint candidates or OAuth scope. No mutation retry is selected.
Catch HTTP/transport failures at the assisted boundary and record the failure
class and status without printing raw exception bodies, query values or bearer
material. A core exception is diagnostic input, not permission to retain a full
server response in a report.

## Resolve the task's declared metadata

1. GET the exact selected TaxSetup module metadata using the calls above:
   `/api/boss/data/objects/ora/erpCore/taxSetup/v1/$openapi`.
   Require actual HTTP 200 and a well-formed OpenAPI 3 document. Inspect only the
   owning task's explicitly listed resource candidates.
2. For an advertised GET candidate, GET its resource-level metadata through the
   same client/context at `.../v1/$openapi/<advertised-resource>`. Do not enumerate
   guessed deployments or resources. Examine local JSON references and `allOf`
   only; reject external, cyclic, conflicting or unreadable schema definitions.
3. The agent must establish the advertised server/module path, deployment and
   locale, required response-field meanings and exact filter searchability.
   Validate an advertised server against the selected HTTPS origin, effective
   port and exact module. Reject userinfo, query/fragment, traversal and another
   origin before constructing a relative GET path. Do not ask the implementation
   user to choose a deployment or infer one from a quarterly release.
4. Require the task's complete identity, owner, effectivity and projection
   fields. Confirm `$filter`, `$limit`, `$offset` and any requested sort/field
   parameters in current metadata. Use only the exact task-approved key filter;
   escape embedded single quotes by doubling them. If an allowed key component
   is returned but not searchable, use only the task's explicitly approved
   parent/code filter and compare the rest locally. Never widen beyond that
   declared scope. Missing metadata is a capability blocker; 401/403 is not
   resource absence or permission to try another candidate.

Oracle's [Access Metadata](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Access_Metadata.html)
documents module/resource GET metadata. 26D was the latest accessible topic
checked on 2026-12-01; the 27A topic was inaccessible. This establishes the
metadata format, not a particular instance's Tax resource or field availability.
Metadata interpretation is an assisted step; it is not an automatic mode of the
existing client or proof that a live data check has already run.

## Execute and reconcile every page

The agent, not an absent batch helper, owns the page loop over `request_bytes`.
Keep the same `scoped` properties and bearer for the entire pass. Start at offset
zero, keep the validated endpoint/filter/field mapping and advertised ordering,
and pass queries to `build_url` as separate key/value values. Require actual
HTTP 200, a JSON `items` array and boolean `hasMore` on every data response.
Advance `$offset` by the rows actually returned, not the requested `$limit`.
Continue until `hasMore=false`; the first page never proves absence by itself.
Stop on malformed pages, an empty page with `hasMore=true`, repeated pages/IDs,
missing required fields or inconsistent keys. Use an advertised stable unique
sort where supported; if complete stable coverage cannot be established, keep
the check unresolved. Compare every returned key, owner and interval, including
fields compared locally after an approved exact parent/code filter.

Use a page size no greater than 100, at most 100 pages per logical lookup and a
180-second full post-authentication preflight budget. Check limits before and
after every call and pass a socket timeout no greater than 60 seconds or the
remaining budget. The core timeout bounds socket inactivity, not the total body
read. The selected assisted executor must enforce the outer wall-clock deadline
around the read pass and cancel a stalled call. If its bounded execution facility
is unavailable, stop before live execution with an environment capability gap;
do not add a pillar HTTP wrapper. On timeout record target, resource, last
completed page, elapsed wait and next action. Do not keep incomplete absence or
prerequisite decisions.

After every required read in the pass succeeds, create the task's sanitized
local receipt: environment, run/pass ID, retrieval times, metadata endpoint and
structural hash, exact field/filter mappings, page/row counts and necessary
identity/date outcomes. Preserve existing `same_run_boss_reads` and formula
`contract`/`equals` receipt shapes. They are local evidence assembled from this
procedure, not client flags. Mark completeness only after the final page and
all comparisons pass. Persist no raw unrelated rows, metadata examples/defaults,
credentials or tokens. Recheck required identities and effectivity before
Data Loader preview; setup writes retain their existing owner and approval route.
