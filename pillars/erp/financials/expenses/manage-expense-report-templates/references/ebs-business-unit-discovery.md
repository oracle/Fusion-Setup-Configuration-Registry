# EBS business-unit discovery

This optional enrichment step resolves missing Fusion BU names during EBS
intake. It delegates GETs to `core.fusion-api.rest-api-client`; it neither adds
network access to `ebs_intake.py` nor submits setup changes. Existing incomplete
workbooks/source reviews can remain blocked while this lookup runs.

## Environment selection

This route works with any configured Fusion environment that exposes this
endpoint and grants the selected user access. It is not tied to a pilot pod,
BU name, numeric ID, OAuth client or user account. Pass the active environment's
properties file explicitly using `--properties`; core resolves the relative
REST path against that profile's `restBaseUrl` and uses its standard Fusion
`scope`, OAuth settings and profile-specific external token cache.

Before each run, match the profile's `environment` and normalized `restBaseUrl`
to the selected project's Run Book binding. If they differ, stop and select or
initialize the correct project/environment through the router; never reuse a
Run Book, discovery result or mapping from another destination. Keep secrets
in core-approved private storage outside the repository. Do not put a pod URL,
credentials, user name, BU name or source-org mapping into this reusable skill.
A new environment needs its own lookup and mapping evidence. Do not promise
access until its request succeeds; a failed request is not an empty BU list.

## Before the GET

Require the selected initialized project, exact target environment and standard
Fusion origin, current task catalog identity/availability, an active Run Book,
and accepted prevalidation or the user's registered skip for the same scope.
Reuse the requested authenticated identity and core's managed external token
cache. Check the known privilege evidence; the live read must succeed before
claiming BU visibility. Read the core REST client skill and its standard Fusion
contract. No Fusion Common scope is needed for this standard REST endpoint.
Persist the requested operation, source org identity, environment, current
binding, output paths and selection basis in a new project artifact directory.
Missing lifecycle/field controls do not block discovery, but remain import issues.

## Request and pagination

Use only GET `/fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV` with
`REST-Framework-Version: 9`, `onlyData=true`, a bounded `limit` (for example 100),
and `offset=0`. Request `BusinessUnitId,BusinessUnitName,ActiveFlag,PrimaryLedgerId`.
From the repository root, with caller-resolved paths:

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV \
  --method GET --service standard --properties "$PROPERTIES" --token-cache auto \
  --header REST-Framework-Version=9 --query onlyData=true \
  --query fields=BusinessUnitId,BusinessUnitName,ActiveFlag,PrimaryLedgerId \
  --query limit=100 --query offset=0 --timeout 60 --output "$PAGE_OUTPUT"
```

Read all pages, advancing by the returned row count, with a new output path for
each page. Verify items is an array, count matches its length, hasMore is a
boolean and the returned offset matches the request. Stop on an empty page
with hasMore=true, duplicate BU IDs, malformed identities/active flags, failed
HTTP status or inconsistent pagination. Accept positive integer IDs or decimal
ID strings (the latter are returned with REST framework version 9); retain
the exact identifier and compare its canonical decimal text for duplicates.
Bound a discovery run to 100 pages;
if still incomplete, retain the next offset and report incomplete evidence,
never absence. Do not follow response links as alternate hosts/endpoints.
Core owns the single cached-token 401/403 recovery; stop on other failures.

A known **Fusion** BusinessUnitId may be looked up with `q=BusinessUnitId=<id>`
using a validated positive integer. For a known name, use core's query contract
and escape embedded apostrophes by doubling them. Never insert an EBS org ID
as a Fusion ID filter merely because it is numeric. With only an EBS ID, list
available BUs and request one mapping selection. Do not invent a source name.

## Selection and evidence

Only active rows (`ActiveFlag` boolean true) are eligible. Retain inactive rows
as evidence but do not offer them as valid choices. A user-supplied Fusion ID
or existing approved crosswalk can resolve one exact active result without
asking again. A source organization name can suggest an exact-name candidate;
without a trusted crosswalk or prior same-name mapping authorization, ask the
user to confirm that candidate. Numeric coincidence, fuzzy similarity, list
order or a single returned BU does not prove EBS organization equivalence.
Show concise candidate names/IDs or a complete local list when long. Ask one
mapping question, using the retrieved names instead of asking for an unknown
free-text name. No matches means no accessible match, not proof the BU is absent.
Creating a BU requires its separate routed setup workflow.

Persist pages and discovery evidence under the current project's artifacts/:
`purpose=ebs_bu_discovery`, timestamp, exact environment/origin, endpoint,
query/page parameters, HTTP status, complete flag, active candidates,
source identity, selected target (or null), and mapping decision reference.
Do not store credentials or tokens. Record/register the run and token usage;
on failure include stage, failure class and next action. Do not mark discovery
as baseline-bound validation or import readiness. After selection, write
`business_units.<source_org_key>=<exact Fusion BU name>` in the mapping JSON,
retain the Fusion ID in decision evidence, regenerate/reparse the workbook,
and continue remaining corrections. Re-fetch the selected BU through the
existing fresh-baseline destination-reference contract before packaging.

## Documentation evidence

The [Financials documentation landing page](https://docs.oracle.com/en/cloud/saas/financials/index.html)
resolved to 26D on 2-Nov-2026. The 26D operation page was unavailable; the
[26C Get all business units contract](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-finbusinessunitslov-get.html)
documents the endpoint, fields and pagination used here. Confirm response
shape on the selected pod; this reference does not establish its release or
certify FSM import behavior.
