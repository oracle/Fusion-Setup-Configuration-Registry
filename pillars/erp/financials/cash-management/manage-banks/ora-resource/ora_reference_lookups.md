# Manage Banks Reference Lookups

## Source Basis

- Country is an LOV. The user-facing Country label resolves to `TerritoryCode`, which is serialized to `HomeCountry`.
- `BankPartyId` is the internal primary key and is absent from `CE_BANK_INFO.csv`.
- FSM preprocessing resolves an existing bank from `HomeCountry + BankName`; this is the portable CSV selector.
- The qualified 27A Manage Banks filter uses business object `CE_BANK_INFO`, attribute set `Set1`, attribute name `BankName`, and the requested or original Bank Name as the attribute value.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Contract | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|
| resolve_bank_country_lov | Before create preparation | Country display name or two-character code | Read-only `GET /fscmRestApi/resources/11.13.18.05/territoriesLOV` through `core.fusion-api.rest-api-client`; request only territory code, display name, enabled state, obsolete state, and pagination state | Require exactly one case-insensitive exact display-name or code match that is enabled and not obsolete | `HomeCountry` two-character `TerritoryCode` and a redacted resolution receipt | Stop on zero or multiple active matches |
| find_bank_exact_filtered_export | Create duplicate lookup, update source lookup, and targeted verification | Filter by requested or original Bank Name; match locally with HomeCountry + BankName | Fresh same-target `CE_MANAGE_BANKS` export with business object `CE_BANK_INFO`, attribute set `Set1`, attribute name `BankName`, and the requested or original Bank Name as the attribute value | Compare only the requested portable identity; unrelated rows and duplicates are ignored | Exact matching rows, complete row values, original selector, serialized criteria and export receipt | Create: zero continues and one or more blocks. Update: zero is not found, one continues, multiple is ambiguous. Verification requires exactly one desired identity. |

## Rename Contract

For Bank Name rename, retain separate values for the original selector and desired Bank Name. Show this warning before handoff: **Changing Bank Name changes the portable matching key. The original Country and Bank Name identify the source row; the requested Bank Name is written only after exactly one source row is found.** Verification requires the desired identity and requested values, and must confirm the original identity no longer represents an unchanged old bank.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Fresh filtered export is unavailable, stale, mismatched, or fails | Stop; do not replace the request with a full current-data export |
| Only a broad or stale export is available | Use it as development evidence only; do not prepare a live candidate |
| Unrelated duplicate identities exist | Ignore them because matching is request-scoped |
| Requested update identity has duplicates | Stop as target ambiguity |
| Bank party ID is absent | Continue with the portable CSV selector; do not add an ID column |

## Country LOV Request Contract

Route the lookup through `core.fusion-api.rest-api-client` as a standard Fusion
REST `GET`. Use the target environment selected by the active project workflow.
This is a read-only preflight and does not authorize any Data Loader action.

| Input form | Query predicate |
|---|---|
| Two-character country code | `q=TerritoryCode='<exact code>'` |
| Country display name | `q=TerritoryShortName='<exact name>'` |

For either form, request:

- `fields=TerritoryCode,TerritoryShortName,EnabledFlag,ObsoleteFlag`
- `onlyData=true`
- a bounded `limit` and `offset=0`

The REST client owns escaping and URL encoding. Never concatenate raw user
input into a URL. If `hasMore=true`, continue bounded pagination before deciding
whether the exact match is unique.

Compare the returned `TerritoryCode` or `TerritoryShortName` to the requested
value using a case-insensitive exact comparison. Accept one row only when
`EnabledFlag=Y` and `ObsoleteFlag=N`, and serialize its two-character
`TerritoryCode` to `CE_BANK_INFO.HomeCountry`.

| Resolver outcome | Required behavior |
|---|---|
| No active exact match | Stop and ask for a valid Country name or two-character code; never invent or normalize a code |
| More than one active exact match | Stop and ask for the exact two-character Country code |
| Authentication, authorization, transport, timeout, HTTP 5xx, malformed response, or missing required response field | Classify the resolver as unavailable and stop; do not report zero matches and do not automatically replay the request |
| Exactly one active exact match | Persist a redacted receipt containing the environment identity, request form, returned display name and code, active-state result, pagination completion, and observation time |

The FSM import validator remains authoritative at submission time. A successful
LOV lookup proves the target Country value; it does not authorize an import or
replace candidate validation and approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANK.RESOLVE_EXISTING | decision | 20 | reference_lookup | resolved->BANK.CHECK_DEPENDENCIES;not_required->BANK.CHECK_DEPENDENCIES;missing->RETURN_ISSUES;ambiguous->RETURN_ISSUES | BANK.VALIDATE_INPUT | stop | Resolve Country and the request-scoped bank identity required by the operation |
