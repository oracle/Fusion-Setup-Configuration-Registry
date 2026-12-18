# Capture lookup evidence through the declared core reader

Missing, expired, mismatched or structurally incomplete qualification cannot
establish an invalid customer reference. The baseline, period-profile and
paginated-collection reference checker reports such authority as pending
evidence and stops before matching against that unqualified collection.
Other lookup adapters retain their own fail-closed contracts.
Create preparation shares the same identity/profile
checks in its bounded early phase, then still requires full native/reference
validation. This changes neither acquisition routes nor receipt timestamps.

Use scripts/capture_lookup_evidence.py at this task's routed reference-acquisition
step, after the active project, target, privileges and authentication prerequisites
are satisfied. It delegates every HTTP request to the existing standard-service
core/fusion-api/rest-api-client/scripts/fusion_rest_client.py. It has no alternate
HTTP client, credential handling, arbitrary endpoint, write method or namespace
fallback. Read that core skill and its standard Fusion REST instructions first.
The wrapper does not create a new approval requirement for these declared GETs.

## What it records

For each selected collection the wrapper records the actual local clock before
the core call and after the successful response is observed, HTTP 200 and the
raw response-byte hash. It follows count/offset/hasMore through complete pages,
advancing offset by actual item count. Malformed fields, duplicate identities,
wrong offsets, an empty nonterminal page, HTTP failure or bounded-page overflow
block capture. The actual target pages and route feed the existing responseSha256
receipt contract. Localized meanings are kept exactly as returned.

capturedAt is the first request start: a conservative acquisition-age bound.
lookupAcquisition includes both requestStartedAt and responseObservedAt for every
page and the collection completion time. It does not derive dates from file
mtime, a later qualification time or an unrecorded earlier call. The explicit
maxAgeSeconds is chosen for the active workflow; capture blocks if its own
collection run exceeds that window. Existing export/other-reader receipts retain
their original timestamps when merged.

Raw JSON responses saved before this wrapper existed do not establish their
acquisition timestamps. Do not relabel them with the current time or import them
through a pretend capture mode. If no genuine retained acquisition bounds exist,
perform the required GET acquisition through this wrapper during the selected
workflow step. No new FSM export or additional business choice is needed merely
for this lookup-receipt gap.

## Reader selection

Use --reader once per applicable context key:

- displayFactors for PJF_DISPLAY_FACTOR.
- sets, conversionTypes, currencies or languages for the declared reference LOVs.
- lookup:LookupType for a mapped task choice, such as lookup:PJO_PLAN_CLASS.
  Only the types declared in this task's lookup mapping are accepted.
- Include lookup:PJO_PLAN_VERSION_CODE for a generation-source version and
  lookup:PJO_EXL_PERIODIC_TYPE when a generated or retained layout is nonempty.

Select only the collections required by the intended operation or requested
candidate list. Neither a script being available nor a dry-run plan authorizes
execution outside the routed acquisition step.

## Plan, then capture

Run from the repository root. Use the qualified export context as --context when
available. The following is a shape example, not a target-specific choice list;
900 seconds is an illustrative freshness limit, not an automatic default.

```sh
python3 pillars/erp/project-financial-management/project-control/manage-financial-plan-types/scripts/capture_lookup_evidence.py \
  --properties /absolute/path/to/selected-profile.properties \
  --project-id selected-project \
  --environment https://example.fa.oraclecloud.com \
  --reader displayFactors \
  --reader lookup:PJO_PLAN_CLASS \
  --reader lookup:PJO_PLAN_OPTION_CODE \
  --reader lookup:PJO_TIME_PHASED_TYPE \
  --context project/selected-project/artifacts/qualified-export-context.json \
  --output project/selected-project/artifacts/reference-context.json \
  --max-age-seconds 900 \
  --dry-run
```

The default and --dry-run only return a plan; they create no files and make no
HTTP calls. At the declared GET step, replace --dry-run with --execute. This is
execution-mode selection, not a second approval gate. Both context and output
must be under the active project's artifacts directory. Output and its sibling
*-lookup-capture directory must not already exist. Raw pages, hashes, timestamps
and redacted capture-result.json remain under that directory. Secrets, bearer
headers, token caches and core stderr/authentication prompts are not recorded.

The resulting context is directly consumable by financial_lovs.py and
prepare_import.py. Preserve the same qualified bundle for captured-input
validation in memory; never reopen/repair the captured package. The wrapper
creates no business defaults, setup change, Data Loader session or import.
A successful capture closes only the selected lookup dependencies.

## Failure and recovery

Capture stops on the first failed reader/page and writes no qualified context.
Partial raw evidence and a redacted failure remain in its new capture directory.
It does not mutate an existing context or retry the batch. Core owns its normal
single authentication retry; the wrapper does not implement another retry.
If authentication needs interaction, return to onboarding/auth under the active
workflow before a fresh capture. A response failure does not prove a business
value invalid. Do not switch reader, namespace or browser to bypass it.

The required `--properties` value must be the same selected connection profile used for the import. Every reader and pagination request forwards it unchanged to Core. Profiles on the same server can have different identities, clients and scopes; matching the server alone does not select the profile. The task never reads or stores credentials from this file.
