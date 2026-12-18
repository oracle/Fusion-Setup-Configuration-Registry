# Configure Plan Type Groups Reference Lookups

Source: developer-supplied languagesLOV resource and exact Description matching.
These resolvers validate names only; they do not resolve or write language codes.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| validate_translation_language_name | Each supplied translations.LanguageName value | benefitsPlanTypeGroupings.translations.LanguageName | GET /fscmRestApi/resources/latest/languagesLOV | Description | Exact case-sensitive equality of the supplied value to Description across successfully retrieved pages; no trimming, case folding, substring, code or tag fallback | Validation status only; preserve the supplied LanguageName and its parent/child row association | Zero exact matches after complete successful retrieval: invalid; one or more exact Description matches: valid because no identity is selected; failed or incomplete retrieval: unverified and blocking |
| validate_translation_source_language_name | Each supplied translations.SourceLanguageName value | benefitsPlanTypeGroupings.translations.SourceLanguageName | GET /fscmRestApi/resources/latest/languagesLOV | Description | Exact case-sensitive equality of the supplied value to Description across successfully retrieved pages; no trimming, case folding, substring, code or tag fallback | Validation status only; preserve the supplied SourceLanguageName and its parent/child row association | Zero exact matches after complete successful retrieval: invalid; one or more exact Description matches: valid because no identity is selected; failed or incomplete retrieval: unverified and blocking |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Execution boundary | Use core.fusion-api.rest-api-client only at the selected task's declared read-only lookup step after target identity, authentication and privilege preflight; skill generation performs no live requests |
| Header | Send REST-Framework-Version: 9 on every request, page and permitted retry through the shared client |
| Request construction | Request Description and pagination controls through the client; a full paginated collection scan avoids assuming Description supports a server-side query; never concatenate raw input into request URLs |
| Pagination | Follow hasMore and the client's paging contract until retrieval is complete before declaring a value absent; validate payload shape and Description availability; incomplete results never prove invalid input |
| Reuse | A completely retrieved languagesLOV collection may be reused for both resolvers within the same target-environment task run; evaluate each field and row independently |
| Omitted value | Skip that field's resolver without manufacturing a value; core.data-loader determines whether the operation requires the field. Explicit blank/null values follow its normalization and metadata validation; they are not verified language names |
| Duplicate descriptions | Multiple rows with the identical Description validate membership; never select a first record, infer a LanguageCode or rewrite input |
| Read failure | Preserve auth, authorization, transport or API failure as unverified and blocking; a 403 does not waive validation and must not become a no-match |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PTG.LANGUAGE | decision | 30 | reference_lookup | matched->BEN_PTG.SOURCE_LANGUAGE;skipped->BEN_PTG.SOURCE_LANGUAGE;invalid->BEN_PTG.HANDLE_ERROR;failed->BEN_PTG.HANDLE_ERROR | BEN_PTG.DEFAULTS | stop | Run validate_translation_language_name for every supplied translations.LanguageName; omitted values skip; all applicable rows must pass |
| BEN_PTG.SOURCE_LANGUAGE | decision | 40 | reference_lookup | matched->BEN_PTG.DEPENDENCIES;skipped->BEN_PTG.DEPENDENCIES;invalid->BEN_PTG.HANDLE_ERROR;failed->BEN_PTG.HANDLE_ERROR | BEN_PTG.LANGUAGE | stop | Run validate_translation_source_language_name for every supplied translations.SourceLanguageName independently; omitted values skip; all applicable rows must pass |
