# Funds capture payment method reference lookups

Source authority: reviewed exact-task FSM metadata, ADF service/EO contracts and Oracle documentation identified below. Validation of supplied values and package structure uses those explicit contracts. Live values require the named read-only resolver; cached examples are not target authority.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCPM_LOOKUP | step | 30 | reference_lookup | passed->FCPM_DEFAULT;failed->FCPM_STOP | FCPM_DEPENDENCY | stop | Selected task request; apply only the conditional source rows relevant to the request |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_instrument_type | InstrumentType supplied or defaulted | Exact canonical code or unambiguous business label | GET /fscmRestApi/resources/11.13.18.05/standardLookups/IBY_INSTRUMENT_TYPES/child/lookupCodes | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive, hasMore | Complete pagination using limit/offset; exact code or unique case-insensitive label; require enabled and effective for business date | LookupCode -> InstrumentType | Zero match is a data issue; multiple matches require exact code |
| resolve_installed_language | Language or SourceLang supplied | LanguageCode or unambiguous description | GET /fscmRestApi/resources/11.13.18.05/languagesLOV | LanguageCode, Description, InstalledFlag, ActivationStatus, hasMore | Complete pagination; exact code or unique label; InstalledFlag B or I and active status | LanguageCode -> Language or SourceLang | Zero match is a data issue; multiple matches require exact code |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Fixed task enums | Use source-declared full-word applicability and attribute codes in input validation. No public lookup needed for these fixed values. |
| Nonblank descriptive flexfield business value | Read current owner-provided or UI-reviewed deployed Payments flexfield IBY_FNDCPT_PMT_CHNNLS definition. Require exact context, column, segment, value-set and requiredness mapping before serialization. No supported automated GET is established; do not invent one or silently drop requested values. Blank/preserve requests do not need semantic mapping. |
| Preflight unavailable | Report unavailable evidence separately from zero matches; no automatic retry or assumed FSM membership fallback. Apply the active workflow evidence-gap decision and candidate-specific approval; never claim a public GET proves import acceptance. |


Source: SRC-CODE-06/18, SRC-REST-LOOKUP, SRC-REST-LANGUAGE, SRC-LIVE-LOOKUP, SRC-LIVE-LANGUAGE, SRC-DFF-VO. EO FND_ACFF_Conf may apply framework DFF validation; raw setters do not prove bypass. Never hardcode the observed target configuration or installed languages into reusable rules.
