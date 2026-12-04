# Manage Conversion Rate Types lookups

Authoring source: manage-conversion-rate-types-fscr-resource-analysis.xlsx,
REST Evidence!A6:D11, Dependencies!A6:D10 and FSCR Decision!A7:C13.

The workbook records historical authoring evidence. Runtime sources are the
named current task export, current selected-project binding and declared
currency REST response below. Research UI/SQL observations and successful
imports do not supply current setup facts or authorize a different route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.LOOKUPS | step | 20 | reference_lookup | resolved->CRT.DEFAULTS;unresolved->CRT.ISSUES | CRT.INPUT | stop | Every request; execute each applicable resolver below |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_conversion_type_baseline | Before defaults and duplicate handling | Current successful populated export for GL_MANAGE_CONVERSION_RATE_TYPES from the selected target; GL_DAILY_CONVERSION_TYPE.csv and ORA_GL_CONVERSION_RATE_RULE.csv plus original metadata and SHA-256 | Exact UserConversionType; group children by GL_DAILY_CONVERSION_TYPE.UserConversionType. Require valid target/task/release identity and complete export. Do not treat a template-only export as absence evidence | Existing parent, complete contra membership set, existing flags/pivot, presence classification, baseline fingerprint and evidence. Internal ConversionType is unnecessary | Zero is an absent name suitable for create; zero blocks update. Multiple is ambiguous and blocks all writes. Missing/failed/wrong-target export is unresolved, never an empty environment |
| verify_conversion_runbook_binding | Before import validation | Selected task context and active project binding already validated by core.data-loader | Exact project, task GL_MANAGE_CONVERSION_RATE_TYPES, positive canonical sequence and configured target origin; active Run Book reference must match the caller's validated context | Verified caller binding receipt; no new external request | Missing/inactive/mismatched binding blocks submission; return to core.runbook through the routed project workflow |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_conversion_currencies | For every supplied or retained pivot and contra currency participating in the proposed setup; skip if none | Typed currency code/name selectors and the recorded target business date | GET /fscmRestApi/resources/11.13.18.05/currenciesLOV through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py; query fields=CurrencyCode,Name,Description,EnabledFlag,StartDateActive,EndDateActive,CurrencyFlag, onlyData=true, limit=500, offset=0; increment offset using returned limit until hasMore=false; REST-Framework-Version: 9 on every page | CurrencyCode,Name,Description,EnabledFlag,StartDateActive,EndDateActive,CurrencyFlag; count,hasMore,limit,offset | Exact typed code or exact Name, one distinct code across all pages. If both supplied they must agree. Require EnabledFlag=Y, CurrencyFlag=Y, code not STAT, and inclusive active dates containing the target business date; null start/end is unbounded | Canonical CurrencyCode for pivot and each contra; Name/Description are explanation only and are not imported as currency descriptions | No eligible exact result blocks the selector; many codes block as ambiguous. Incomplete pagination, missing eligibility fields or failed request is unresolved, never no-match. Do not guess or default to USD |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Baseline acquisition | The enclosing skill obtains one populated export using shared.setup-export.task-level-export before this graph. Reuse it for identity, format and preservation. A later post-import verification export is a different purpose, not a second template export |
| Native Data Loader task hook | Use the exact prepared immutable CSV artifact and the already recorded baseline/lookup receipts. After approval, use only the retained approved artifact; do not reopen original sources, repeat lookups or regenerate artifacts |
| Pagination | Require items array and consistent page metadata. Stop on repeated offsets, missing fields, nonadvancing limit or hasMore without a next page. Do not turn an arbitrary page ceiling into a complete result |
| Predicate safety | Retrieve and compare locally; no string interpolation of user input into q predicates is needed. Never alter selected environment or OAuth scope to force a match |
| Update preservation | Baseline resolution supplies the complete selected parent and all its exported self N memberships. Omission preserves these values; a failed lookup never becomes an empty parent or child set. Child linkage for a new parent comes from its validated intended name, not from requiring that name to exist already |
| Conversion type REST alternative | currencyConversionTypesLOV/describe confirmed the id/name/description contract, but data GETs returned HTTP 500 in authoring research. It is not a runtime dependency or fallback in this skill. Use the declared populated FSM baseline resolver |
| Lookup errors | Follow CRT.ISSUES. Let core authentication handle its one permitted cached-token refresh; no UI, DB, direct REST write, BOSS substitute or speculative endpoint fallback |

The currency contract was verified with HTTP 200, complete pagination and all requested fields on the research target. Each runtime must verify its own target and privileges; prior research is not a reusable target-data cache.
