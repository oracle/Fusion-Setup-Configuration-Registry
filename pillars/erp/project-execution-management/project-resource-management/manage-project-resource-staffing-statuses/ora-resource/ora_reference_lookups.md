# Staffing Status Reference Lookups

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PSS.REFERENCES | step | 20 | reference_lookup | resolved->PSS.DEPENDENCIES;invalid->PSS.ISSUES | PSS.INPUT | stop | Resolve supported language references when translations are requested; otherwise continue |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_status_language | Language or SourceLang supplied | Oracle code, language name/tag or clear business wording | GET /fscmRestApi/resources/11.13.18.05/languagesLOV?onlyData=true&limit=500 | LanguageCode, Description, LanguageTag, InstalledFlag and pagination | Resolve each language independently against complete paged metadata to one distinct code. Do not copy unrelated task installation filters or force Language = SourceLang | Translation Language and SourceLang = each respective canonical LanguageCode | A complete zero-match response requires correction of the language choice; multiple distinct codes require the missing business discriminator. Report actual service/access errors through the owning core workflow rather than judging the staffing-status name invalid |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Active language lookup | Use core.fusion-api.rest-api-client through the active workflow's standard Fusion REST route, selected environment and applicable privileges; no internal Python call |
| Pagination | Follow hasMore with returned offset + returned limit while preserving target/query; do not decide uniqueness from a partial page |
| Shared acquisition | Reuse the completed language collection within the same target, principal and validation run across rows and both language fields |
| Query text | Escape literal values according to the query language and pass typed parameters through the core client |
| Supplied native context | When provided, use the known current native rows to compare exact ObjectType + StatusName and preserve their delivered/custom controls. It is optional context, not an extra lookup or source-acquisition prerequisite |
| Native identity | The selected FSM importer performs definition identity matching and native business validation. Do not substitute nominated-resource transaction endpoints for setup-definition execution |
| No translation rows | Continue without a language request |

Setter choices PM, RM and PMRM are established custom-definition choices.
No currency, person, pool, financial-plan or accounting-calendar lookup is
required merely because this task concerns resources.
