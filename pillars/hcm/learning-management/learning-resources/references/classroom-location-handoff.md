# Classroom location discovery and return contract

Classroom owns the original request. Manage Locations
(`hcm.global-human-resources.locations.manage-locations`) owns discovery and
separately approved reusable-location creation. Load that provider's SKILL and
reference rules before its operations. This handoff does not alter provider approvals.

## Conversation and execution

Before any discovery call enforce the parent mandatory-prerequisites contract.
The handoff CLI requires --context, --assessment, --evidence-root and --delivery;
pass the current foundation context and delivered-template receipt. The handoff
context.environment must equal the evidence target URL. Login alone is not access.

1. Retain each classroom row, source provenance, environment and project.
   If location is missing, ask: "Provide a location name, part of a name, or code,
   or provide details for a new reusable location." Do not request the classroom
   title, description, capacity or other supplied values again.
   Unqualified text uses `locationInput.kind=search`: match a case-insensitive
   literal substring in both location name and code. Never interpret a short
   value as exact-code-only. An explicitly identified exact code uses `kind=code`;
   `kind=name` restricts a user-requested name search; `kind=list` lists all visible
   locations and needs no search value.
2. Delegate read-only discovery to Manage Locations. Pass the same environment,
   project and user search text or exact key. The provider uses its existing
   locationsV2 filters, bounded pagination, current effective dates and address
   reads. Never invent query syntax in Classroom or initialize search indexes
   merely to find a location.
   For unqualified search or list-all, read the provider's bounded locationsV2
   directory with complete pagination, then use
   `classroom_location_handoff.search_directory(directory, locationInput, context)`
   for local matching. The directory carries the same context, status and observed
   candidates as discovery. Pass it as `directory` to the handoff CLI; it binds the
   filtered result to query/context without modifying provider evidence. Prefer
   this mode over inventing a server-side name/code union filter. Incomplete or
   denied reads never establish zero matches. State which fields and matching
   mode were searched; a name-only/exact-code result is not a general no-match.
3. Present numbered results using name, code, usable address, Set and eligibility.
   Keep IDs internal. Explain inactive, ineffective, addressless or unavailable
   entries. Do not reveal inaccessible records or their identifying details.
   Unknown eligibility remains unverified.
   A candidate with verified access/activity/effectivity and an unknown address
   may be selected for verification. Do not require a successful post-selection
   address check before allowing that verification step. A known unusable address
   remains ineligible; unknown address evidence never permits classroom creation.
4. Offer "Select a location, refine the search, or create a new location" even
   when a match exists. A name/name-fragment search requires explicit selection,
   including one result. An exact user-supplied code or ID is already a choice:
   verify it without an extra selection prompt. Conflicting supplied keys block.
5. A completed zero-result search offers refinement or creation. Access errors,
   TLS/authentication failures and incomplete pagination are not zero results.
   Preserve the classroom while resolving them; do not automatically create.
6. If creation is chosen, pass already supplied location details to Manage
   Locations and collect only its missing required business values. Use its
   existing duplicate, country/address, Set, effective-date and Data Loader rules.
   A create choice starts a proposal, not execution approval. That skill owns its
   exact-artifact approval. The original classroom approval cannot approve it.
7. Once an existing location is selected or creation succeeds, Classroom reads
   locationsLov using its declared resolver and verifies the selected stable key,
   current active/effective eligibility, usable address and access. Provider output
   alone is insufficient; missing effective-date/address evidence requires the
   provider's supported detail read. Do not invent fields on locationsLov.
8. Resume the original classroom only after this verification. Remaining classroom
   checks and its Data Loader approval still apply. Cancellation, failure, timeout
   or uncertain location creation preserves the classroom and provider job status.
   If a location was created but readback fails, report that partial success, retain
   its identity and reconcile it; never automatically create it again.

A supplied ad hoc classroom address is not a reusable HCM Location request.
Explain the current unsupported classroom address route and obtain an explicit
choice before handing those details to reusable-location creation.

## Local handoff decision helper

Invoke `scripts/classroom_location_handoff.py --input <private-run-json>` from
the parent skill directory before advancing a handoff stage. This helper performs
no network calls and never authorizes writes. It checks workflow observations;
it cannot establish that an observation is true.

The input contains:
- `context`: environment, projectId, rowId (preserved across provider results).
- `classroom`: original business values; returned unchanged.
- `locationInput`: kind search/name/code/id and value, or kind list without value.
  Search matches both name and code fragments; name matches name fragments only;
  code/id are exact. Search/list/name results always require explicit selection.
- `discovery`: same context and query, status complete/partial/auth_error/etc,
  and candidates. Only complete results can establish zero matches.
- Each internal candidate has locationId, name, code, address, set, and observed
  boolean accessible/active/effective/usableAddress flags plus an optional reason.
  Translate actual provider evidence to these fields; never infer missing flags.
- `choice`: action select/refine/create. Selection carries the internal locationId
  and the helper's discoveryFingerprint from the displayed list. Refinement carries
  new search values and discards prior selection. Creation may carry locationDetails
  at the input root.
- `creation`: same context, status and created locationId when confirmed.
- `readback`: same context, status and candidates from the fresh final verification.

Keep this input in the existing private run workspace and do not add real locations
or addresses to source control. Render only the helper's candidate display fields
to customers; the full JSON contains internal linking data. Persist refinements as
new locationInput and clear old discovery/choice/readback before repeating search.
Context, query or candidate changes invalidate selection. Approval and immutable
artifacts remain owned by the existing shared workflows.

## Packaged creation and continuation

For the ordinary root-only new-Location path, use the
[resumable Classroom + Location workflow](resumable-classroom-workflow.md).
It establishes the conditional dependency through the canonical planner, prepares
the root-only Location source before validation, and resumes from recorded provider
request IDs. Do not create project-local executable glue or ask for already supplied
classroom values. Location success triggers independent provider/Learning readback,
then Classroom preparation; each immutable artifact keeps its own approval.

## Preserve the selected location reference set

Use `scripts/learning_location_lookup.py` for final verification. Read the exact
selected `locationsV2` parent and retain its `LocationId`, `LocationCode`, `SetId`,
active status and effective dates; follow its actual MAIN-address link as above.
Call `learning_location_lookup.query(parent, effective_date)` and pass the result
to the declared `locationsLov` GET provider. It uses the live-advertised
`findBySet;SetId=<selected-location-set-id>` finder together with exact
`q=LocationId=<selected-id>` and the current requested `effectiveDate`.
Then call `learning_location_lookup.selected(rows, parent, effective_date)`.
Require matching location ID, code and set, current activity/effectivity and a
usable LOV address. Keep independent HCM MAIN-address verification.

An empty unscoped lookup can mean that reference-set context was not resolved;
it does not establish that the selected location is absent or requires new access.
For existing-classroom checks that already receive a complete matching LOV row,
retain that successful route. When it returns zero, read the exact HCM parent
and repeat through its verified set context; auth, malformed or ambiguous reads
remain blockers. Do not silently pick a different location.

`SetId=0` is a valid selected reference set and must not be dropped as false.
Never assume COMMON or zero when the parent omits its set. This is the HCM
location's reference set. It is independent of classroom resource Set filtering,
including when that classroom profile is disabled or its definition returns 404.
Do not add the location set to the classroom loader row or change roles, profiles,
ACLs or indexes to compensate for an incomplete lookup request.

## Independent MAIN-address fallback

The packaged classroom verifier first follows the same-origin `locationsV2`
addresses link with the explicit effective date and compares the unique MAIN row
to every supplied address field. A missing/ambiguous MAIN row, a nonblank field
mismatch, or an unsafe child link remains blocking.

If that unique MAIN row has incomplete address fields, or its read fails with
the known `object is not an instance of declaring class` or
`java.lang.ClassCastException@...` server error (HTTP 400/500), or Core's JSON
decoder rejects a successful address response as malformed, use
Oracle's documented read-only
[`locations` API](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-locations-get.html):
`GET /hcmRestApi/resources/11.13.18.05/locations?q=LocationId=<verified-id>&effectiveDate=<YYYY-MM-DD>`.
Reuse the existing Core-backed collection reader and complete pagination.

Require exactly one row with the same LocationId, SetId (including zero), code,
name and effective range as the verified V2 parent, ActiveStatus A, a valid
positive MainAddressId, and exact equality for every supplied address field.
The requested date must fall within that effective range. Permission, transport
and unrelated API errors do not enable fallback. Record the verification source
and MainAddressId in the result. Independent set-scoped Learning LOV verification
remains mandatory. This route authorizes reads only and never retries a load.
