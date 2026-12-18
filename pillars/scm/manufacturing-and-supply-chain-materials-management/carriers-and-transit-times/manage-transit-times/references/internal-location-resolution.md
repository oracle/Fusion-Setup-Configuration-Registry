# Internal-location name resolution before loader preparation

Use this procedure for Manage Transit Times when a selected project workflow
authorizes source preparation and a user supplies an internal-location name.
It is not a standalone authorization for Fusion calls or Data Loader submission.

## Contract and source

Oracle's [Get all locations REST reference](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-locationslov-get.html)
documents the read-only locationsLov collection, queryable LocationName,
LocationId, LocationCode, SetName and effectiveDate.
The API's LocationCode is a technical code; do not substitute the display name
or copy values from documentation examples.

## Preflight and applicability

1. Reuse the selected project's generated task context and active Run Book
   binding. Confirm the configured Fusion origin matches that binding, the
   requested operation and source values, and service scope before lookup.
   Authentication is owned by core.auth.fusion-oauth-authentication.
2. Process Origin and Destination independently. Normalize the supplied type
   label using the live loader metadata: Internal Location maps to LI. Only LI
   sides select locationsLov. Zone, Geography and External Location sides keep
   their own type-specific preparation; never resolve them as internal locations.
   SA/ST external source subtypes do not select locationsLov either.
3. Check the live loader attributes for the selected side's InternalLocationId,
   InternalLocationCode and InternalLocationSetName before mapping output.
   Missing attributes or an uncertain schema are blockers, not permission to add
   arbitrary columns. A supplied internal-location ID on a non-LI side is a
   conflicting input to resolve with the user, not a value to silently erase.
4. The internal-location foreign-key registration must use the dedicated code
   and set inputs. If it still resolves from a shared Origin/Destination input
   on a non-LI row, record the applicability blocker and have the registration
   corrected. This procedure cannot condition or disable a server lookup.

## Live lookup

Read core/fusion-api/rest-api-client/SKILL.md and its
references/fusion-rest-api.md. Delegate all reads to its fusion_rest_client.py;
do not implement another OAuth or HTTP client, hardcode a host, or use SQL.
Use the standard service and its managed external OAuth cache.

For each distinct LI name, issue a GET to:

```text
/hcmRestApi/resources/latest/locationsLov
```

Example using a synthetic location name, run from the repository root:

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/latest/locationsLov \
  --method GET \
  --header REST-Framework-Version=9 \
  --query "q=LocationName='Example Depot'" \
  --query fields=LocationId,LocationName,LocationCode,SetId,SetCode,SetName,ActiveStatus,EffectiveStartDate,EffectiveEndDate \
  --query onlyData=true \
  --query limit=100 \
  --query offset=0
```

Pass query parameters as separate argument values, with normal URL encoding by
the shared client. Escape a quote inside the location name by doubling it in the
Fusion filter literal; use argument arrays or proper shell quoting, never raw
user-text interpolation. Apply effectiveDate when the implementation specifies
an as-of date, and use that same date for every page and candidate comparison.
Without an explicit date, use the API's default effective-date selection and
record the check time; do not invent an implementation date.

Require a valid collection envelope with items and boolean hasMore. Follow all
pages by advancing offset by the number of returned rows while retaining the
same filter, fields and effectiveDate. hasMore=true with an empty page, malformed
data, timeout, denied access or a failed page blocks resolution. Do not treat a
partial page as proof of uniqueness. Reuse a result only within the same
preparation run, environment, date and explicit set scope.

## Match and map

Match LocationName exactly to the supplied name. Do not use a prefix, fuzzy
match, first row, lowest ID or a value from an earlier failed submission.
Use any user-supplied set qualifier to disambiguate the returned candidates;
never assume Common Set. Require one active, effective result with a positive
LocationId and nonblank LocationCode and SetName. Conflicting effective records
or multiple matching sets require clarification with their set names and safe
location context. No match requires a corrected name or access/setup diagnosis.
Do not fabricate a location or broaden scope automatically.

| Side type | Source response | Prepared loader attribute |
|---|---|---|
| Origin LI | LocationId | OriginInternalLocationId |
| Origin LI | LocationCode | OriginInternalLocationCode |
| Origin LI | SetName | OriginInternalLocationSetName |
| Destination LI | LocationId | DestinationInternalLocationId |
| Destination LI | LocationCode | DestinationInternalLocationCode |
| Destination LI | SetName | DestinationInternalLocationSetName |

Keep IDs lossless as decimal strings in loader population JSON; do not round
large identifiers. If an ID, code or set was explicitly supplied, compare it to
the lookup result and stop on disagreement rather than overwriting it.
Preserve the user-facing Origin/Destination and the original requested type.
In child shippingMethods rows retain the same parent user-key values so the
association continues to identify the prepared transit-time parent. Do not
insert parent-only InternalLocation attributes into child sections unless the
live child schema explicitly supports them.

## Loader handoff and failures

Create a new population artifact and populated workbook through
core.data-loader's generate_sample_dat.py --populate-json workflow, after the
live metadata and reference resolution have succeeded. The name lookup is a
separate preparation step: the sample generator itself does not discover
existing product records or perform these lookups.

Then start a fresh task-bound Data Loader session. Lookup completion does not
certify absence of a duplicate transit time, server foreign-key applicability,
successful import or load privileges. Follow any catalog-backed task validation
and the loader's immutable preview and approval rules. If a source needs changing
after capture, cancel that session and validate the new source; do not alter
captured records or reuse old approval. This flow performs no direct REST write.

Report input, ambiguity, catalog, auth/authz, transport, timeout and persistence
failures separately. Use only the shared client's permitted managed-token read
recovery; do not retry other failures blindly or fall back to stale lookup data.
Never automatically retry an upload or load. Persist only the selected mapping,
check time, source and target artifact references, and redacted run diagnostics
in the selected project and its artifact index/token log. Never persist tokens,
authorization headers or credential configuration in source or evidence files.
