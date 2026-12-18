# Assistance Listing Number Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_aln_native_package | Package validation | Completed task-level template or populated export for ORA_GMS_MANAGE_CATALOG_OF_FEDERAL_ASSISTANCE_PROGRAMS and the selected project/environment | Check owning workflow provenance and destination, task and business-object identities, unmodified native metadata and exact member contract | Verified schema, task, environment, and applicable artifact provenance | An unavailable artifact leaves schema unknown. Partial evidence is incomplete. Wrong task, environment or member shape is a contract mismatch |
| find_aln_exact_number | Before reconciling a request and during independent readback | Completed, authorized populated task-level export for the selected environment, exact requested Numbers and all their language rows | Match Cfda literally. Match each translation by the relationship-qualified Cfda and Language, and record SourceLang. Verify complete scope before concluding zero matches | Exact listing, baseline fields and translations, or verified absence, with provenance | Complete zero permits native creation when the request allows it. Multiple matches hold the package. Failed, incomplete, or template-only acquisition leaves identity unresolved |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_create_languages | Create when verifying generated translations or when the qualified native field mapping requires a source code | Selected target and optional source language | GET /fscmRestApi/resources/11.13.18.05/languagesLOV through core.fusion-api.rest-api-client. Use REST-Framework-Version 9, onlyData=true, and paginate until hasMore=false | LanguageCode, Description, InstalledFlag, ActivationStatus | Require unique nonblank Fusion codes. Use the exact rules under Native Translation Handling | Verified target catalog and source code when needed | Hold dependent preparation or verification on denied, incomplete, conflicting or unresolved evidence |

## Business Field Mapping

| Business field | Native column | Preparation rule |
|---|---|---|
| Number | Cfda and relationship-qualified Cfda | Keep the same exact text in the parent and every intended translation |
| Program Title | ProgramTitle | Map to the parent and applicable language row according to the change plan |
| Agency and Assistance Type | Agency and AssistanceType | Map the free text directly in the parent and applicable language context |
| ALN Last Updated Date and Published Date | ModifiedDate and PublishedDate | Keep each calendar date separate and serialize as YYYY/MM/DD |
| Language and Source Language | Language and SourceLang | Resolve the qualified create source language. Carry existing language keys and source linkage from the verified baseline |

## Native Package Contract

| Member | Contract |
|---|---|
| ASM_SETUP_CSV_METADATA.xml | Keep the same-task native metadata bytes and the parent/translation object relationship |
| ORA_GMS_GRANTS_FEDERAL_DOMESTIC_ASSISTANCE_PROGRAM.csv | Cfda, Agency, AssistanceType, ModifiedDate, ProgramTitle, PublishedDate |
| ORA_GMS_GRANTS_FEDERAL_DOMESTIC_ASSISTANCE_PROGRAM_TRANSLATION.csv | ORA_GMS_GRANTS_FEDERAL_DOMESTIC_ASSISTANCE_PROGRAM.Cfda, Agency, AssistanceType, Language, ProgramTitle, SourceLang |
| Serialization | Keep the native parent member first and the translation member second, with complete native header order. Write UTF-8 without a byte order mark and quote all CSV fields. Keep unchanged native metadata and include only the planned rows |

## Native Translation Handling

**Create.** In authorized preparation, call `resolve_create_languages` only when qualifying translation generation or when the native mapping needs a source code. Record the target, lookup time, returned activation status, and the source selection. `InstalledFlag=B` identifies the base language and `I` identifies an additional installed language. Resolve an explicit source language to a unique base or installed row by exact Fusion code or exact catalog description. When a code is needed and none was supplied, use the sole base language. If that default is unavailable, request an explicit installed language. Reuse a complete lookup only within the same validation run, target, identity, operation scope and language context. Separate runs reacquire the catalog when needed. Task Hook validates the retained evidence locally.

Keep every required native translation member and its exact header. Prefer a header-only member when the task, target release and template evidence establishes that Fusion generates the required rows. When task-specific evidence requires an explicit source row, add exactly one linked row per affected new parent under the exact verified parent key. Set both `Language` and `SourceLang` to the resolved source code. Use the task's native source-row field mapping. Hold an unqualified package shape or source selection. In a separately authorized qualification, pass a candidate archive through the owning Data Loader validation, preview and approval. Reconcile any prior submission before preparing and approving changed bytes.

**Update.** Use a completed, populated FSM baseline with verified target, task, release, export time and digest. Match the full saved parent key and select the exact existing row by its saved `Language`. Keep the parent key, translated names, `Language` and `SourceLang` fixed. Reject key changes and renames before package preparation. Map an explicitly requested supported text change using the verified native member headers and parent links. For a requested change to the parent and its saved source row, include both exact rows and apply the same text to the requested field in each. Carry all other saved values forward except for separately requested supported changes. Include only the rows in the plan and the parent or ancestor rows required by the native structure. Retain required headers, reject duplicate keys, unplanned rows and unexpected field changes, and leave members header-only when the plan has no data rows for them. Hold missing or ambiguous saved rows, invalid mappings and known effects that conflict with the request. Use fresh readback to verify preservation after the import. Prior import results are not required to approve a payload that passes these checks. Use the saved language identifiers on Update. Resolve create languages only for verified new parents, including within a mixed archive.

**Readback.** After terminal processing, obtain a fresh populated task export through the owning workflow. On create, verify the actual saved languages, source links and text against the qualified expected behavior and applicable target catalog. Catalog data establishes installed languages, while the populated export shows saved rows and text. On update, verify the requested text on the same saved parent and Language key, and compare all unrequested parent and translation values and linkage with the complete baseline. Missing rows or unavailable comparison leave verification pending. Report the exact difference and reconcile saved state through the owning workflow before any retry.

## Native Source-Row Mapping

Link an explicit source row to its approved parent using the Cfda. Mirror ProgramTitle, Agency and AssistanceType from the approved parent row.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Export acquisition | Use the task-level export workflow for a same-task template or for separately authorized populated data. Consume its actual completed result in the selected project |
| Export destination | Require the owner workflow's canonical destination check before acquisition and persistence. Recheck that the artifact is in the selected project's exports tree before using it for preparation, handoff or readback |
| Scope or destination failure | Hold the lookup and dependent configuration. The owner restores the verified binding or access before continuing |
| Baseline freshness | Use evidence current for the authorized preparation or verification. Resolve known drift with the export owner before preview |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ALN.BASELINE | decision | 30 | evaluate_result | complete->ALN.PRESENCE;unavailable->ALN.ISSUES;incomplete->ALN.ISSUES;ambiguous->ALN.ISSUES;contract_mismatch->ALN.ISSUES | ALN.CONTEXT | stop | Evaluate the authorized export and establish exact saved parent and language values or absence. Validate retained create language evidence only when required by the native translation contract. Return unresolved lookups before assembly. |
