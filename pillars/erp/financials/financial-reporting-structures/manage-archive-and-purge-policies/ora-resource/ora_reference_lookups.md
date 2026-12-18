# Policy Reference Resolution

AP.LEDGER owns the applicable ledger and legal-entity identity lookups. Reuse
one result per distinct typed identity in the request. Retention-only updates
preserve existing identity fields and do not repeat their lookups. Resolve
business input before native package preparation; during immutable load
validation, verify the captured identifier against the saved resolution result.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.LEDGER | step | 12 | reference_lookup | resolved->AP.DEFAULT;blocked->AP.ERROR | AP.INPUT | stop | Every supported request: run resolve_policy_ledger for new/changed override identities or an explicit deletion ledger scope, and resolve_policy_legal_entity for supplied LE names or explicit LegalEntityId inputs. Take resolved only after every applicable lookup passes; if neither applies, record not applicable and make no REST request. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_policy_ledger | A new/changed override identity or explicit deletion ledger scope is reviewed through the selected reference-data workflow | Exact LedgerName and selected target | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV | LedgerId, Name, LedgerTypeCode, LedgerCategoryCode | Filter q by exact Name; use the existing client's literal escaping and URL encoding. Request the listed fields, onlyData=true, limit=100, offset=0. Follow pagination until hasMore=false, advancing by the returned page count; an incomplete or nonadvancing page is a resolver failure. Require exactly one exact Name match, LedgerTypeCode=L and LedgerCategoryCode PRIMARY or SECONDARY. | Canonical LedgerName and LedgerId for reference resolution; retain LedgerName in the CSV and add no LedgerId column. | Zero is unresolved, multiple is ambiguous, and a disallowed type/category is invalid. HTTP/auth/transport/incomplete-response failures are resolver failures, never a successful empty result. |
| resolve_policy_legal_entity | A legal entity is supplied as a name or explicitly as LegalEntityId for a BSV override | Supplied representation, exact value and selected target | GET /fscmRestApi/resources/11.13.18.05/legalEntitiesLOV | LegalEntityId, Name, LegalEntityIdentifier | For an explicitly typed LegalEntityId, use q=LegalEntityId=<integer> and match that attribute. For a legal entity name, use q=Name='<exact name>' and match Name. Use onlyData=true, limit=100, offset=0; complete pagination until hasMore=false before deciding uniqueness. Advance by the returned page count; incomplete, repeated or nonadvancing pages fail. Require exactly one exact match and a nonblank returned LegalEntityIdentifier. | Returned LegalEntityIdentifier -> ORA_ARCHIVE_AND_PURGE_POLICY_DETAIL.csv LegalEntityIdentifier; keep LegalEntityId and Name as lookup evidence only. | Zero matches requires corrected input; multiple matches requires an explicit LegalEntityId or other supplied distinguishing identity. Missing identifier or failed/incomplete lookup blocks the affected candidate; never copy the input name or ID into the CSV identifier field. |

## Execution Rules

| Situation | What Happens |
|---|---|
| Routed lookup is selected | Use the selected Task Validation workflow's Fusion GET route and the shared core/fusion-api/rest-api-client/scripts/fusion_rest_client.py client. The shared reference-data validator provides planning guidance. Require FUN_GET_ENTERPRISE_STRUCTURES_REST_SERVICE_PRIV on the selected target. |
| Archive-only change | Preserve existing detail identities and skip this resolver. |
| Parent-only or existing-override retention update | When no new/changed identity, deletion scope or supplied LE name/ID requires resolution, make no request and return resolved to AP.DEFAULT. |
| Explicit ledger/BSV deletion | Resolve the ledger using resolve_policy_ledger, then identify removal tuples in the complete current target export. Keep exported LE identifiers for deletion matching; resolve an LE name/ID only when supplied. A successful ledger lookup does not establish that overrides exist: zero matching exported rows means NO_OP for that deletion. |
| New ledger or BSV scope | Resolve its LedgerName through resolve_policy_ledger before native package preparation; reuse the result for multiple new scopes in that ledger. |
| Exact-name request | Pass q=Name='value', doubling any single quote within value. Pass fields=LedgerId,Name,LedgerTypeCode,LedgerCategoryCode, onlyData=true, limit=100 and offset=0 as separate query arguments to the shared client; let it URL-encode them. |
| Legal entity input type | Use the explicit input field/type or the user's description. Do not treat a numeric-looking name or LegalEntityIdentifier as LegalEntityId. If the representation is ambiguous, obtain its type before resolving. An already supplied native LegalEntityIdentifier is preserved as an identifier; do not reinterpret it as a name. |
| Legal entity query | For resolve_policy_legal_entity, request fields=LegalEntityId,Name,LegalEntityIdentifier. Pass q, fields, onlyData, limit and offset as separate shared-client query arguments. Double embedded single quotes in a name; validate an explicitly supplied ID as an integer before building its unquoted numeric equality. Do not use fuzzy matching or select the first of several matches. |
| Blank or omitted legal entity | Preserve a blank LE for a new BSV row and preserve an existing row's identifier when LE is omitted during a retention update. Make no legalEntitiesLOV request for blank input and do not require LE merely because the row has a BSV. |
| Captured native candidate | Match the captured LegalEntityIdentifier to the completed name/ID lookup result. A mismatch needs a rebuilt candidate and fresh session; rules must not mutate captured data. |
| BSV or LE assignment mapping | No additional FSM tasks or assignment-correspondence resolvers are selected by this skill. Use supplied detail identities for the local CSV checks. |

The documented request contract is Oracle Financials 26D Get all ledgers:
https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-ledgerslov-get.html.
The 27A operation page was checked but unavailable during this update; the
26D contract was reverified on 2026-12-03; 27A remained unavailable. Target support and access
are established by the selected workflow, not by the documentation URL.

Legal-entity query and result fields follow Oracle Financials 26D
[Get all legal entities](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html),
verified on 2026-12-03. The corresponding 27A page was unavailable. This resolves
entity identity only; it does not establish assignment to a ledger or BSV.
