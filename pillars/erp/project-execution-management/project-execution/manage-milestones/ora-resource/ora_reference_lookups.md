# Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| resolve_milestone_write_window | Before the baseline for a live code or DFF write and when resuming or rechecking it | Selected project run and artifacts through Project State Manager and Artifact Registry with the task owner's recorded confirmation | Apply the recorded write-window rules to the exact request, target, approved profile, lookup type and all requested codes | Current confirmation reference and reserved scope | Hold on missing, conflicting, expired, superseded or withdrawn confirmation |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| resolve_milestone_lookup_parent | Before comparing any code | Selected profile and LookupType=PJT_REQMT_MILESTONE | GET /fscmRestApi/resources/11.13.18.05/standardLookups?q=LookupType='PJT_REQMT_MILESTONE' | LookupType, Meaning, ModuleId, CustomizationLevel, RestAccessSecured, Description, native audit columns and links | Exactly one complete exact type at User level with authenticated REST exposure | Existing parent fields and returned lookupCodes child link | Return MILESTONE_PARENT_UNVERIFIED and leave code checks unassessed. |
| resolve_milestone_codes | After the parent is resolved | Parent's server-issued lookupCodes link and optional requested code | GET the lookupCodes child link from the exact parent | LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag, CreatedBy, CreationDate | Page the unfiltered collection including inactive and future codes and compare exact LookupCode | Complete saved code index | A complete zero match supports a proposed create. Incomplete or duplicate rows return MILESTONE_LOOKUP_UNVERIFIED. |
| resolve_milestone_extension | Before previewing lookup type or DFF intent | Same-target lookup baseline, exact request and any saved context | GET standardLookups/describe and follow its deployed context links and the exact code's returned lookupsDFF link through Apps Common Lookups | Writable type or DFF metadata, named segments, current deployed context, complete values and item links | Match the exact parent and any saved code and bind links to the configured origin. Resolve both the saved and requested context schemas, using the base schema for a clear. | Metadata and saved-item evidence for the offline proposal | Hold the preview if required metadata, context, links or saved values are unavailable. |
| resolve_milestone_dff_continuation | After a verified native phase or before a DFF-only handoff, at approval recheck and at saved-state reconciliation | Retained request and initial evidence for the same profile, with the native result when required | Repeat resolve_milestone_lookup_parent, resolve_milestone_codes and resolve_milestone_extension through Apps Common Lookups | Complete fresh native snapshot, fresh deployment metadata and exact saved DFF item per planned code | Capture new evidence using the current write window and verified origin. A completed native phase can be checked against the original baseline without issuing another native request. | Independent saved snapshot and DFF evidence for continuation or readback | Hold on ambiguous identities, incomplete responses, missing metadata or unavailable readback. |

## Lookup Execution Rules

| Situation | What Happens |
| --- | --- |
| Read-only lookup or readback | Delegate to Apps Common Lookups. Verify the same approved Fusion origin and follow the validated child link using the owning workflow. |
| Paging | Use a consistent page size and sequential offsets. Stop only at hasMore=false. Treat denied or malformed results as unavailable. |
| Submission snapshot | After approval for a create, bulk create or update, run resolve_milestone_lookup_parent and resolve_milestone_codes again while the write window applies. Use a separate project file and retain the distinct acquisition record with the same project, task, target and approved profile as the approved baseline. Separate acquisitions can return identical values. |
| Effective state | Derive milestone availability from the saved Enabled flag and inclusive effective dates. A missing date is an open bound. |
| Extension evidence envelope | Select the verified profile in the Apps Common Lookups read workflow and use REST Framework Version 9. Match the selected environment and origin to the baseline and evidence before planning. Retain the acquisition record. Stop if the profile binding cannot be established. |
| Extension metadata | Store the standardLookups/describe response as describe. Follow the DFF subtype mapping for each requested or saved nonblank context. Store the mapping as context_mapping and each returned describe response by exact code under context_schemas. Use the base schema for the destination of a clear and retain the saved context schema. Follow the deployed list of values when exposed. |
| Current flexfield item | For each existing code with DFF intent, use the exact code's returned lookupsDFF link. Verify that the complete collection contains one item for that code, all saved segment fields and the item's own self link. For a single request store the collection as dff_collection. For a bulk request store each collection under its exact code in dff_collections_by_code. Use deployed metadata for proposed new codes. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJT.MILESTONE.RESOLVE_EXTENSION | decision | 24 | reference_lookup | complete->PJT.MILESTONE.PLAN_EXTENSION;blocked->RETURN_ISSUES | PJT.MILESTONE.SELECT_OPERATION | stop | Apply resolve_milestone_extension and retain complete read-only baseline and metadata evidence for the requested preview. |
| PJT.MILESTONE.RESOLVE_PARENT | decision | 40 | reference_lookup | exact->PJT.MILESTONE.RESOLVE_CODES;blocked->RETURN_ISSUES | PJT.MILESTONE.APPLY_DEFAULTS | stop | Apply resolve_milestone_lookup_parent to the authorized baseline supplied by the owning workflow. |
| PJT.MILESTONE.RESOLVE_CODES | decision | 50 | reference_lookup | complete->PJT.MILESTONE.PLAN_ROW;blocked->RETURN_ISSUES | PJT.MILESTONE.RESOLVE_PARENT | stop | Apply resolve_milestone_codes to the complete baseline and retain saved fields. |
| PJT.MILESTONE.RESOLVE_DEFERRED_SAVED | decision | 52 | reference_lookup | complete->PJT.MILESTONE.COMPARE_DEFERRED_STATE;blocked->RETURN_ISSUES | PJT.MILESTONE.CHECK_DFF_CONTINUATION | stop | Apply resolve_milestone_dff_continuation and retain separately acquired evidence beside the original plan. |
| PJT.MILESTONE.COMPARE_SAVED_STATE | decision | 70 | evaluate_result | matched->PJT.MILESTONE.VERIFIED;differs->RETURN_ISSUES | PJT.MILESTONE.PLAN_ROW | stop | Compare the independent same-target snapshot with the planned values, preserved fields, parent and siblings. |
| PJT.MILESTONE.COMPARE_DEFERRED_STATE | decision | 72 | evaluate_result | pending->PJT.MILESTONE.DFF_READY;matched->PJT.MILESTONE.DFF_MATCHED;differs->RETURN_ISSUES | PJT.MILESTONE.RESOLVE_DEFERRED_SAVED | stop | Compare saved native fields against the retained plan, verify existing DFF preservation, and compute exact pending items. When approval exists, recheck its item, body and expected values or verify the saved result. |
