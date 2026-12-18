# Terms and Conditions Native Evidence

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| mtc_native_package | Before reconciliation and final Task Hook validation | Owner-verified task-native template, ASM metadata, intended rows and actual CSV package | Match exact task and member/header contract, parent references, expected rows and language linkage | Validated native shape and exact row mapping | Return MTC.PACKAGE_MISMATCH for unexpected shape, keys or values, and MTC.BASELINE_UNVERIFIED when the source is incomplete |
| mtc_saved_rows | Before preparing or verifying a change | Complete authorized task baseline and exact keys | Match category by Category Name, term by Category Name and Term Name, and existing translation by parent identity and Language. Check the saved SourceLang for each matched translation | Saved values, parent links, translation rows and exact absence within completed scope | Return confirmed absence only after a complete read. Report multiple candidates or incomplete evidence as an issue |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_create_languages | Create when verifying generated translations or when the qualified native field mapping requires a source code | Selected target and optional source language | GET /fscmRestApi/resources/11.13.18.05/languagesLOV through core.fusion-api.rest-api-client. Use REST-Framework-Version 9, onlyData=true, and paginate until hasMore=false | LanguageCode, Description, InstalledFlag, ActivationStatus | Require unique nonblank Fusion codes. Use the exact rules under Native Translation Handling | Verified target catalog and source code when needed | Hold dependent preparation or verification on denied, incomplete, conflicting or unresolved evidence |


## Native Package Contract

| Member | Contract |
|---|---|
| ASM_SETUP_CSV_METADATA.xml | Preserve the verified task template metadata and its member mappings. Match the selected project, target and exact task through owner checks |
| ORA_GMS_GRANTS_TERMS_CATEGORY.csv | `TermCategoryName,Description`. Carry saved category values and validate matched Description changes against the exact saved parent and requested plan |
| ORA_GMS_GRANTS_TERMS_AND_CONDITIONS.csv | `ORA_GMS_GRANTS_TERMS_CATEGORY.TermCategoryName,TermName,Description,EndDateActive,StartDateActive`. Use complete term rows and the template date representation |
| ORA_GMS_GRANTS_TERMS_CATEGORY_TRANSLATION.csv | `ORA_GMS_GRANTS_TERMS_CATEGORY.TermCategoryName,Language,SourceLang,Description,TermCategoryName`. Include only rows required by the native translation plan |
| ORA_GMS_GRANTS_TERMS_AND_CONDITIONS_TRANSLATION.csv | `ORA_GMS_GRANTS_TERMS_CATEGORY.TermCategoryName,ORA_GMS_GRANTS_TERMS_AND_CONDITIONS.TermName,Description,Language,SourceLang,TermName`. Include only rows required by the native translation plan |

Keep all four CSV members even when their data rows are empty. Reject duplicate final category, term, or translation keys. Translation keys extend the applicable parent key with Language. Verify every translation row links to the intended full key and include the parent or ancestor rows required by the native structure. Reject unexpected native members, partial headers and unplanned rows.

On creation, the fresh native export is the evidence for the language rows FSM generated. Match the saved translation rows to the exact new parent keys and verify the saved names, source-linked text, languages and linkage. Record the expected language scope from the target catalog when qualifying generated translations.

A header-only parent update can still change text on rows that inherit from the source. Prior term probes showed propagation with both new text and explicit blanks. Hold a known conflict with the request. Use fresh readback to verify the saved values.

## Native Translation Handling

**Create.** In authorized preparation, call `resolve_create_languages` only when qualifying translation generation or when the native mapping needs a source code. Record the target, lookup time, returned activation status, and the source selection. `InstalledFlag=B` identifies the base language and `I` identifies an additional installed language. Resolve an explicit source language to a unique base or installed row by exact Fusion code or exact catalog description. When a code is needed and none was supplied, use the sole base language. If that default is unavailable, request an explicit installed language. Reuse a complete lookup only within the same validation run, target, identity, operation scope and language context. Separate runs reacquire the catalog when needed. Task Hook validates the retained evidence locally.

Keep every required native translation member and its exact header. Prefer a header-only member when the task, target release and template evidence establishes that Fusion generates the required rows. When task-specific evidence requires an explicit source row, add exactly one linked row per affected new parent under the exact verified parent key. Set both `Language` and `SourceLang` to the resolved source code. Use the task's native source-row field mapping. Hold an unqualified package shape or source selection. In a separately authorized qualification, pass a candidate archive through the owning Data Loader validation, preview and approval. Reconcile any prior submission before preparing and approving changed bytes.

**Update.** Use a completed, populated FSM baseline with verified target, task, release, export time and digest. Match the full saved parent key and select the exact existing row by its saved `Language`. Keep the parent key, translated names, `Language` and `SourceLang` fixed. Reject key changes and renames before package preparation. Map an explicitly requested supported text change using the verified native member headers and parent links. For a requested change to the parent and its saved source row, include both exact rows and apply the same text to the requested field in each. Carry all other saved values forward except for separately requested supported changes. Include only the rows in the plan and the parent or ancestor rows required by the native structure. Retain required headers, reject duplicate keys, unplanned rows and unexpected field changes, and leave members header-only when the plan has no data rows for them. Hold missing or ambiguous saved rows, invalid mappings and known effects that conflict with the request. Use fresh readback to verify preservation after the import. Prior import results are not required to approve a payload that passes these checks. Use the saved language identifiers on Update. Resolve create languages only for verified new parents, including within a mixed archive.

**Readback.** After terminal processing, obtain a fresh populated task export through the owning workflow. On create, verify the actual saved languages, source links and text against the qualified expected behavior and applicable target catalog. Catalog data establishes installed languages, while the populated export shows saved rows and text. On update, verify the requested text on the same saved parent and Language key, and compare all unrequested parent and translation values and linkage with the complete baseline. Missing rows or unavailable comparison leave verification pending. Report the exact difference and reconcile saved state through the owning workflow before any retry.

## Native Source-Row Mapping

Link an explicit source row to its approved parent using the Category Name or the full Category Name and Term Name key. Apply this per new category or term. Mirror the applicable parent Name and Description in the corresponding translation member.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTC.BASELINE | decision | 20 | evaluate_result | complete->MTC.DEPENDENCIES;unavailable->MTC.ISSUES;incomplete->MTC.ISSUES;ambiguous->MTC.ISSUES;contract_mismatch->MTC.ISSUES | MTC.INPUT | stop | Evaluate verified acquisition with mtc_native_package and mtc_saved_rows. Identify exact saved matches and confirmed absence. Retain saved language and source links for each existing parent. Validate retained create catalog evidence only when the native contract requires it |
