# Reporting RBS Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Intent and state | Exact absent create, complete identical no-op, read-only result, or explicit existing header-description update |
| 2 | Scoped original input | Use the original-source helper and current schema; never hand-build a substitute submission after the final immutable archive is prepared |
| 3 | Runtime ownership | Data Loader owns prepared source validation, Task Hook preview, approval and execution |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create identity | Blocker | inspect_reporting_rbs_state | Same name has a differing graph, another type, duplicate identities or incomplete state | Report conflict, never turn create into update | No |
| Exact existing graph | No change | inspect_reporting_rbs_state | None when all requested/default values and generated base translations agree | ALREADY_CONFIGURED; no source or load | No |
| Read | Read only | inspect_reporting_rbs_state | Target is missing or ambiguous | Return verified current graph, not a create or default-normalization | No |
| Description update | Blocker | inspect_reporting_rbs_state | Target missing/ambiguous/nonreporting, changed field other than Description, or header source-language translation state ambiguous | Preserve full current state and clarify | No |
| Job Set update | Blocker | inspect_reporting_rbs_state | Target missing/ambiguous/nonreporting, not exactly one WORKING version 1, ambiguous/custom header or version translations, or unresolved set | Preserve full current state and clarify; no automatic follow-on import | No |
| Create graph | Blocker | resolve_reporting_resource_references | Explicit version data row, more than one root, missing XML parent root, missing/conflicting outline parent, repeated resource dimension, duplicate identity/alias, unsupported child, formats or unrelated rows | Use native header version initialization and one matching root row before final archive validation | Yes |
| Job child | Blocker | resolve_reporting_resource_references | Missing JobSetName, Job in a different set, unresolved references or missing business-only Stage 2 intent | Resolve before original input; Stage 1 remains pending until separately gated Stage 2 readback | No |
| Root-only | Allowed | | Zero requested children | One explicit root, LeafNodeFlag Y, no invented category/class | Yes |
| Global header | Blocker | | New project-unit, organization or project assignment supplied | Use the separately reviewed owning setup workflow | No |
| Package | Blocker | inspect_reporting_rbs_state | Changed ASM, native headers, member set, target, source reference or unsafe project paths | Reprepare before a fresh validation/approval | Yes |
| Unsupported changes | Blocker | | Other updates, clear, rename, delete, rule, freeze, assignment, allocation, custom values or user translations | Explain scope; no browser/API replacement | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_reporting_rbs_state | State, package and preservation | Complete baseline, schema, selected header and source-language translations | ora_reference_lookups.md |
| resolve_reporting_resource_references | Requested children | Exact typed business identity and independently resolved references | ora_reference_lookups.md |

## Native Create Mapping

| Member or field | Required mapping |
|---|---|
| ORA_PJF_RBS_HEADER.csv | One new row; exact business text/dates, REPORTING, central N and documented N usage flags; unrelated fields empty |
| ORA_PJF_RBS_VERSION.csv | Header only. Native header insert creates one version 1 WORKING with Name, Description and dates copied, start before end; reporting current flag remains empty. Verify the generated version independently |
| ORA_PJF_RBS_ELEMENT.csv root | Include one parent RbsHeaderName/version 1 row, type -1, alias Name, level 1; leaf N with children or Y without. Service key resolution matches the header-created root; require exactly one root on readback |
| Category child | Type 5, exact ExpenditureCategoryName; optional explicit class pair or both class fields empty; alias default exact category |
| Resource Class child | Type 13, independently resolved ResourceClassId, ResourceClassCode empty; default canonical class display alias |
| Person child | Type 3 uses independently resolved current primary EmailAddress; native validation checks global uniqueness. WorkEmail and old identity-only evidence cannot authorize input |
| Organization child | Type 10, independently resolved Name5 and ClassificationCode1 pair; never substitute header project-unit identity |
| Job child | Type 9, independently resolved JobCode and SetCode matching requested Job Set; these do not supply the version Job Set. Stage 1 is pending until the separately gated version update completes |
| Nonlabor child | Type 12, independently resolved NlrName; reporting must not inherit planning-only equipment restrictions |
| Expenditure type child | Type 6, independently resolved ExpenditureTypeName |
| Child order | Positive sibling OrderNumber and full dotted OutlineNumber in requested order. Nested children inherit all ancestor resource identity columns; derive RbsLevel and LeafNodeFlag. Require exact supplied outlines and parent relationships on independent readback |
| Formats and translations | Native headers only on create; independently verify generated base translation rows |
| All members | Exact current ordered CSV headers, UTF-8 quoting and YYYY/MM/DD date cells; no invented columns, reference answers or unrelated records |
| ASM_SETUP_CSV_METADATA.xml | Preserve exact current template bytes; task and REPORTING scope must match; batch order does not imply atomicity |

Request `resources` entries use `{type: category, ExpenditureCategoryName, ResourceClassCode?, Alias?}`, `{type: resource_class, ResourceClassCode, Alias?}`, `{type: person|organization|nonlabor|expenditure_type, Name, Alias?}`, or `{type: job, Name, SetName?, Alias?}`. Question marks denote optional fields. The helper requires separate original resolver evidence for each person or job; a manually observed counterpart is not that evidence. A Job create also requires JobSetName and a separate business-only follow-up intent before final archive validation.

## Native Description Update Mapping

| Member or field | Required mapping |
|---|---|
| Header | Copy the exact selected existing row and change only Description |
| Header translation | Copy consistent source-language header translation rows and change only Description; preserve their language, source language, name and parent key |
| Version, element, format and version translation | Header-only members; no new version, root, child, format or version-description change |
| Readback | Verify header/source-language descriptions changed as intended; compare every other exported field and every other graph exactly |

Oracle 26D CSV guidance permits new/modified records and header-only omitted members; task-specific preservation must still be verified by independent readback. No success claim follows from a prepared candidate.

## Controlled Native Job Set Update Candidate

Request exactly `{operation: update_job_set, TargetEnvironment, Name, JobSetName}` and one matching original `job_set` resolver evidence file. Require exactly one existing REPORTING header and one WORKING version 1 with no other versions; reject missing, duplicate, nonworking or custom/ambiguous header and version translations. If its SetCode already matches the independently resolved SetCode, return ALREADY_CONFIGURED without a load. Otherwise copy the existing header and version rows exactly and change only version SetCode; element, format and both translation members contain native headers only. Preserve ASM bytes. An explicit same-day start/end pair remains unchanged in the candidate and must match exactly in independent readback; never extend or reorder dates.

For positive bulk use `{operation: bulk, TargetEnvironment, requests: [...]}` with individual create, update or update_job_set requests bound to the same target and unique Names. An update may request Description and/or JobSetName, copying the exact header and version while changing only requested fields and preserving translations as prescribed for each field. Validate every request against one completed current baseline before generating a ZIP. For staged creates `--followup-request-output` writes the business-only update_job_set intent, or bulk of intents, before final archive validation. `PREPARED_CREATE_PENDING_JOB_SET` and `PREPARED_BULK_PENDING_JOB_SET` are pending preparation statuses, not completion. After Stage 1 terminal success, independently export and verify one working version 1, root, requested children and all protected rows; then use that actual saved version for fresh Stage 2 preparation, separate Loader validation, preview and contextual approval. Require Stage 2 terminal success, independent complete native export and UI readback before full completion. No automatic second submission or retry is authorized.

An optional top-level `followup_updates` array contains business-only `update` or `update_job_set` intents for distinct Names already present in the first-stage requests and the same target. Only Description and/or JobSetName changes are allowed; a staged create's follow-up set must match its original JobSetName. The helper emits the combined business-only follow-up through `--followup-request-output` before final archive validation. Follow-up requests use fresh saved-state evidence and a separately gated Loader workflow; dates and unrequested state remain unchanged.

FPH source reviewed native implementation lines 1385–1408 resolves version SetCode to JobSetId; the native version keys are parent header Name and VersionNumber. This supports preparation of a candidate, not proof of target update, date handling or root preservation. Pass it through the normal core.data-loader validation, preview and contextual approval gates; report accepted initiation separately. Terminal success and an independent complete export must show only SetCode changed and all other header, version, translation, graph and protected rows unchanged before business success. Do not automatically retry or issue a second import.

## Preview Gate

| Condition | Required behavior |
|---|---|
| Prepared create/update | Original helper output is a task-owned input, not permission or completion; current validated 26.10 workflow must validate it |
| Validate-only or read/no-op | Return findings/current state without an approval question, upload or initiation |
| Before import | Normal source validation before ordered Task Hook results; bind pending preview to exact current process, target, data and Run Book |
| After approval | Approve only that live preview; no reread/rebuild/substitute or second submission command |
| Completion | Return initiation immediately; separately requested terminal status/errors and independent complete export establish saved outcome and preservation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RRBS.DESIGN | decision | 60 | design_enforcement | create->RRBS.PREVIEW;update->RRBS.PREVIEW;identical->RRBS.NO_CHANGE;read->RRBS.READ_RESULT;unsupported->RRBS.REFUSED;issues->RRBS.ISSUES | RRBS.DEPENDENCIES | stop | Enforce exact supported operation, original input mapping and preservation |
