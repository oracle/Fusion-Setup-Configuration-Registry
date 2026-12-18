# Manage HCM Extract Definitions Error Handling

Error handling keeps validation, preview, approval, and `core.data-loader` execution from replaying uncertain or stale work.

## Minimum Release Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return HCM_EXT_DEF.RELEASE_BLOCKED. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Custom parameter base name, ESS name, or XML tag is missing | Apply task naming rules and validate the result before requesting technical input; report only unresolved business values |
| Parameter names are invalid, exceed live length limits, or collide within the requested parent definition | Stop before preview; identify affected parameters and fields and request a corrected name or valid explicit override |
| Parameter data type is unresolved or ambiguous | Report supplied value and returned candidates; ask for a precise data type before preview |
| Extract Definition update identity is unresolved | Stop before preview and report `DefinitionName` |
| Extract Parameter update identity is unresolved | Stop before preview and report `DefinitionName` and `ParameterName` |
| Extract Block update identity is unresolved | Stop before preview and report `DefinitionName` and `BlockName` |
| Extract Record update identity is unresolved | Stop before preview and report `DefinitionName`, `BlockName`, and `RecordName` |
| Extract Definition, Extract Parameter, Extract Block, or Extract Record update contains an unsupported field | Stop before preview and list the supported fields for that target |
| Extract Block threading update cannot resolve exactly one applicable definition flow or BaseFlowId | Stop before metadata lookup and report the unresolved flow evidence |
| Extract Block threading eligibility lookup fails authentication, authorization, transport, timeout, malformed-response, or Fusion API validation | Report the actual failure and stop before metadata lookup or DAT generation |
| Extract Block threading update finds one or more Extract Runs for the definition flow | Stop only the threading update and report that Threading Action Type and Threading Database Item Group are locked after the extract has run |
| Extract Block threading action is unresolved or ambiguous | Stop before preview and ask for a precise Threading Action Type |
| Extract Block threading DBI is unresolved, ambiguous, or outside the resolved block user entity | Stop before preview and ask for a precise Threading Database Item Group within that user entity |
| Extract Block threading update resolves to object action without a threading DBI | Stop before preview and ask for Threading Database Item Group |
| Extract Parameter lookup resolution fails | Stop before preview and ask for a precise lookup value |
| Extract Parameter update dependencies are invalid | Stop before preview and report the conflicting values |
| Enable Object Snapshot has a value other than `Y` or `N` | Stop before preview and ask for a valid checkbox value |
| Enable Object Snapshot is requested for a block without `MultiThreadActType` | Stop before preview and report that the option is available only for a threaded block |
| Conflicting Enable Object Snapshot values are supplied for block updates under one definition | Stop before preview and ask for one definition-level value |
| Extract Block criteria identity is unresolved | Stop before preview and report `DefinitionName`, `BlockName`, and the requested criterion |
| Extract Block link identity is unresolved | Stop before preview and report `DefinitionName`, `BlockName`, and the requested link |
| Fusion rejects an Extract Definition, Extract Parameter, Extract Block, criteria, link, or companion definition PATCH row | Report the affected target and the row-level loader message |
| A requested update clear is unsupported | Preserve the existing value and stop for corrected user input |
| Update definition target was not found | Stop before DAT generation and report `DefinitionName` |
| Update definition target resolved ambiguously | Stop before DAT generation and report the conflicting target count |
| Update parameter target was not found | Stop before DAT generation and report `DefinitionName` and `ParameterName` |
| Update parameter target resolved ambiguously | Stop before DAT generation and report the conflicting target count |
| Resolved update parameter belongs to another definition | Stop before DAT generation and report the expected and returned parent identity |
| Update block target was not found | Stop before DAT generation and report `DefinitionName` and `BlockName` |
| Update block target resolved ambiguously or belongs to another definition | Stop before DAT generation and report the conflicting target count or parent mismatch |
| Update block criterion or link was not found, resolved ambiguously, or belongs to another block | Stop before DAT generation and report the requested child and parent block identity |
| Update record target was not found, resolved ambiguously, or belongs to another block or definition | Stop before DAT generation and report `DefinitionName`, `BlockName`, and `RecordName` |
| Resolved update record has incomplete effectivity evidence | Stop before DAT generation and report the missing effective date |
| Extract Generate Formula metadata or action template is unresolved | Stop before record update DAT generation and report the current business-object contract gap |
| Resolved update target is noneditable | Stop before DAT generation and report the affected definition, parameter, block, or record |
| Update target lookup fails authentication, authorization, transport, timeout, malformed-response, or Fusion API validation | Report the actual failure and stop before metadata lookup or DAT generation |
| Update target name changes after resolution | Discard the prior evidence and rerun the applicable definition, parameter, block, criterion, link, or record resolver |
| Delete Extract identity is unresolved | Stop before DAT generation and report `DefinitionName` |
| Delete Extract Block identity is unresolved | Stop before DAT generation and report `DefinitionName` and `BlockName` |
| Delete Extract Record identity is unresolved | Stop before DAT generation and report `DefinitionName`, `BlockName`, and `RecordName` |
| Delete Parameter identity is unresolved | Stop before DAT generation and report `DefinitionName` and `ParameterName` |
| Delete Extract target is missing, ambiguous, noneditable, or stale | Stop before metadata lookup or DAT generation and report the exact target issue |
| Delete Extract Block cannot be resolved uniquely within the requested Extract Definition | Stop before metadata lookup or DAT generation and report the requested definition and block names |
| Delete Extract Block resolver evidence is inconsistent or stale | Discard the evidence and resolve the definition and block again before metadata lookup |
| Delete Parameter target is missing, ambiguous, noneditable, stale, or belongs to another definition | Stop before metadata lookup or DAT generation and report the exact target or parent mismatch |
| Delete target lookup fails authentication, authorization, transport, timeout, malformed-response, or Fusion API validation | Report the actual failure and stop before metadata lookup or DAT generation |
| `Delete Extract Definition` metadata differs from the required action contract | Stop before source generation and report the exact business-object, URL, surrogate-ID, payload-schema, or header mismatch |
| `Delete Extract Data Group` metadata is unavailable or differs from the required current action contract | Stop before source generation and report the exact business-object, URL, surrogate-ID, payload-schema, attribute, template, or header mismatch |
| Delete Extract Record cannot be resolved uniquely within the requested Extract Block, is noneditable, has stale resolver evidence, or has inconsistent parent identity | Stop before metadata lookup or DAT generation and report the exact record or parent mismatch |
| `Delete Extract Record` metadata is unavailable or differs from the required current action contract | Stop before source generation and report the exact business-object, URL, surrogate-ID, payload-schema, attribute, template, or header mismatch |
| Fusion rejects a Delete Extract, Delete Parameter, Delete Extract Block, or Delete Extract Record row | Report the target identity and row-level loader or action message; preserve the generated source and status evidence |
| Delete operation upload or initiation has an uncertain outcome | Perform read-only status recovery where available and do not retry automatically |
| A required conditional parameter value or coded override contract is unresolved | Stop before preview and identify the exact conditional requirement or missing declared lookup contract |
| Required information is missing | Ask only for the missing business value and stop before preview |
| Scratch Extract Definition creation has a populated `result.DefinitionName` from `checkDuplicateDefinitionName` | Stop before any extract-specific lookup or artifact generation, report that the supplied name already exists, and ask for a different Extract Definition Name |
| The user supplies a different Extract Definition Name after a duplicate result | Discard the previous result and rerun the name-availability check automatically before continuing |
| The name-availability request fails authentication, authorization, transport, timeout, malformed-response, or Fusion API validation | Report the actual failure and stop; do not interpret the name as available and do not use another endpoint or existing data as fallback |
| The name-availability response does not contain an object-valued `result` | Stop and report an invalid response contract; do not continue creation |
| The name-availability response contains a nonblank `result.DefinitionName` different from the requested name | Stop and report inconsistent endpoint evidence; do not classify the requested name as either duplicate or available |
| The current DefinitionName differs from the name recorded in availability evidence | Discard the stale evidence and rerun the check for the current name |
| An explicitly supplied extract session LDG context is blank, nonnumeric, zero, or negative after supported alias normalization | Stop before source generation and ask for a positive numeric LDG identifier |
| Multiple different LDGIDs are supplied through accepted aliases anywhere in the current request | Stop before source generation and report the distinct conflicting values |
| A generated root or child row whose live template section supports `Session-LDGID` omits the request-level value | Regenerate that row using the request-level `Session-LDGID` |
| A generated row contains a `Session-LDGID` different from the request-level value | Regenerate it using the request-level value; stop when different explicit user values caused the conflict |
| No request-level LDGID was supplied but generated source contains `Session-LDGID` | Remove the attribute from every generated section and revalidate |
| An ADF_REST live UCM template section does not support `Session-LDGID` | Omit the DAT attribute from that section; do not use the DAT template alone to classify RAW_REST HTTP-header support |
| `REQUEST_LDG_CONTEXT_LOST`: an established request-level `Session-LDGID` is not retained through a later operation | Restore `RequestSessionLdgId` from the current request context and stop before preview or upload until propagation is complete |
| `RAW_REST_LDG_HEADER_NOT_BOUND`: a Level-2 RAW_REST action declares `Session-LDGID` in MetadataOverride.Headers but has no binding | Bind the exact `RequestSessionLdgId`; do not add an unsupported DAT column |
| `RAW_REST_LDG_HEADER_MISMATCH`: a Level-2 RAW_REST action binds a value different from `RequestSessionLdgId` | Replace the binding with the exact request-level value and revalidate |
| `RAW_REST_LDG_HEADER_BINDING_UNAVAILABLE`: the runtime cannot bind a dynamic `Session-LDGID` declared by the RAW_REST metadata | Stop before preview or upload and report the header-binding limitation; never silently omit the established request-level LDG context |
| No request-level LDGID was supplied but a Level-2 RAW_REST action binds `Session-LDGID` | Remove the action-header binding and revalidate |
| Data Loader metadata cannot be resolved | Stop before source generation, validation, packaging, upload, or initiation |
| Extract Delivery Options template lacks usable `METADATA` sections | Stop before preview/upload and report the BO/template contract issue; do not proceed from synthesized component metadata alone |
| Extract Type or Consumer lookup has no exact match and no single unambiguous returned partial match, or has many candidate matches | Report the unresolved or ambiguous value, show candidate values when useful, and ask for a precise value |
| Explicit Enhanced Extract is requested for an Extract Type outside `BENCARRIER`, `FULLPRF`, `HRAR`, `ORA_RECAR`, `PAYINT`, and `PAYROLLAR` | Stop before source generation and report that the resolved Extract Type does not support Enhanced creation |
| Automatic Enhanced-mode resolution cannot resolve exactly one `ORA_HEX_EXTRACT_SYSTEM_DEFAULTS` group or exactly one `EXT_TYPE_<ExtractTypeCode>` feature row | Stop before source generation and report the unresolved or ambiguous configuration evidence |
| Required Enhanced-mode configuration lookup fails authentication, transport, timeout, malformed-response, or Fusion API validation | Report the actual failure and stop; do not silently choose Normal mode |
| Effective `ParamFeatureValue` and `ParamFeatureValueMeaning` are unknown or contradictory | Stop before source generation and report both effective values; do not substitute the default-value fields |
| Final ExtractMode and generated `EnhancedExtract` disagree | Regenerate the root row with `EnhancedExtract=ORA_FULL_EXTRACT` for Enhanced mode or omit the field for Normal mode |
| Consumer is generated into `AttributeNineteen` without `resolve_extract_consumer_lov` evidence | Stop before preview and resolve Consumer through the selected extract type's consumer LOV |
| User entity resolution attempts any endpoint other than `extractBlockUserEntitiesLOV` | Stop before preview and resolve through `resolve_extract_block_user_entity_lov` |
| Initial exact user-entity name query completes successfully with zero rows | Query the alternate declared name field. Run one bounded `limit=500` collection fallback only when both exact name queries complete successfully with zero rows |
| User-entity query times out, fails authorization, encounters a transport or Fusion API failure, or returns a malformed response | Report the actual failure and selected query field; do not classify it as no match, switch fields as a no-match fallback, or begin an unfiltered collection request |
| User-entity exact or fallback matching returns multiple distinct candidates | Stop before preview, report the candidate identities without selecting one, and ask for a precise UserEntityId, BaseUserEntityName, or UserEntityName |
| Block threading database item resolution attempts any endpoint other than `extractThreadingDBIsLOV` | Stop before preview and resolve through `resolve_extract_threading_dbi_lov` |
| Data element DBI resolution does not use `userEntityDatabaseItems` filtered by the parent block user entity ID | Stop before preview and resolve through `resolve_user_entity_database_item` |
| `DbiGroupId` is missing for DBI-backed data element creation | Stop before preview and resolve the data element DBI again through `userEntityDatabaseItems` |
| Data element `DataType` is missing or not `N`, `D`, or `T` | Stop before preview and ask for the data type |
| Data element `ShortCode`, `InformationColumn`, generated flags, or `StartDate` are missing or invalid | Stop before preview and regenerate from task-local defaults |
| Final `extractDataElements` DAT contains empty/non-standard template fields | Regenerate the DAT using only the task-standard field set before preview |
| Source validation fails | Stop and show the validation issue, affected source row or artifact, and safe next action |
| Source validation fails and an alternate endpoint or existing-row inference is being considered | Stop before preview; validation is a conformance gate for the task-defined source contract |
| Fusion load fails with an LOV binding error for an optional root attribute | Remove the optional attribute unless its LOV contract and generated value are resolved; regenerate, validate, and preview a fresh artifact before approval |
| Extract block/data group parent definition cannot be resolved | Stop before preview and ask for the parent extract definition identity |
| Fusion load reports a missing parent extract definition identifier for `extractBlocks` | Recheck live `Extract Data Groups` metadata, regenerate the block source using the metadata-supported parent reference attribute, and verify whether the parent extract already exists or is being created in the same artifact |
| Extract Data Groups load or validation reports missing template fields for a scratch block/data group | Reclassify those fields against the live runtime result. If the operation is template/copy-based, require template source context. If the operation is scratch creation, add only proven task-local generation/defaulting behavior; otherwise stop before upload with the exact runtime error |
| Extract record parent definition or block cannot be resolved | Stop before preview and ask for the parent extract definition and block identity |
| Extract record type or process code has no exact match and no single unambiguous returned partial match, or has many candidate matches | Report the unresolved or ambiguous value, show candidate values when useful, and ask for a precise value |
| A generated Extract Record row is missing common record fields after defaulting | Regenerate `BaseRecordName`, effective dates, sequence, XML tag, and `RestAction` from the common record contract, then revalidate |
| A Detail record is missing Detail-specific fields after defaulting | Regenerate `TypeCode`, `ProcessCode`, `FlexStructureCode`, `HideFlg`, and `RequiredFlg` from the Detail record contract, then revalidate |
| A hierarchy traversal record is missing hierarchy-specific fields after defaulting | Regenerate `TypeCode=O`, `_h` names, parent `ReportBlockId`, and child `NextBlockId` together with the common record fields, then revalidate |
| A requested threading or DBI-bound feature has multiple database item candidates after exact and normalized candidate matching inside `extractThreadingDBIsLOV` | Stop before preview and ask for the precise DBI/database-item selection rather than choosing automatically |
| MultiThreadActType resolves to `O` but Multi DBI is missing or unresolved | Stop before preview and ask for Multi DBI Name or MultiDbiId; resolve it through `extractThreadingDBIsLOV` before generating `MultiDbiId` |
| Upload readiness fails before approval | Stop before requesting approval; fix the ZIP path/name, fingerprint mismatch, uploader envelope shape, or JSON encoding first |
| Upload readiness finds separate ZIPs for DAT files assigned to one execution level | Regenerate one combined ZIP for that level, revalidate the level's DAT set, and request approval for its fingerprint |
| Multi-block hierarchy is invalid, cyclic, disconnected, or has zero or multiple roots | Stop before Level-0 generation and report the affected block relationships |
| Level-0 Data Loader load did not complete successfully | Stop before persisted block lookup or Level-1 generation |
| A requested block is missing or ambiguous after Level-0 success | Stop before Level 1 and report the exact unresolved `DefinitionName + BlockName` key |
| A non-root block lacks a block link or hierarchy record | Stop before Level-1 preview and regenerate both structural rows from the validated hierarchy |
| A hierarchy record and its block link disagree on parent or child identity | Stop before Level-1 preview and regenerate both rows from the same hierarchy edge |
| Hierarchy and user-defined records collide on sequence within one parent block | Reallocate one shared sequence starting at `5` and incrementing by `5` in intended order |
| Generated execution levels do not match the requested operations and block structure | Regenerate the execution-level plan before preparing artifacts |
| Level 2 is included in the execution plan | Verify the applicable creation levels completed successfully before definition-ID resolution and Level-2 generation |
| A subsequent request contains Generate All Formulas and Compile All Formulas | Verify the earlier creation-level completion and prepare the Level-2 execution plan |
| Level-1 Data Loader load did not complete successfully | Stop before Level-2 DAT generation |
| Created extract definition cannot be resolved by `DefinitionName` | Stop the dependent level and report the unresolved definition name |
| Created extract definition resolves to multiple rows | Stop the dependent level and ask for disambiguation |
| `generateAllFormulas.dat` is prepared in Level 0 or Level 1 | Remove it and regenerate the affected preview; keep it only in Level 2 |
| `compileAllFormulas.dat` is prepared in Level 0 or Level 1 | Remove it and regenerate the affected preview; keep it only in Level 2 |
| Any level ZIP is prepared without current preview and approval | Stop before upload and request approval for that level's ZIP fingerprint |
| DAT-only path attempts to require XLSX/sample workbook output | Treat XLSX output as optional review support and continue with direct DAT validation when supported |
| DAT-only request reaches ZIP, approval, upload, or initiation preparation | Stop after the validated DAT path and validation result unless the user later asks to proceed toward live creation |
| Live creation request stops at DAT-only validation | Prepare and verify the upload ZIP/readiness preview before asking for approval, unless the user explicitly limited the request to a DAT artifact |
| A one-off source-generation runner is needed | Stop and ask for explicit approval before creating workaround code outside supported Data Loader paths |
| Preview is stale | Revalidate and regenerate the preview before seeking approval |
| Approval is missing or stale | Stop before any Fusion side effect and request approval for the exact current preview and fingerprint |
| Live POST may have reached Fusion but response capture failed | Do not retry automatically; perform read-only recovery/status lookup where available; disclose duplicate-create or duplicate-action risk before any approved retry |
| Fusion job fails after initiation | Retrieve and persist available ProcessLog or status payload through the active workflow and preserve partial successes with errors |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing task identity, operation, required field, source artifact, or parser-compatible encoding | Ask for the missing or corrected input |
| catalog mismatch | Task, business object, discriminator, or metadata contract does not match the selected task | Reroute or re-author before preview |
| auth/authz | Active workflow reaches a read-only or live step but credentials or privileges are not valid | Refresh cached token once for 401 or 403 where permitted, otherwise stop |
| transport/environment | Network, pod, timeout, or environment issue prevents the declared lookup or operation | Report environment, operation, last status, and retry or next-check path |
| Fusion API | Fusion lookup, upload, initiation, or status call returns an application error | Report the redacted error and stop before retry |
| approval blocker | Current approval does not bind to task identity, operation, business object, preview, validation result, and fingerprint | Show the current preview and request explicit approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview gate | Task identity; operation route; selected business object; generated source shape; resolved values; validation result; artifact fingerprint |
| Approval gate | Exact target environment; operation; selected business object; immutable source artifact or payload reference; validation result; artifact fingerprint |
| Upload-readiness gate | Upload ZIP path/name; source artifact path; artifact fingerprint; envelope shape check; JSON encoding check |
| Polling timeout | Environment; operation; TaskCode or job; ProcessId or requestId when available; last status; elapsed wait; next-check or retry path |
| Failed Fusion job | Redacted ProcessLog or status payload reference when available; partial successes; errors array; nonzero status |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Task identity does not match Manage HCM Extract Definitions | Do not validate, preview, package, upload, or initiate |
| Business object is not one of the task-supported registered Extracts business objects for its declared phase | Stop execution and report the unsupported business object |
| Source validation is missing or stale | Do not request approval or perform live handoff |
| Approval is missing or stale | Do not upload or initiate |
| Scratch creation has unresolved mandatory or conditional fields | Do not generate the preview as ready |
| Generated source includes unauthorized child rows | Do not include child rows in the source artifact |
| Reusable resources contain credentials or environment-specific identifiers | Do not persist or publish the resource until sanitized |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HCM_EXT_DEF.READY_FOR_SECOND_LEVEL_DATALOADER_HANDOFF | terminal | 128 | terminal | none | HCM_EXT_DEF.GATE_SECOND_LEVEL_APPROVAL | stop | ExecutionLevelPlan.RequiresLevelTwo=true and Level-2 validation, preview, and approval gates passed |
| HCM_EXT_DEF.GATE_SECOND_LEVEL_APPROVAL | step | 127 | execution_gate | approved->HCM_EXT_DEF.READY_FOR_SECOND_LEVEL_DATALOADER_HANDOFF;missing->HCM_EXT_DEF.RETURN_ISSUES | HCM_EXT_DEF.GATE_SECOND_LEVEL_PREVIEW | stop | ExecutionLevelPlan.RequiresLevelTwo=true before Level-2 Fusion upload or initiation |
| HCM_EXT_DEF.GATE_SECOND_LEVEL_PREVIEW | step | 126 | execution_gate | ready->HCM_EXT_DEF.GATE_SECOND_LEVEL_APPROVAL;blocked->HCM_EXT_DEF.RETURN_ISSUES | HCM_EXT_DEF.GENERATE_SECOND_LEVEL_SOURCE | stop | ExecutionLevelPlan.RequiresLevelTwo=true before Level-2 approval or `core.data-loader` execution |
| HCM_EXT_DEF.WAIT_FIRST_LEVEL_LOAD_SUCCESS | step | 121 | execution_gate | success->HCM_EXT_DEF.RESOLVE_CREATED_EXTRACT_DEFINITION_ID;blocked->HCM_EXT_DEF.RETURN_ISSUES | HCM_EXT_DEF.READY_FOR_DATALOADER_HANDOFF | stop | ExecutionLevelPlan.RequiresLevelTwo=true |
| HCM_EXT_DEF.GATE_LEVEL_ZERO_PREVIEW | step | 93 | execution_gate | ready->HCM_EXT_DEF.GATE_LEVEL_ZERO_APPROVAL;blocked->HCM_EXT_DEF.RETURN_ISSUES | HCM_EXT_DEF.GENERATE_LEVEL_ZERO_SOURCE | stop | Before Level-0 approval or handoff |
| HCM_EXT_DEF.GATE_LEVEL_ZERO_APPROVAL | step | 94 | execution_gate | approved->HCM_EXT_DEF.READY_FOR_LEVEL_ZERO_DATALOADER_HANDOFF;missing->HCM_EXT_DEF.RETURN_ISSUES | HCM_EXT_DEF.GATE_LEVEL_ZERO_PREVIEW | stop | Before Level-0 Fusion upload or initiation |
| HCM_EXT_DEF.READY_FOR_LEVEL_ZERO_DATALOADER_HANDOFF | terminal | 95 | terminal | none | HCM_EXT_DEF.GATE_LEVEL_ZERO_APPROVAL | stop | Level-0 validation, preview, and approval gates passed |
| HCM_EXT_DEF.WAIT_LEVEL_ZERO_LOAD_SUCCESS | step | 96 | execution_gate | success->HCM_EXT_DEF.RESOLVE_LEVEL_ZERO_DEFINITION_ID;blocked->HCM_EXT_DEF.RETURN_ISSUES | HCM_EXT_DEF.READY_FOR_LEVEL_ZERO_DATALOADER_HANDOFF | stop | Multi-block Level 0 was uploaded and initiated |
| HCM_EXT_DEF.RELEASE_BLOCKED | terminal | 140 | terminal | none | none | stop | Release eligibility failed; disclose unavailable with detected and required versions for a lower release, or blocked with the actual failure class for missing, invalid, or failed verification; no task-specific operation is authorized |
| HCM_EXT_DEF.GATE_PREVIEW | step | 100 | execution_gate | ready->HCM_EXT_DEF.GATE_APPROVAL;blocked->HCM_EXT_DEF.RETURN_ISSUES | none | stop | Reached from the standard Level-1 branch after HCM_EXT_DEF.PLAN_EXECUTION_LEVELS or from the multi-block branch after HCM_EXT_DEF.GENERATE_LEVEL_ONE_SOURCE; before Level-1 approval or `core.data-loader` execution |
| HCM_EXT_DEF.GATE_APPROVAL | step | 110 | execution_gate | approved->HCM_EXT_DEF.READY_FOR_DATALOADER_HANDOFF;missing->HCM_EXT_DEF.RETURN_ISSUES | HCM_EXT_DEF.GATE_PREVIEW | stop | Before any Fusion upload or initiation |
| HCM_EXT_DEF.READY_FOR_DATALOADER_HANDOFF | terminal | 120 | terminal | none | HCM_EXT_DEF.GATE_APPROVAL | stop | Validation, preview, and approval gates passed |
| HCM_EXT_DEF.RETURN_ISSUES | terminal | 130 | terminal | none | none | stop | Any validation, lookup, dependency, design, preview, approval, or live-readiness issue occurs |
