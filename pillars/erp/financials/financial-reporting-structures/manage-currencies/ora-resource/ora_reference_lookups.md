# Manage Currencies reference lookups

Sources: the supplied Manage Currencies prompt and its named same-task exports;
Oracle references and evidence limits are mapped in ../SKILL.md#oracle-sources-and-evidence-limits.
Resolver inventory: resolve_currency_territory and check_currency_identity_conflicts
are live reads through the shared core client. verify_currency_fsm_contract is
local package inspection, not a missing REST endpoint or new external service.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CUR.LOOKUPS | step | 30 | reference_lookup | resolved->CUR.DEPENDENCIES;unresolved->CUR.RETURN_ISSUES | CUR.DEFAULTS | stop | After input and explicit choice resolution; run only applicable fully documented resolvers |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_currency_territory | Territory name or code supplied; skip when omitted | Supplied territory name/code and selected environment | GET /fscmRestApi/resources/11.13.18.05/territoriesLOV through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py; limit=1000, offset=0; optional q=TerritoryShortName='escaped name' or q=TerritoryCode='escaped code'; fields=TerritoryCode,TerritoryShortName,EnabledFlag,ObsoleteFlag; onlyData=true; REST-Framework-Version: 9 | TerritoryCode,TerritoryShortName,EnabledFlag,ObsoleteFlag; items,count,hasMore,limit,offset | Exact code or exact display name across all pages; one distinct code; both inputs must agree. Escape single quotes in q literals and URL-encode query values through the core client. Follow returned paging size/offset until hasMore=false; limit=1000 is not coverage proof | IssuingTerritoryCode from TerritoryCode; status and lookup evidence. For disabled/obsolete selections, require task eligibility evidence before import | Zero blocks supplied selector; multiple blocks as ambiguous. Missing status, failed request or incomplete paging is unresolved. Never invent a territory |

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| check_currency_identity_conflicts | Before a create package or no-op decision; check batch duplicates locally too | Explicit CurrencyCode and Name; selected environment; current user language | GET /fscmRestApi/resources/11.13.18.05/currenciesLOV through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py; finder=CurrencyCodeAllRowsFinder; separate q=CurrencyCode='escaped-code' and q=Name='escaped-name' requests; fields=CurrencyCode,Name,Description,EnabledFlag,StartDateActive,EndDateActive,IssuingTerritoryCode,Symbol,Precision,ExtendedPrecision,CurrencyFlag; onlyData=true; limit=1000; offset=0; REST-Framework-Version: 9 | items with CurrencyCode,Name and requested comparison fields; count,hasMore,limit,offset | Compare exact code and exact Name independently across every page. Review case/whitespace variants without silently rewriting. Use CurrencyCodeAllRowsFinder to avoid the default ActiveDate filter; no enabled, ISO, monetary or preferred-currency filters. A complete all-rows collection scan with local code/name matching is also allowed. Escape single quotes in q literals and URL-encode through the core client | Existing/conflict/not_found, independent code/name results, language, target/finder/page evidence and supplied-field differences. For fields absent from LOV, obtain authorized same-task FSM data evidence only when needed for comparison | Any match blocks duplicate creation; no-op needs equivalent supplied values, not merely matching code/name. No match clears this check only after both all-rows streams complete. Unsupported finder, incomplete paging, missing identity fields or failures block negative classification; never fall back to the ordinary active/preferred LOV |
| verify_currency_fsm_contract | Before handing a new Currency package to Data Loader; special derivation and updates need separate evidence | Current same-task template metadata, requested/defaulted values, prepared ZIP and identity-check result | Local package inspection under references/fsm-preparation-and-checks.md; no Fusion metadata-discovery call or trial import | Original metadata bytes/member set; 22-column CSV header/order/types; requested rows, flags, precision, optional and audit blanks | Validate archive safety, same task/object, unchanged metadata, exact columns, requested-only rows, resolved territory and applicable business checks. Use the declared create policy: omitted optional fields and five audit columns blank. A template-only baseline is sufficient; ordinary create does not require a populated export or prior import | Preparation result with format checks, defaults/blanks, identity evidence, package digest and approval pending; live behavior remains unverified until import | Package mismatch or business validation failure blocks handoff. Unsupported update/derivation blocks only that operation. Ordinary create does not wait for an unspecified verifier; diagnose actual Fusion errors without automatic replay |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Authority and execution | Territory and currenciesLOV reads use the core REST/auth client at declared workflow steps. Template/spec export uses the shared task exporter; --data only when setup values are explicitly needed. Package inspection is local. Use the selected environment; never hardcode the user's example host or call a local verifier as a Fusion endpoint |
| Pagination and query safety | Reject missing/nonadvancing paging, repeated pages or missing response fields. Never interpolate raw business labels into paths or unescaped q values |
| Territory omitted | Mandatory intake fails before lookup; ask for a territory name/code, never invent one |
| Coverage | currenciesLOV with CurrencyCodeAllRowsFinder is the identity source; require complete pages for code and name and record current-language scope. FSM data exports exclude seeded data and cannot replace this negative check. The supplied custom-currency response proves a positive match only; the all-rows finder is documented by Oracle. Do not claim all-language uniqueness or fields absent from the LOV |
| Authentication failure | Allow only the core client's single cached-token recovery for safe reads; stop on privilege failure and preserve diagnostics |
