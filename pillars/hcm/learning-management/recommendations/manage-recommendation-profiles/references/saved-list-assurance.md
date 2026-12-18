# Saved-list assurance and creation phases

## Input and compatibility

An ordinary native saved-list audience explicitly uses:

```json
{"method":"Worker assignment filtered list","reference":"Exact saved list name","audienceAssurance":"native"}
```

Use `strict` when advance secured membership, count or overlap is required. Omitted
assurance retains the existing strict contract. This compatibility choice avoids
silently weakening existing intake, workbook rows, captured evidence or proposals.
For new ordinary intent, select native explicitly. `Audience assurance` is an
optional business-workbook column; existing workbooks need no new column. It is
never a loader column or Fusion payload field. Do not discard a supplied failed
strict transcript to rebuild as native.

## Native evidence

The mapper accepts exactly `{input, selection}`. Selection contains `scope`
(environment, principal, inputFingerprint), HTTPS origin, `definitionSnapshot`,
`selectedItemSnapshot`, `accessObservation`, checkedAt and sourceReference.
Both snapshots use the existing reference pagination envelope and actual hcmLists
fields ListId, Name, Active, Subscriber and ObjectName. The full listing must
resolve exactly one active LEARNING / WORKER_ASSIGNMENT_EXTRACT definition. The
item reread contains exactly one matching ListId/name and cannot predate listing.
No extractor is invoked. A bare ID or incomplete definition is insufficient.

Access observations contain exactly scope, origin, listId (canonical decimal
string), privilege, action, decision, observedAt and sourceReference. Require
`WLF_RECOMMEND_BY_FILTERED_LIST_PRIV` and
`/vbcs/hcm/learning-resources/flows/main/page/recommendation-profile-details/actions/recommend-by-filtered-list`.
Provider observations additionally contain an `assessment`. The role path uses
`decision: assessed`, retains unverified-grant/deployment flags and a warning; the
owner-audit path uses `decision: allowed`. Denied/unknown or another action,
list, target or principal fails. Legacy bare allow observations remain readable
for local drafts but fail the current lookup access rule. Assignment's different privilege is not a substitute.

All observations must be ordered, nonfuture and less than five minutes old at
proposal construction. The earliest observation defines validUntil. Proposals
bind the original observations and exact selected criterion; rebuilding does not
renew their age. The digest covers captured metadata, not uncaptured saved Criteria.
The eventual workflow must reread definition/access before actual approval.
Supplied observations do not authenticate their provider or certify target grants.
Use the [selection-access adapter](saved-list-selection-access.md) at REC-LOOKUPS.
Documented role assessment can satisfy selection access without claiming
independently verified deployed grants. Missing outcome readers remain separate.

`qualify_native` returns a versioned selection with distinctCount and overlap null,
supplied_not_live_verified and liveReady false. `check_native_selection` rechecks
scope, chronology, expiry, exact criterion and unmodified selection at proposal
construction. Unknown count is never zero. Strict `capture`/`qualify` retains
bounded extraction, independent parity requirements and no-restart behavior.

## Local policy and execution boundary

`recommendation_saved_audiences.policy` derives version-1 `savedListPolicy` from
one exact provenance record for every saved criterion. Each row binds criterionIndex,
listId and mode. Mapping and proposal retain it outside the Fusion request. Proposal
validation recomputes its dependencies and pending obligations and rejects altered
or missing native policy, fabricated counts, duplicate origins and omitted outcomes.
Old proposal shape is not silently migrated; explicit native requires regeneration.

`recommendation_dependencies` consumes the derived saved-list policy plus the
versioned `nativeCreationContract` on new ordinary Learning Item proposals.
The latter is derived only for create with explicit native saved criteria and
nonempty, exclusively LEARNING_ITEMS resourceConfig. Other resource scenarios
retain their existing gates. Neither contract enters the Fusion payload.
Missing saved-list policy remains strict; missing creation contract retains the
previous aggregate native gate. Existing proposals are not migrated in place.
Rebuild and obtain a new Core preview for the changed acceptance contract.

The new contract separates declared structural capabilities from observations:

| Stage | Required ordinary creation evidence | Separate diagnostic limit |
| --- | --- | --- |
| REC-DEPENDENCIES | Existing route/Run Book, registration, template, administrator/loader prerequisites and applicable provider gates | No future processing result required before lookup |
| REC-LOOKUPS | Current exact list/item/access, resource/codes and profile Describe/qualified identity controls | Count and overlap unknown |
| REC-GATE | All task findings, exact captured rows, current scope and earliest unexpired evidence | No caller pass or separate privilege certificate |
| Post-submit | Complete successful Core load, exact ListId, root and complete children | Guarded discovery retains concurrent-creation attribution risk |
| Post-processing | Correlated normal processing; independently selected supported result assertions | Full effective audience, originating-profile lineage and learner UI remain unverified |

Use [native creation integration](native-creation-integration.md). The host merges
saved-list access with every other task check, never substituting that one pass
for REC-LOOKUPS. Missing or failed required reads stop the current stage. Strict
extraction/security, native files and current-role User Group guards are unchanged.
The contract's diagnostic entries are unavailable/not observed, never passed;
requests requiring those assertions remain incomplete until qualified providers
exist. Routine creation does not acquire those deeper assertions implicitly.

Existing receipt reconciliation verifies configuration separately and never infers
membership or delivery from load/processing success. Failed or missing post-submit
observations remain incomplete. Uncertain writes or definition drift require
reconciliation; no automatic replay or deletion occurs.

## Source and reuse

The 2026-11-19 source capture at ADE Bronze label 261118.1700.S confirms the empty
FilteredListCriteriaHelper validator, deferred HcmListsDestinationHandler expansion,
and ORA_FILTERED_LIST/relation-2 processing query. UI definition selection and JAZN
confirm the Recommendations action above. Exact deployed correspondence, effective
ESS principal and data-security parity remain unverified. Java null is not proof
of HTTP 204; the native handler can return accumulated members after errors.

Reuse the existing scoped reference resolver, Assignment's phase distinction and
Audience's strict extraction adapter. Community's advance population requirements,
limits and protected-manager semantics remain unchanged. The generic primary-only
E/C/N person reader does not match Learning list E/C/P/multi-assignment semantics.
No extractor, auth client or shared consumer policy was replaced. Native-file
40321292 registration and the current-role User group guard remain independent.
