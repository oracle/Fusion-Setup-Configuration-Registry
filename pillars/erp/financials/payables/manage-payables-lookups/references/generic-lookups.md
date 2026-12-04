# Payables Generic Lookups

## Read contract

Use Generic Lookups REST when a task must access a lookup through a generic
lookup view. The collection GET's `LookupTypeFinder` and `PrimaryKey` finders both accept `LookupType`
and `ViewApplicationId`. Catalog prose about `ApplicationCode` is not authority
for an `ApplicationCode` finder or finder variable on this GET operation.

## Selected Payables endpoints

| Resource | Operation | Method | Endpoint |
| --- | --- | --- | --- |
| Generic lookup | List, create | `GET`, `POST` | `/fscmRestApi/resources/11.13.18.05/genericLookups` |
| Generic lookup | Get, update | `GET`, `PATCH` | `/fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}` |
| Lookup code | List, create | `GET`, `POST` | `/fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}/child/lookupCodes` |
| Lookup code | Get | `GET` | `/fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}/child/lookupCodes/{LookupCode}` |

Use the returned `genericLookups_Id` or exact returned item link; the parent
identity is opaque. Do not construct it from a lookup type, application ID,
display name, or guessed composite encoding.

Apply the same opaque-identity rule to child items. The child GET contract
allows the `{LookupCode}` path value to be a hash. Match the business
`LookupCode` in the child collection, then follow its exact returned item link.
Never interpolate the business `LookupCode` into an item URL merely because
the path placeholder has that name, and never generate either parent or child
hash values.

Lookup-code updates are unsupported in this task. Do not select the child PATCH
operation or treat Core's endpoint inventory as permission to enable it.

## Usage

For code creation, resolve the parent first. ViewApplicationId 200 selects
[FSM code creation](fsm-code-create.md), not the child POST listed in the generic
endpoint inventory. GET and lookup-type PATCH remain available; code updates do not.

An explicit new Generic type request follows [type creation](generic-type-create.md):
choose the intended view, check exact absence and validate the Payables module.
The existing-type identity discovery below must not be used to require that new
type to already exist. Absence alone never selects the create operation.

First inspect the service description and require the caller's exact
`LookupType`. Honor an explicitly supplied integer `ViewApplicationId`; otherwise
use identity discovery below. Do not guess the view from a lookup name or
application label. AP ownership is not a default view of 200, and another
type's view is not evidence for a newly named type.

## Identity discovery

This Payables route reuses [Core Apps Common Lookups](../../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
and its existing REST client/authentication. Core's general category discovery
is available for category-selection requests. For this task's Generic workflow,
use the documented collection `q` filter to inspect exact-type candidates
without restricting the view, rather than selecting the first category match.
The collection GET contract exposes `q`, paging and the returned ownership fields.
Check the environment's describe response for queryable LookupType before use.

```bash
python3 pillars/erp/financials/payables/scripts/guarded_rest.py \
  --task-code AP_MANAGE_PAYABLES_LOOKUPS \
  /fscmRestApi/resources/11.13.18.05/genericLookups \
  --query "q=LookupType='PAYABLES_TEST'" \
  --query 'orderBy=LookupType,ViewApplicationId' \
  --query 'limit=100' --query 'offset=0'
```

Apply the [authenticated-account contract](../../references/authenticated-actor.md).
For later requests, supply the resolved account with `--expected-username`.
Keep response handling in memory; redact protected values before persisting
required evidence through the task's declared project artifact services and
their selected-project path checks. Do not use the native REST `--output`
option or shell redirection as an alternate persistence route.

PAYABLES_TEST is a synthetic exact name, not a default. Pass query values as
arguments through Core's URL encoder, not by concatenating a URL. For names
containing query/finder syntax characters, establish documented literal escaping
before execution; do not interpolate or classify the name itself as invalid.
Omit finder and any ViewApplicationId/ApplicationId filter for discovery. Read
all advancing pages, even after a candidate is found; estimated totalResults
or one visible page cannot establish uniqueness. Retain returned links and
LookupType, ViewApplicationId, ApplicationId, ApplicationShortName, ModuleId and
CustomizationLevel with their request/response provenance. Do not use onlyData
or discard opaque links needed for the later parent binding.

Validate the complete saved discovery pages using the task-local helper:

```bash
python3 pillars/erp/financials/payables/manage-payables-lookups/scripts/generic_lookup_context.py \
  --lookup-type PAYABLES_TEST --discover-identity \
  --response-page '<protected-temporary-page-0.json>' \
  --output '<new-identity-receipt.json>'
```

Repeat response-page for every page. A single exact identity resolves its view
automatically, preserving owning ApplicationId separately; this is not write
approval. Distinct type/view candidates return AMBIGUOUS: show their view IDs
and owning application IDs/names and ask the user to select. Do not silently
prefer 0, 200, AP ownership, or the first result. Repeated identical type/view
rows, incomplete paging, missing ownership fields, unexpected types or unknown
configuration are evidence errors, not a user choice. Zero complete matches
means not found in the authorized visible scope; report it without requesting
SQL or inventing an ID. A 401/403 stops as auth/authz, never as not found.

After unique discovery or user disambiguation, select parent evidence under
[ora_reference_lookups.md](../ora-resource/ora_reference_lookups.md). For view-200
code creation, sufficient current task-export evidence avoids an additional
parent REST read. When those rules require REST parent resolution, run the
exact finder below using the selected integer ViewApplicationId. Require the fresh parent to agree with
the discovered identity and application/module evidence. If it changed, stop
and resolve the new ambiguity. Verify Payables ownership separately before
continuing task operations; a uniquely found non-Payables parent is not silently
adopted. Bind the code collision check, policy preview and approval to that exact
parent. No writes occur during discovery and no category switch is an error
recovery fallback. An explicitly requested different category remains routed
to Core's corresponding contract.

## Exact parent resolution

When the reference rules select REST parent resolution, use `LookupTypeFinder`
for the scoped collection query, or `PrimaryKey` with the
same two variables for an exact parent query. Replace the placeholders below
with the reviewed caller values; these examples do not select an application.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/11.13.18.05/genericLookups/describe

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/11.13.18.05/genericLookups \
  --query 'finder=LookupTypeFinder;LookupType=<exact type>,ViewApplicationId=<explicit integer>'

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/11.13.18.05/genericLookups \
  --query 'finder=PrimaryKey;LookupType=<exact type>,ViewApplicationId=<explicit integer>'

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/genericLookups/<genericLookups_Id>'

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/genericLookups/<genericLookups_Id>/child/lookupCodes'
```

Check the returned `LookupType` and `ViewApplicationId` against the requested
pair exactly, and inspect every result page before deciding absence or
uniqueness. Continue to an existing parent only with one exact match. Zero
matches means no resolved parent, not permission to create one or try another
view; multiple matches block as ambiguous. A `401` or `403` is an authentication
or privilege failure, not absence: stop and report it.

Do not use a generic lookup to bypass a failed Common or Standard lookup
authorization check. For a write, verify the exact lookup type/view identity;
retrieve the current type before a type update and apply the selected operation's
required checks. Reject code-update requests at intake. Consult
that write operation's own body and
mutability contract, and obtain explicit approval. Collection GET finder
metadata does not establish write support, writable fields, or write defaults.
Do not retry a mutating request automatically. Use the operation-specific
[write contracts](generic-lookup-writes.md) when preparing a request body.

## Saved-Response Context Check

For the code's creator, use the [code audit read](lookup-code-audit.md).
Parent configuration context does not contain or prove code-level CreatedBy.

After the selected workflow completes the shared-client GET and all pages,
validate the raw saved collection bodies with the Payables-owned checker:

```bash
python3 pillars/erp/financials/payables/manage-payables-lookups/scripts/generic_lookup_context.py \
  --lookup-type '<exact type>' --view-application-id <explicit integer> \
  --response-page '<page-0.json>' --response-page '<next-page.json>' \
  --output '<new-context-receipt.json>'
```

Supply only the pages actually returned, in order starting at offset zero.
Each page must expose `items`, integer `offset`, `count`, positive `limit`,
and boolean `hasMore`; count must equal items length, offsets advance by
count, and the last page must close paging. Require exactly one returned
parent with the requested identity and a known `CustomizationLevel`. Unknown,
missing, lower-case or malformed configuration is unresolved, never a default
`U`. A finder delimiter (comma/semicolon) requires documented representation;
the checker cannot invent escaping or classify such a product key as invalid.

The pure API is `check_generic_lookup_context(response_pages, *, lookup_type,
view_application_id)`. Receipt format remains `core-generic-lookup-context-v1` for compatibility;
`RESOLVED` returns portable identity and configuration in `reference_context`.
`UNRESOLVED` returns safe error codes without server body, opaque links or
credentials. Output files are exclusively created, not overwritten.

The receipt always states `live_execution_verified=false`: saved JSON is not
proof of authenticated current data. The calling workflow must retain target,
privilege, request/response provenance and freshness evidence separately.
Configuration labels are U = User, E = Extensible and S = System;
operation permission belongs to the caller's source-backed policy, not this
technical identity checker. Parent context does not resolve a child's
predefined status, reference set or permission to change a child.
