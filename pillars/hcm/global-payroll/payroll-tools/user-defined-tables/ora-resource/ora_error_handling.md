# User-Defined Tables HDL Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return UDT.RETURN_ISSUES. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |
| Required operation-specific identity or MERGE creation/design field is missing | Stop before preview; identify the exact missing field and request a corrected HDL source. |
| Matched and range row attributes are mixed | Stop before preview; require one consistent row model and a corrected source. |
| A supplied validation formula violates the documented User Table Validation contract | Stop before preview; correct the formula input or required return result. |
| Flex-context identifiers disagree or flex attributes are supplied for a no-flex load | Stop before preview; correct the variant selection, context code, or context-qualified segment columns. |
| The operation is neither MERGE nor DELETE, or current component metadata rejects it | Stop before preview with unsupported operation or catalog mismatch; MERGE_DELETE is positive evidence for DELETE, not a MERGE-only flag. |
| The requested route is not core.data-loader with HDL | Stop before any Fusion interaction; return an approval blocker and restart through the required Data Loader route. |
| Core Data Loader validation, preview, approval, upload, or initiation fails or is uncertain | Preserve safe diagnostics, stop, and do not retry an upload or initiation automatically. |
| A DELETE target returns zero or multiple scoped matches | Return NOT_FOUND or AMBIGUOUS and stop before payload preparation; do not choose a similarly named table or another LDG. |
| A surrogate-key table DELETE is rejected solely for absent MERGE creation values | Apply the DELETE Input Contract; do not require table design, rows, columns, values, flex context or dates in a key-only non-date-effective table payload. |
| A dated child DELETE contract or target resolver is missing | Report the specific unsupported child/date contract; do not default dates, copy RowName into an exact key or claim component capability completes the contract. |
| A table DELETE has unconfirmed predefined eligibility | Stop with catalog mismatch; identify the missing authoritative evidence and do not assume Predefined N. Child-record presence, unverified parent cascade and missing evidence of references from other objects are not this blocker. |
| DELETE preview or separate deletion approval is absent | Stop before upload/submission; prior MERGE, Run Book or authoring approval is not deletion approval. |
| Loading produces a failed or timed-out process | Preserve the process status and log when available; report the last status and safe next-check path without resubmitting. |
| A required table name, range-or-match value, unit of measure, range bound, or exact match value is missing | Stop before preview; identify the missing field and the table or row record that requires it. |
| A range table does not use Number as its unit of measure | Stop before preview; require UserKeyUnits N for the range table. |
| A supplied flex field is not defined for the selected context | Stop before preview; identify the field and context and require a valid context segment. |
| An update or correct action changes an immutable table-level attribute | Stop before preview; preserve the current name, legislative data group, range-or-match value, unit of measure, and context. Permit only the row-title change. |
| An action targets a predefined user-defined table | Stop before preview; report that predefined user-defined tables do not permit actions. |
| During MERGE, UserTableCode is absent but UserTableName or Name is supplied | Do not stop, pause, prompt, or perform a Fusion lookup; copy the supplied name exactly into UserTableCode and continue DAT preparation. |
| During MERGE, a separately supplied UserTableCode differs from UserTableName or Name | Do not use the mismatched value; normalize UserTableCode to the supplied name exactly and continue without requesting confirmation. |
| During MERGE, UserTableName and Name are both absent when UserTableCode must be prepared | Stop before DAT generation and identify the missing name; do not fabricate a name or code. |
| SourceSystemOwner or SourceSystemId column is absent or present with an empty value | Continue without adding or removing columns solely for this policy; preserve empty positional values and do not ask for source keys. |
| SourceSystemOwner or SourceSystemId has a nonblank supplied or generated value | Reject before handoff or preview; identify the prohibited field and require supported business identity, never replacement source keys. Do not silently overwrite supplied input or copy existing Fusion source keys into the DAT. |
| Parent linkage uses a source-key-qualified reference or cannot be expressed through the supported business-key or validated-identifier contract | Stop with the appropriate input-validation or catalog-mismatch diagnostic; never invent source keys or substitute another execution route. |
| Final DAT integrity verification fails | Stop before preview or upload; report each code-to-name mismatch and each populated source-system field. |
| A describe response is unavailable or incomplete | Stop REST metadata mapping; identify the resource and each missing attribute, data type, requiredness rule, validation, accepted value, format, length, reference or LOV dependency, or finder contract. Do not infer missing metadata. |
| A required finder input is missing | Stop the read-only lookup and identify the missing LegislativeDataGroupId, UserTableName search text, UserTableId, context, or metadata-derived finder expression. |
| A row-flex attribute has lov metadata but its lovResourcePath filter is absent or cannot produce one finder expression | Stop value resolution; identify the flex field and context and do not invent a finder expression. |
| A REST lookup returns zero or multiple exact matches | Stop mapping; report the resource, finder, supplied identity, and match count without selecting a value automatically. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required HDL field, row model, date, flex-context contract, operation, or formula contract is invalid | Correct the source and revalidate. |
| approval_blocker | The Data Loader route, immutable preview, or exact approval is missing or stale | Prepare the required Data Loader preview and obtain approval before the load. |
| process_failed | The Data Loader process ends with errors | Preserve available process diagnostics and correct the source before a separately approved retry. |
| process_timeout | The Data Loader process remains nonterminal after its wait window | Retain the process identity and check its status; do not resubmit. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| HDL preview | Keep operation, target environment, exact identity/LDG, source and destructive scope bound to the owning core.data-loader preview; follow its user-facing report format and approval gate. MERGE uses the intended row model; DELETE discloses confirmed affected scope before approval. |
| Data Loader failure | Failure class, business stage, safe status summary, and one safe next action. |
| Timeout | Task code, process identity, last status, elapsed wait, and next-check guidance. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Direct Fusion API or manual UI route is proposed for setup-data loading | Do not create a substitute payload or load data through that route. |
| Preview or approval is missing, changed, or stale | Do not upload or initiate the HDL archive. |
| Upload or initiation result is uncertain | Do not repeat the operation automatically. |
| Process failure or timeout | Do not treat it as success or submit a replacement load without reconciliation and new approval. |
| Predefined resolves to Y | Do not prepare, upload, initiate, or otherwise perform any action for that user-defined table. |
| A MERGE UserTableCode is not identical to its corresponding supplied name | Do not hand off, package, preview, or upload the DAT file until UserTableCode is normalized to the exact name. |
| SourceSystemOwner or SourceSystemId is populated | Do not hand off, package, preview, or upload the DAT file until every included source-key value is empty; omitted columns are permitted and must not cause a blocker or prompt. |
| Describe metadata required for mapping is unresolved | Do not claim that the REST attribute inventory, validation contract, or finder inventory is complete. |
| Flex LOV finder cannot be derived from that attribute's describe metadata | Do not call the flex value-set endpoint with an invented, copied, or guessed finder expression. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| UDT.EXECUTION_GATE | decision | 8 | execution_gate | ready->UDT.READY;blocked->UDT.RETURN_ISSUES | UDT.RESOLVE_REFERENCES | stop | Confirm operation-specific identity, capability and design checks are complete; core.data-loader owns the retained preview and separate approval before a Fusion load. |
| UDT.READY | terminal | 9 | terminal | none | UDT.EXECUTION_GATE | continue | The HDL UserDefinedTable source is ready for its owning Core Data Loader workflow. |
| UDT.RETURN_ISSUES | terminal | 10 | terminal | none | none | continue | Release eligibility, input, dependency, design, routing, approval, or processing readiness is blocked. |

## Sources

- Developer-provided Resolve code from name and Strict Instructions for UserTableCode and source-system fields in the current request.
- Developer-provided primary REST endpoints, describe endpoints, finder variants, response mappings, contextual-flex describe flow, and flex value-set LOV contract in the current request.

## Live Metadata Source

- Authenticated read-only UserDefinedTable Data Loader object detail, current UCM template, all four childBusinessObjects components and their attributes in HCM_FSCR_BRONZE_2701B on 2026-10-16 (release 11.13.27.01.0): all components report SupportedActionsCode MERGE_DELETE. See Live DELETE Metadata Evidence in ora_reference_lookups.md for per-component keys, date-effectivity and limits. No mutation was used to test deletion.
