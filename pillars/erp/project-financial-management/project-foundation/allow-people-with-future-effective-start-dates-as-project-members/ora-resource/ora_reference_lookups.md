# Reference Lookups

Use the selected registered Fusion environment and the existing Apps Common
Profile Options workflow. Each resolver is a GET. The profile and Site key are
fixed by this task.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_future_member_profile | Every request | Selected registered target and PJF_ALLOW_FDE_AS_PM | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_ALLOW_FDE_AS_PM | ProfileOptionName, ApplicationShortName, StartDateActive, EndDateActive, SqlValidation | Match the exact active Project Foundation profile. If SQL validation is returned, it must agree with the PJF_YES_NO source contract. | Active profile identity and definition baseline | Block absent, inactive or inconsistent definitions and failed reads |
| resolve_future_member_levels | After profile definition | PJF_ALLOW_FDE_AS_PM in the selected target | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_ALLOW_FDE_AS_PM/child/profileOptionLevels | LevelName, EnabledFlag, UpdateableFlag, count, hasMore, limit, offset | Read all pages and require exactly one SITE level definition | SITE capability and complete level baseline | Block missing, duplicate or inconsistent level evidence |
| resolve_future_member_site_collection | After level lookup | PJF_ALLOW_FDE_AS_PM in the selected target | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_ALLOW_FDE_AS_PM/child/siteProfileOptionValues | LevelValue, ProfileOptionValue, count, hasMore, limit, offset | Read all pages. Zero rows verifies absence. One SITE row with Y or N requires an agreeing exact item read. | Configured SITE baseline or verified absence | Block failed or incomplete pagination, multiple rows, an unexpected scope, and stored values outside Y/N |
| resolve_future_member_site_item | When the complete Site collection contains one row | PJF_ALLOW_FDE_AS_PM and SITE | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_ALLOW_FDE_AS_PM/child/siteProfileOptionValues/SITE | LevelValue, ProfileOptionValue | Require one exact SITE item whose scope and value agree with the collection | Current saved value or post-write readback | Block a missing item including 404, disagreement or failed read |
| resolve_future_member_patch_capability | Changed set with an existing Site row | Fixed profile, Site child resource, and resolved SITE flags | /fscmRestApi/resources/11.13.18.05/profileOptions/describe | Site item operations and ProfileOptionValue metadata | Require enabled and updatable SITE and advertised item PATCH with writable ProfileOptionValue | Validated capability for the proposed PATCH | Block disabled or non-updatable SITE and missing or contradictory metadata |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Profile or level resolver fails | Classify the observed error and stop. Use profileOptionLevels for the level flags. |
| Collection hasMore=true | Advance offset using the returned page size/count. Block non-progressing or inconsistent pagination. |
| Complete Site collection is empty | Record verified absence and skip the exact item read. |
| View or equal-value set | Classify after the saved-value reads. Skip the PATCH capability lookup. |
| Before dispatch | Re-read definition, levels, collection, exact item and PATCH capability. An already satisfied request returns a verified no-op. Material drift requires a new preview and approval. |
| After dispatch | Independently re-read the collection and exact item, definition and levels. Verify the requested value and preservation of definition and level business metadata. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFFUTURE.READ_PROFILE | step | 2 | reference_lookup | resolved->PJFFUTURE.READ_LEVELS;failure->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.VALIDATE_INPUT | stop | Execute resolve_future_member_profile |
| PJFFUTURE.READ_LEVELS | step | 3 | reference_lookup | resolved->PJFFUTURE.READ_SITE_COLLECTION;failure->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.READ_PROFILE | stop | Execute resolve_future_member_levels |
| PJFFUTURE.READ_SITE_COLLECTION | step | 4 | reference_lookup | resolved->PJFFUTURE.READ_SITE_ITEM;failure->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.READ_LEVELS | stop | Execute resolve_future_member_site_collection |
| PJFFUTURE.READ_SITE_ITEM | step | 5 | reference_lookup | resolved->PJFFUTURE.CHECK_DEPENDENCIES;not_required->PJFFUTURE.CHECK_DEPENDENCIES;failure->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.READ_SITE_COLLECTION | stop | Execute resolve_future_member_site_item when the Site collection contains one row |
| PJFFUTURE.READ_PATCH_CAPABILITY | step | 10 | reference_lookup | resolved->PJFFUTURE.PREVIEW_GATE;failure->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.CLASSIFY_REQUEST | stop | Execute resolve_future_member_patch_capability only for a changed set with an existing Site row |
