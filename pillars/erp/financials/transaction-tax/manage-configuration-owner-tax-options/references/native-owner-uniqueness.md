# Native COTO owner uniqueness

Before building a COTO create/update candidate, independently validate the owning BU/LE name and target identity, then check every visible profile type for that target PartyId through the approved shared REST client. Use GET `/fscmRestApi/resources/11.13.18.05/partyTaxProfiles` with `q=PartyId=<verified-positive-integer>`, REST-Framework-Version 9, and complete pagination. A BU uses its verified BusinessUnitId; an LE uses its independently resolved target PartyId. Do not substitute an LE internal entity identifier or a source-system ID.

The reviewed native PartyVVO labels its BU/LE branches from a lookup and joins profiles on numeric PartyId without a stored profile-type predicate. importData fetches at most one row and takes first(). An exact type-filtered PTP finder can therefore hide a site or third-party profile sharing the numeric ID. Such ID reuse across entity namespaces is not grounds to delete or change either profile.

Capture complete exact-PartyId results in an evidence envelope with `sourceKind: REST`, `httpStatus: 200`, `environmentOrigin`, `endpoint`, timezone-aware `capturedAt`, `context: {partyId, partyTypeCode}`, `query: {q: PartyId=<id>}`, and `response: {items, count, offset: 0, hasMore: false}`. Preserve original data and provenance. The host assembles the envelope; it is not cryptographic proof of server identity. If pagination is required, retain every page and supply the complete aggregate with provenance. Failed, incomplete, or forbidden reads are blockers, not absence.

Run `scripts/validate_owner_reference.py --evidence <envelope.json> --origin <selected-HTTPS-origin> --party-id <verified-id> --party-type OU` (or FIRST_PARTY). The helper performs no network requests, writes, repairs, submissions, or authentication. It requires exactly one profile across all stored types, with the selected type, and evidence no older than 30 minutes. A type-filtered finder alone cannot pass. Missing profiles use the separately approved PTP workflow. Multiple or cross-type profiles block COTO even when exactly one OU/FIRST_PARTY profile exists. Do not select the first match, delete other profiles, coerce IDs, retry an uncertain import, or construct an owner-changing update.

This conservative uniqueness rule applies to the reviewed native resolver. Retain it until a deployed stored-type filtering and ambiguity fix, and an updated task contract, are independently verified. An offline product patch is not evidence of deployment and does not authorize overriding this guard.

Source basis: PartyVVO BU/LE SQL and ApplicationEventClassTaxOptionsServiceAMImpl.importData; confirmed cross-type ID collision and wrong-owner readback retained in the private implementation project. Portable tests use synthetic identities only. This change does not extend native CSV headers, owner-key update support, or the FSM-only write route.

## Owner ID and Party Tax Profile ID

`ZX_EVNT_CLS_OPTIONS.FIRST_PTY_ORG_ID` references `ZX_PARTY_TAX_PROFILE.PARTY_TAX_PROFILE_ID`. It is not the BU ID, LE entity ID, or underlying party ID. For an existing BU, resolve its exact profile with stored `PARTY_TYPE_CODE=OU`. For an existing LE, resolve its exact profile with stored `PARTY_TYPE_CODE=FIRST_PARTY`. Use the verified target profile ID as the COTO owner association. The native FSM importer manages this association; do not add FirstPtyOrgId as an extra CSV header.

When the separately approved PTP handoff creates a missing profile, require `PartyTypeCode=OU` for a BU or `PartyTypeCode=FIRST_PARTY` for an LE, then verify that stored type and the returned PartyTaxProfileId before resuming COTO. An existing correct-type profile is reused, never recreated. The validator reports `firstPtyOrgId` equal to the verified `partyTaxProfileId`; neither value is derived by copying the underlying owner ID.

## Mandatory final load binding

COTO-44 integrates this validator into scripts/owner_prerequisites.py. Current exact-name identity and all-type profile artifacts are required by build/final validation; source/context/profile ID bindings are frozen into approval. Follow owner-evidence-contract.md and use the complete dependency aggregate, not the provider component result. A missing PTP requires a separate approved handoff and fresh COTO revalidation; no copy-mode creation is authorized.
