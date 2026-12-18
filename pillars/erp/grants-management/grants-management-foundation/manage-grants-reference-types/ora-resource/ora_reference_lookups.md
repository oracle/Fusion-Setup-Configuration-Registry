# Grants Reference Type Native Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_create_languages | Create when verifying generated translations or when the qualified native field mapping requires a source code | Selected target and optional source language | GET /fscmRestApi/resources/11.13.18.05/languagesLOV through core.fusion-api.rest-api-client. Use REST-Framework-Version 9, onlyData=true, and paginate until hasMore=false | LanguageCode, Description, InstalledFlag, ActivationStatus | Require unique nonblank Fusion codes. Use the exact rules under Native Translation Handling | Verified target catalog and source code when needed | Hold dependent preparation or verification on denied, incomplete, conflicting or unresolved evidence |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_grants_reference_native_package | Before relying on a task template or populated acquisition | Authorized task-level export outcome, environment and processing language, acquisition mode and completion, validated destination, metadata and native members | Bind metadata to task ORA_GMS_MANAGE_REFERENCES and definition object ORA_GMS_GRANTS_REFERENCE. Check exact member and header mapping. Require completed populated data and adequate scope when using a baseline to establish saved state or absence | Verified full parent and translation rows, processing language and task/package context | A template gives schema only. A missing, incomplete, unreadable, duplicated or mismatched package returns a technical issue; affected identity checks remain unassessed |
| find_grants_reference_type_by_exact_name | Before reconciling a definition or interpreting independent readback | Completed verified populated native acquisition and original requested Name | Match the complete ReferenceName exactly without rewriting case, spacing or Unicode. Include inactive or expired rows. Surface case or surrounding-space variants for resolution when they obscure identity; never use such variants as merge keys. Join translations on their complete parent name | Current Name, parent Description, From Date, To Date and every saved language row with its source language | Zero exact and no unresolved variant in a complete scope confirms absence. Several exact rows or an unresolved variant stop reconciliation and preserve all source rows |

## Native Package Contract

| Member | Contract |
|---|---|
| `ASM_SETUP_CSV_METADATA.xml` | Preserve the acquired metadata bytes and exact task/business-object identity. Check scope and completion through the export owner |
| `ORA_GMS_GRANTS_REFERENCE.csv` | Exact header order `ReferenceName,Description,EndDateActive,StartDateActive`. Each emitted parent row has the complete resulting setup values |
| `ORA_GMS_GRANTS_REFERENCE_TRANSLATION.csv` | Exact header order `ORA_GMS_GRANTS_REFERENCE.ReferenceName,Language,Description,ReferenceName,SourceLang`. Retain the full header. Include only rows required by the native translation plan |
| Encoding and dates | UTF-8 CSV with native quoting, LF record endings and date-only `YYYY/MM/DD` values. Represent an intentional open To Date as an empty cell |
| Identity and uniqueness | Parent key is full ReferenceName. Child key is full parent ReferenceName plus Language. Reject duplicate keys before handoff and retain the submitted lines for correction |
| Readback | Compare saved parent values against the plan. Compare existing language rows against the baseline, including Language, translated Name, Description and SourceLang. On create, record the rows FSM actually saved |

## Native Translation Handling

**Create.** In authorized preparation, call `resolve_create_languages` only when qualifying translation generation or when the native mapping needs a source code. Record the target, lookup time, returned activation status, and the source selection. `InstalledFlag=B` identifies the base language and `I` identifies an additional installed language. Resolve an explicit source language to a unique base or installed row by exact Fusion code or exact catalog description. When a code is needed and none was supplied, use the sole base language. If that default is unavailable, request an explicit installed language. Reuse a complete lookup only within the same validation run, target, identity, operation scope and language context. Separate runs reacquire the catalog when needed. Task Hook validates the retained evidence locally.

Keep every required native translation member and its exact header. Prefer a header-only member when the task, target release and template evidence establishes that Fusion generates the required rows. When task-specific evidence requires an explicit source row, add exactly one linked row per affected new parent under the exact verified parent key. Set both `Language` and `SourceLang` to the resolved source code. Use the task's native source-row field mapping. Hold an unqualified package shape or source selection. In a separately authorized qualification, pass a candidate archive through the owning Data Loader validation, preview and approval. Reconcile any prior submission before preparing and approving changed bytes.

**Update.** Use a completed, populated FSM baseline with verified target, task, release, export time and digest. Match the full saved parent key and select the exact existing row by its saved `Language`. Keep the parent key, translated names, `Language` and `SourceLang` fixed. Reject key changes and renames before package preparation. Map an explicitly requested supported text change using the verified native member headers and parent links. For a requested change to the parent and its saved source row, include both exact rows and apply the same text to the requested field in each. Carry all other saved values forward except for separately requested supported changes. Include only the rows in the plan and the parent or ancestor rows required by the native structure. Retain required headers, reject duplicate keys, unplanned rows and unexpected field changes, and leave members header-only when the plan has no data rows for them. Hold missing or ambiguous saved rows, invalid mappings and known effects that conflict with the request. Use fresh readback to verify preservation after the import. Prior import results are not required to approve a payload that passes these checks. Use the saved language identifiers on Update. Resolve create languages only for verified new parents, including within a mixed archive.

**Readback.** After terminal processing, obtain a fresh populated task export through the owning workflow. On create, verify the actual saved languages, source links and text against the qualified expected behavior and applicable target catalog. Catalog data establishes installed languages, while the populated export shows saved rows and text. On update, verify the requested text on the same saved parent and Language key, and compare all unrequested parent and translation values and linkage with the complete baseline. Missing rows or unavailable comparison leave verification pending. Report the exact difference and reconcile saved state through the owning workflow before any retry.

## Native Source-Row Mapping

Link an explicit source row to its approved parent using the ReferenceName. Mirror ReferenceName and the permitted parent Description value.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Acquisition | Delegate to `shared.setup-export.task-level-export` in the bound project. Require the export owner's canonical destination validation before acquisition, persistence and resume. Keep exports and process logs beneath the bound project's `exports/` tree |
| Handoff | Consume the owning workflow's actual destination-check result, bound to the same project, environment, task and destination. A refused or unavailable check stops acquisition or preparation. Keep task evidence in the bound project's owner-designated locations |
| Scope completeness | The absence conclusion requires a completed populated read covering the identity and relevant language rows. A filtered read, missing member or unsuccessful lookup cannot establish absence beyond its verified scope |
| Fresh verification | Use an independent owner-routed setup export to compare saved state after submission. Use the same processing language and task identity as the baseline |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRT.BASELINE | decision | 20 | evaluate_result | complete->GRT.DEPENDENCIES;unavailable->GRT.ISSUES;incomplete->GRT.ISSUES;ambiguous->GRT.ISSUES;contract_mismatch->GRT.ISSUES | GRT.INPUT | stop | Evaluate the owner-supplied acquisition through verify_grants_reference_native_package and find_grants_reference_type_by_exact_name. Classify denied, incomplete, ambiguous and inconsistent evidence separately. Retain saved fields for each complete match |
