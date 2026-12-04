# Generic lookup REST writes

Use operation-specific contracts for type POST/PATCH and code creation. Read the
selected parent and use its returned identity for code creates and type updates.
A new type uses the root collection after an exact absence check. The caller owns
business policy, approval and fresh verification.

Lookup-code updates are unsupported. Reject them before authentication or preview
with `CODE_UPDATE_UNSUPPORTED`; do not send code PATCH, reuse an old passed receipt,
or substitute create, upsert, FSM import or Core delegation.

Before preparing a code POST, apply the task's routing rule: resolved
ViewApplicationId 200 requires [FSM import](fsm-code-create.md). No direct lookup
REST code creation is permitted for that view, regardless of parent origin,
configuration or REST access setting. The code POST contract below is only for
other resolved views. Type POST and type PATCH remain supported.

## Field contracts

| Operation | Selected top-level business fields |
|---|---|
| Type POST | LookupType, ViewApplicationId, ModuleId, Meaning, Description, CustomizationLevel U; see the type-create workflow |
| Code POST | LookupCode, ViewApplicationId, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag |
| Type PATCH | Meaning, Description, ModuleId; configuration and security fields are not task edits |

For code POST, LookupCode and ViewApplicationId identify the new code under the
resolved parent; Meaning is nonnullable. EnabledFlag has documented default Y.
Meaning has maximum length 80, Description 240, Tag 150 and LookupCode 30.
ModuleId has maximum length 32. Meaning and ModuleId cannot be null.
Description, Tag, StartDateActive, EndDateActive and DisplaySequence are nullable.
Dates use YYYY-MM-DD calendar strings; DisplaySequence is an integer with
documented precision 18. Audit fields are
read-only. Nested translations and lookupsDFF have separate contracts.

The Generic code top-level schema does not expose SetCode, SetId or
ChangeSinceLastRefresh. Do not copy fields from another lookup category.
ReferenceGroupName is absent from the Generic type write schema.

Keep PATCH bodies limited to requested writable changes. Send an explicit null
only for a selected nullable field. Preserve lookup identities and use returned
opaque parent and child links.

Code POST documents Upsert-Mode. For Payables REST code create outside view 200, omit the header or set it
to false; upsert is not a selected task operation. A create-only request must
not silently change an existing code.
View-200 code create uses FSM instead and follows the task's
[code absence policy](../SKILL.md#view-200-code-absence-checks); no code-absence
check or user proof request applies to view-200 creation. This exception does not
enable code updates. Reject update intent before selecting any write transport.
The same no-upsert rule applies to type POST. Its [separate workflow](generic-type-create.md)
defines required fields, absence/module evidence and verification; do not apply
code-create required fields or existing-parent policy to a new type.

## Type-create constraints

For type POST, ViewApplicationId is create-time, nonnullable integer/int64
(precision 18), not read-only, with no published value enumeration. This permits
preparing 200 but does not certify deployment-specific execution. ApplicationId
and ApplicationShortName are read-only and must not be sent.

Check the selected environment's service
description when runtime customizations affect its schema.

## Write transport

Follow the [authenticated-account contract](../../references/authenticated-actor.md).
All supporting reads and saved-value verification use [guarded REST](../../scripts/guarded_rest.py)
with the Lookups task code and the selected actor. Retain the same ActorGate
through the operation; include its resolved username in the existing preview.
Before an approved write, use a gate whose expected username is that approved
account. Every replacement token must resolve to it before use.

Reject code-update intent before selecting this transport, even if an older
receipt or approval exists. For supported operations, require the current task
checker to pass for the exact preview. FSM_IMPORT_REQUIRED is a stop for this REST path, not an overrideable
warning; follow the FSM workflow without issuing a code POST.

Use the [Payables origin preflight](../scripts/write_transport.py)
function `open_authenticated(request, approved_origin=origin, actor_gate=gate,
properties=properties, access_token=token)` for a
single approved write. It delegates the request to the unchanged
[Core trusted transport](../../../../../../core/fusion-api/rest-api-client/scripts/trusted_http.py)
using Core's default request timeout. Obtain the token in memory through
[Core OAuth](../../../../../../core/auth/fusion-oauth-authentication/SKILL.md) before the final
preview/approval and verify it with that gate. Build a urllib.request.Request with the approved method,
JSON bytes, Content-Type application/json and in-memory Authorization header.
Derive approved_origin independently from the selected trusted environment
profile. Require a credential-free HTTPS origin with a valid DNS hostname or IP
address and optional port, without a path, query or fragment. Resolve the returned
resource path (or the documented root collection for type POST) against that origin
and call the Payables helper's validate_destination(url, approved_origin)
before attaching credentials. Do not accept an origin supplied by a response link.

The shared function neither refreshes tokens nor retries writes, and rejects
write redirects. Keep writes on this task's declared helper. The Core CLI's
cached-token 401/403 refresh and retry is limited to GET and HEAD; persistent
failure stops. POST, PATCH and DELETE failures propagate without replay.
A rejected token requires reauthentication and fresh approval before another
write attempt. Do not add transport retry loops, and reconcile an uncertain
write by GET before proposing recovery.

Return sanitized status, request ID/ECID when available, endpoint, failure class
and next action to the caller. Never print the token, request headers, raw
response body or exception text containing protected values. The caller owns
durable execution evidence and comparison with fresh saved state.
