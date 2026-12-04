# Profile Options

## Purpose and Sources

Use this reference for two distinct workflows:

1. Read effective profile values for the authenticated user's current Fusion
   session through the published `profileValues` resource.
2. Read profile definitions and create, update, or delete their site, product,
   or user-level values through the internal `profileOptions` CRUD resource.

The first workflow is documented in [Profile Values REST
Endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-profile-values.html).
The second is based on the provided export of the internal **Profiles CRUD REST
Service** page (introduced in Rel13 19.10). The parent `profileOptions`
resource is read-only; only its value child resources are mutable.

Release check: Oracle's [Applications Common books entry point](https://docs.oracle.com/en/cloud/saas/applications-common/index.html)
resolved to 26D on 2026-11-11. The public 26D Profile Values page documents
session-value reads, not the internal `profileOptions` CRUD contract. The CRUD
paths below retain their supplied internal-service source; they are not
claimed to be publicly documented 26D endpoints.

## 1. Read Effective Profile Values

`profileValues` resolves values for the current user session. Use it to verify
the effective value Fusion will use, not to update a configured value. It only
returns profiles in the securing categories `ORA_FND_ANON_REST_ACCESS` or
`ORA_FND_AUTH_REST_ACCESS`; a missing result does not prove that a configured
value is absent. Verify a saved configuration through its level-specific child
resource instead.

| Operation | Method | Endpoint |
| --- | --- | --- |
| Get all effective profile values | `GET` | `/fscmRestApi/resources/11.13.18.05/profileValues` |
| Get one effective profile value | `GET` | `/fscmRestApi/resources/11.13.18.05/profileValues/{profileValues_Id}` |

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/11.13.18.05/profileValues

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/profileValues/<profileValues_Id>'
```

`profileValues_Id` is only valid for this resource. Do not use it in a
`profileOptions` URL.

## 2. Manage Configured Profile Option Values

The `profileOptions` parent exposes the definition, keyed by
`ProfileOptionName` (the internal profile code), and its values. It has a
`ProfileNameFinder` that requires `ProfileOptionName`. The parent has these
read operations:

| Operation | Method | Endpoint |
| --- | --- | --- |
| Describe service metadata | `GET` | `/fscmRestApi/resources/11.13.18.05/profileOptions/describe` |
| Get a profile definition and values | `GET` | `/fscmRestApi/resources/11.13.18.05/profileOptions/{ProfileOptionName}` |

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/11.13.18.05/profileOptions/describe

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/profileOptions/<ProfileOptionName>'
```

The parent response identifies whether each level is enabled and updatable:
`SiteLevelEnabled`, `SiteLevelUpdatable`, `ProductLevelEnabled`,
`ProductLevelUpdatable`, `UserLevelEnabled`, and `UserLevelUpdatable`. Verify
the relevant pair is `Y` before attempting a value write.

### Level-Specific Child Resources

| Level | Child resource | Key and value fields | Supported operations |
| --- | --- | --- | --- |
| Site | `siteProfileOptionValues` | Item key `SITE`; `ProfileOptionValue` | `GET`, `POST`, `PATCH`, `DELETE` |
| Product | `productProfileOptionValues` | Item key `LevelValue` (application short name); `ProfileOptionValue` | `GET`, `POST`, `PATCH`, `DELETE` |
| User | `userProfileOptionValues` | Item key `UserName`; create body uses `LevelValue` (user GUID) and `ProfileOptionValue` | `GET`, `POST`, `PATCH`, `DELETE` |

The internal service defaults the site level's hidden key fields to
`('SITE', 'SITE')`; the `SITE` item therefore has at most one value. Product
and user child records represent their respective application or user scope.

### Site-Level Read and Update

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/profileOptions/<ProfileOptionName>/child/siteProfileOptionValues'

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/profileOptions/<ProfileOptionName>/child/siteProfileOptionValues/SITE' \
  --method PATCH \
  --body '{"ProfileOptionValue":"N"}'
```

### User-Level Read, Create, and Update

The user child resource uses `UserName` in its item URL, but its create body
requires the user's GUID as `LevelValue`. Resolve that GUID first through the
service's `profileUsers` resource; do not use a display name as the GUID.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/profileUsers/<UserName>'

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/profileOptions/<ProfileOptionName>/child/userProfileOptionValues' \
  --method POST \
  --body '{"LevelValue":"<UserGuid>","ProfileOptionValue":"Y"}'

python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  '/fscmRestApi/resources/11.13.18.05/profileOptions/<ProfileOptionName>/child/userProfileOptionValues/<UserName>' \
  --method PATCH \
  --body '{"ProfileOptionValue":"N"}'
```

For the documented create-or-update form, use `POST` to the user child
collection and add `--header Upsert-Mode=true`; still resolve `UserGuid` first.

### Product-Level Values

Use the product child collection below. The item's `LevelValue` is the target
application short name. Retrieve the profile and child record first, then use
the returned item link or that documented level value for a write.

```text
/fscmRestApi/resources/11.13.18.05/profileOptions/{ProfileOptionName}/child/productProfileOptionValues
/fscmRestApi/resources/11.13.18.05/profileOptions/{ProfileOptionName}/child/productProfileOptionValues/{LevelValue}
```

## Preconditions and Safety

The internal service identifies `FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV` as
the permission governing CRUD operations. Fusion enforces that permission on
the actual request. This skill does not provide a privilege-introspection
command and does not require a separate privilege attestation, role export,
administrator confirmation, or security-console lookup before execution.
Caller instructions to require or verify this privilege delegate to this
authorization handling when they select this core skill.

Successful login, a successful GET, and enabled/updatable level flags do not
prove write authorization. Record authorization as not independently verified
until the approved operation returns; missing standalone evidence is not an
authorization denial. A known, unresolved authorization denial for the same
identity, environment and operation must be resolved before another attempt.
Do not use a test write, no-op PATCH, or unrelated operation to probe privilege.

### Approved Write and Saved-Value Verification

1. Resolve the target environment and authenticated identity through the
   selected shared REST/authentication route. Validate the exact profile code,
   level and scope key, customer-requested value, and any caller's business
   validation rules. An unspecified value is an input blocker, not a default.
2. Read the profile definition and the selected child collection/item. Require
   the level's enabled and updatable flags to be `Y`. Resolve exactly one
   existing child for an update; establish absence through a successful,
   complete collection read before planning creation. A failed lookup is not
   evidence of absence. Stop on ambiguity or unsupported metadata.
3. For a create/update, if the configured value already equals the requested
   value, report no change with read evidence. Otherwise prepare one operation:
   PATCH the resolved child item, or POST to the documented child collection
   for a missing value. For a requested delete, resolve the exact existing
   child item and prepare DELETE; confirmed absence requires no write.
   Keep the parent read-only. User-level creation still requires its resolved
   GUID. Do not invent an upsert or switch operations after a failed write.
4. Present the exact target environment, profile code, level/key, current and
   proposed values, method, endpoint and request body. Obtain explicit approval
   immediately before that operation. Any existing workflow prerequisite or
   caller-specific approval still applies; this authorization policy does not
   waive those gates.
5. Invoke the declared shared REST client once with the approved operation.
   Fusion's response determines whether the operation is authorized. Do not
   retry a mutating request automatically, including after HTTP 401 or 403.
6. After create/update success, GET the same configured child item and compare
   `ProfileOptionValue` with the approved value. For delete, verify absence
   through a successful, complete selected-child collection read.
   Report saved-value verification
   separately from write success. On a mismatch or failed read-back, report
   unverified state and the observed response; do not repeat the write. Session
   effective-value verification may require re-login and cannot substitute for
   this configured-value read-back.

### Failure Classification

| Observation | Disposition |
| --- | --- |
| Login/reads succeeded; no independent privilege evidence; no denial | Continue metadata validation and approval. Do not report a missing privilege or introduce a privilege-evidence blocker. |
| HTTP 401/403 on a read | Let the shared REST client perform its one permitted authentication refresh/retry; if still rejected, stop and report the observed authentication/authorization failure. |
| HTTP 401/403 on the approved write | Stop, retain status and request ID, and report `auth_expired_or_invalid` / `authorization_or_privilege` as applicable. Do not assert the exact missing privilege from a 403 alone. No automatic write retry. |
| Write transport failure or unknown outcome | Report `transport_or_environment`, reconcile the configured child through the declared read route, and obtain explicit approval before any new write attempt. |
| Write succeeded; read-back failed or differs | Record write success and incomplete/failed saved-value verification separately. Preserve evidence and stop without replaying the write. |

Return the HTTP status, response summary, and ECID or request ID when present.
Do not log OAuth tokens, Authorization headers, or a sensitive profile value.
