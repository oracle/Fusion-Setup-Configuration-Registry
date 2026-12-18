# Project Foundation DFF Reference Lookups

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJF_DFF.LOOKUPS | step | 20 | reference_lookup | passed->PJF_DFF.DEPENDENCIES;failed->PJF_DFF.RETURN_ISSUES | PJF_DFF.INPUT | stop | Every selected definition design; obtain verified parent Name/Delimiter from the current baseline. For an already completed bound template whose helper alone reports unknown status, apply find_pjf_dff_template_result; never treat confirmed failure/timeout as unknown or create another export to reconcile it |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_pjf_dff_template_result | Selected task-template helper reports unknown status/exit 3 after its bound process completed; never confirmed failure or polling timeout | Original completed-process receipt with ProcessCompletedFlag true, positive ProcessId, exact task/target/profile/template mode and downloaded archive/hash | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVTemplateExports/{TaskCode}/child/SetupTaskCSVTemplateExportProcess/{ProcessId}/child/SetupTaskCSVTemplateExportProcessResult/{ProcessId} through core.fusion-api.rest-api-client's documented public CLI; apply Template export result reconciliation below | ProcessId and StatusCode from one result item, original request/receipt and immutable template provenance | Canonically equal original process and exact COMPLETED status; validate same bound archive with its normal contract | Separate reconciliation receipt; original helper unknown/exit diagnostic retained | Missing/conflicting binding, failed or malformed read, non-COMPLETED status or invalid archive holds original acquisition; no new export, collection fallback or override |
| find_pjf_dff_registration | Before selecting storage or changing a supported definition | ApplicationId 10037 and exact selected registered code | Retained versioned Project Foundation registration evidence plus fresh exact-task export through the shared export owner; optional qualified common metadata reader when available | Application-qualified parent, master table and SEGMENT usages, character type/capacity, product protection and source release/hash; exported current assignments and stated exclusions | Exactly one application-qualified registration | Registered storage and protection facts | Stop for missing/conflicting registration; limited current coverage is disclosed under the controlled test contract, never presented as absence |
| find_pjf_dff_current_configuration | Before deriving defaults or maintaining contexts/segments/labels | Exact task, environment, application, parent and ordinary context if applicable | Fresh completed unfiltered exact-task populated export through shared.setup-export.task-level-export; inspect the immutable native ZIP against its hash-bound same-target/release blank template using the exported-state inspection rules below | All exported parent, context, global-segment, context-segment and label business fields, including EnabledFlag, ColumnName, SegmentLabelCode and BIObjectName; all native links, member row counts and task/environment/process/hash provenance. Excluded/protected definitions and registration completeness require separate evidence | Exact parent-qualified identities; validate complete returned export and native links; retain exclusions | Exported current values, labels and assignments; combine registration evidence for a conservative candidate and disclose incomplete coverage | Block failed/ambiguous reads and known conflicts; otherwise disclose coverage limits in the controlled preview |
| find_pjf_dff_value_set | Each supplied ValueSetCode | Exact supplied ValueSetCode | /fscmRestApi/resources/11.13.18.05/valueSets through core.fusion-api.apps-common.value-sets | items[].ValueSetCode, ValidationType, ValueDataType, ValueSubtype, MaximumLength, MinimumValue, MaximumValue, SecurityEnabledFlag, UppercaseOnlyFlag and ZeroFillFlag; retain Precision, Scale and IndependentValueSetCode when returned, requiring additional metadata only for a separately qualified profile; items[].links and collection count, offset, limit, hasMore and links | Exhaust the finder result, then require one exact ValueSetCode and compatible verified metadata; never infer from code words alone | Verified value-set identity and compatibility | Distinguish zero matches, multiple matches, incompatible result and request failure; no automatic creation |
| find_pjf_dff_independent_values | Referenced existing INDEPENDENT set or independent constant/list design | Exact returned value-set resource/child link and selected target business date | Returned values child href GET through core.fusion-api.apps-common.value-sets and its existing REST client; obtain that href from the matched root item or its returned self/canonical resource | items[].Value, EnabledFlag, StartDateActive, EndDateActive; actual root/child identity, count, offset, limit, hasMore and links for every page | Match the exact owning value set and exhaust paging. For a constant require exactly one enabled matching Value active on the explicit target date; do not infer a resource key from a code or internal numeric field | Full actual values array, final paging status, date and target/request provenance for offline checks | Failed/missing/incomplete pages or fields, duplicate constant matches and inactive constants block the dependent branch; no value mutation |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Required ancestor business values | Read exact current translated Name and Delimiter from the selected parent in find_pjf_dff_current_configuration. Retain language, target/task/release/process/time/hash provenance; missing or conflicting values hold preparation. Carry them unchanged into the parent ancestor even for child-only work; do not ask the user to invent them |
| Reader coverage | Do not invent a REST path or use a browser fallback. A complete reader is optional for the controlled nonproduction route; combine actual registration and export evidence and disclose what was not observed. Failed reads do not become empty results. |
| Controlled discovery | Use the evidence and registration sections below, with ora_defaulting_rules.md for allocation. Source seeds alone and export omissions do not prove free storage. Keep completeness flags false where coverage is partial; exact nonproduction execution approval must cover those limitations. |
| Current native export | Use the shared task export route with exact task and project exports destination. Template is the default; populated export requires explicit scope authorization. A header-only or excluded row cannot prove current absence. |

## Exported-state inspection

Use the shared export owner's completed process, exact task/target binding and
immutable source ZIP. Read the ZIP in place with the calling workflow's read-only
archive, CSV and XML tools. Reject unsafe paths, links, encrypted or duplicate
members, unbounded expansion, and XML DTDs or entities. Require the native
metadata and every declared member with matching headers. Join one exact
ApplicationId/DescriptiveFlexfieldCode parent using the child prefixes in
[native field mapping](ora_input_validation.md#keys-and-controlled-field-mapping). Ordinary segments
also require their parent-qualified context. Report duplicate keys, unresolved
links and malformed members as errors. Include disabled rows and preserve all
exported business fields in comparisons. Return row counts and branch-keyed
assignments with source provenance. Return these observations to the calling
workflow or use its ordinary evidence persistence. The optional offline
inspector applies the same checks and returns the observations to the caller.

This reader proves exported state only. Missing/excluded/protected rows cannot
prove absence or free storage. Registration facts and known assignment/protection checks remain
required before proposing storage or preparing an import; full current coverage
is not asserted by the controlled exception. A fresh independent
post-import export can compare requested and preserved exported state; it does
not replace deployment or transaction verification.

## Value-set response contract

Delegate GET to core.fusion-api.apps-common.value-sets. Use its client to encode
`finder=ValueSetCodeFinder;ValueSetCode=<supplied code>` with the supported
compatibility fields above. Do not request ValueSetId or use onlyData=true
when resource links are needed. Missing ValueSetId is not an incomplete
response for this task. If it is returned, retain it as incidental metadata;
it is neither the native package key nor an opaque REST resource key.

The owning acquisition workflow must collect every page before producing
value_sets for the local validator. Check actual items, count, offset, limit,
hasMore and links on each successful response; require contiguous forward
progress from offset zero, count matching the returned items, and an explicit
terminal hasMore=false. Do not use totalResults (an estimate) or a first-page
match as proof of completion. Follow returned next links through the owning
client, retaining the finder and target binding. A missing page, inconsistent
paging, request failure or missing completeness metadata blocks acquisition.
Require exactly one case-sensitive ValueSetCode match across all pages; do not
trim, case-fold or pick the first match. Zero exact matches, multiple exact
matches, incompatible metadata and failed/incomplete acquisition are distinct
failures. Preserve actual request/target/time and response evidence privately
through the owning workflow. Do not convert an unavailable lookup into a
missing value set or remove required compatibility fields to make it pass.

ValueSetCode is the business identity for root lookup, the native package and
the local definition index. Character FORMAT/INDEPENDENT compatibility needs
ValidationType, ValueDataType, ValueSubtype, MaximumLength, MinimumValue,
MaximumValue, SecurityEnabledFlag, UppercaseOnlyFlag and ZeroFillFlag. An
explicit null bound means unbounded; an absent bound is unknown. Precision and
Scale apply to numeric designs outside this profile, not a missing-ID fallback.
A nonblank IndependentValueSetCode indicates an unsupported dependency here.
Fusion represents independent validation as INDEP. The task validator maps only
that exact token to its logical INDEPENDENT profile on a copy; retain the original
response unchanged. Unknown validation tokens remain unsupported.
ValueDataType, ValueSubtype and ValidationType describe the actual definition;
MaximumLength describes maximum characters. Compare these with verified DFF
storage type/capacity and display/default requirements. A null length is not
unlimited capacity. Verify target enum meanings rather than importing codes
from the separate pipe format. ProtectedFlag on a value set does not establish
DFF segment protection. Dependent, table-validated or other advanced sets need
their owner-provided dependency/validation contract; a successful root GET alone
does not verify their allowed values. Do not create or modify a value set here.

Sources checked 6 November 2026: Oracle's [current Applications Common entry
point](https://docs.oracle.com/en/cloud/saas/applications-common/index.html)
resolves to 26D; the corresponding 27A topic was unavailable. The [26D root GET
contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html)
documents ValueSetCodeFinder and lists ValueSetId in the response schema, but
this task does not require that numeric property. Reconcile supported target
fields without requesting an unsupported numeric ID. The [26D child GET
contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-valuesets_id-child-values-get.html)
warns that the resource key may be a hash and clients must not generate it.
Reconcile target/release metadata without weakening compatibility checks.

## Template export result reconciliation

Use find_pjf_dff_template_result only for an already selected, completed template
process whose helper reports unknown status. Preserve its original output/exit
code. Confirmed failures, incomplete processes and polling timeouts retain the
export owner's same-process hold/resume contract.

1. Bind the original request/receipt to this exact task, target/profile, positive
   ProcessId, template mode, ProcessCompletedFlag true and downloaded ZIP/hash.
   Missing or conflicting binding blocks; filenames and process names do not
   establish identity.
2. Through the existing public REST client perform only the declared GET with
   REST-Framework-Version 9 and Accept application/json, same selected profile,
   safely encoded original task and ProcessId. Do not call framework Python
   internals, read a collection or start a replacement export.
3. Require HTTP success and one JSON object with canonically matching ProcessId
   and exact StatusCode COMPLETED. Missing TaskCode in that result is not itself
   an error when the original request binds it; embedded ASM ProcessId is not
   the external identity. Nonterminal/error/warning or malformed results remain
   held with the same process and exact next action.
4. Validate the same immutable template's metadata, task/target/release/mode,
   headers, member shape and hash through the existing archive contract.
   Metadata alone or matching a populated export's headers is not completion.
5. Keep original diagnostics and a separate reconciled receipt. Persist through
   the public owner under a new canonical project/{project_id}/exports/export-diagnostics/{run_id}/
   path, rejecting traversal, symlink escapes and overwrite conflicts before
   writing; redact secrets. Successful reconciliation resumes normal preparation
   only, never import/deployment approval or configured-state verification.

## Offline reader failure behavior

The task-owned inspector returns a nonzero status for a wrong hash, task or
environment, noncompleted metadata, missing release, unexpected/missing member,
unsafe path, encrypted/symlink member, duplicate basename/header/key, malformed
row, or unresolved exported parent/context linkage. It never modifies the input.
The output must be a new file; a failed inspection does not produce a successful
configuration artifact. These checks validate exported evidence and do not
certify native writes or unexported registration/protection facts.

## Independent value acquisition

For a selected INDEPENDENT character definition, use the matched item's
returned links entry with rel=child and name=values. If only a self/canonical
link is returned, GET that returned href through the owner and use its returned
values child href. Do not append a guessed child path, substitute ValueSetId or
ValueId, decode a hash, or derive any identifier from a code/name. Bind every
child response and continuation to that exact returned resource and approved
Fusion target; reject a conflicting target/owner or ambiguous child links.
If a supported child link cannot be acquired, block only the dependent values
operation. A FORMAT text field needs no child acquisition or numeric ID.

Apply the same complete-page checks as the root lookup. Collect Value,
EnabledFlag, StartDateActive and EndDateActive for every character value,
including disabled/inactive values. Value is the exact business identity within
this owning independent set; neither ValueId nor ValueSetId is needed for this
read-only membership check. Null date bounds are valid; missing fields, invalid
flags/dates, duplicate Value identities or incomplete pages block acquisition.
For a constant require one exact enabled Value active on the explicitly
evidenced target date. Materialize the completed values array and
values_has_more=false for scripts/validate_design.py only after acquisition
succeeds. These local fields cannot authenticate resource ownership or paging.
No child create/update/delete operation is selected. TABLE/DEPENDENT and
secured/bounded sets remain outside the current execution profile.

## Registration and current-state evidence


| Source | Required observation | Limit |
|---|---|---|
| Versioned registration | Exact application/code, master table, SEGMENT column usages, character type/capacity and product protection facts, with release/hash provenance | Source registration does not prove every current assignment or runtime customization |
| Fresh exact-task export | Exact selected parent, all exported global/discriminator/ordinary-context assignments, including disabled rows, business properties and immutable receipt/hash | Eligible deployed/sandboxed unprotected parents only; protected contexts and seeded labels are suppressed |
| Common value-set read | One exact existing compatible FORMAT or INDEPENDENT character definition and actual maximum length compatible with the selected storage and intended field | A name such as 15 Characters does not establish length or compatibility |
| Deployment status | Actual returned job/status/errors for the selected exact application/code API operation | Does not enumerate or resolve the separate FSM import-triggered affected set; targeting provenance requires current PJF request confirmation; PJO approval is not PJF approval or a live receipt |

A failed, ambiguous or incomplete acquisition is not an empty configuration.
Missing registration identity, unknown type/capacity, known protection or an
observed conflicting assignment blocks the dependent package. No fictional
REST collection, SOAP transport, SQL reader or browser fallback is selected.
Use the exact storage column from the accepted requirements when requesting
registration evidence. If the preparation or blocker names a different column,
reconcile it against the request before continuing. A column in the exported
data without the selected release's registration is current-state evidence only.

## Source-qualified module registration profile

This task retains its exact task identity and the source-qualified application/
code pairs below. Resolve actual selected-release registration, protection,
character/context storage and current assignments before preparing a change.
Do not borrow column capacities, exceptions, free slots or approvals from another
module. This allowlist is bounded source qualification, not proof of a complete
environment inventory. Additional returned codes need their own registration
qualification before this adapter is extended. Preserve unsupported branches.

| ApplicationId / DFF | Storage and availability authority |
|---|---|
| 10037 / PJF_PROJECTS_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_PROJECT_CLASS_CODE_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_TASK_STRUCTURE_DFF | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_RBS_HEADERS_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_CLASS_CATEGORIES_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_CLASS_CODES_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_COMP_DETAILS_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_COMP_RULE_SET_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_EVENT_TYPES_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_EXP_CATEGORIES_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_EXP_TYPES_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_EXP_TYP_CLASS_LNKG_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_IND_COST_CODE_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |
| 10037 / PJF_NONLAB_RES_DESC_FLEX | Selected versioned registration plus fresh exact-task baseline |

## Discovery boundaries

Use ora_defaulting_rules.md for candidate allocation. Known conflicts, failed
reads and incompatible references block the dependent operation. Mark partial
coverage explicitly; a complete reader is optional for a specifically approved
nonproduction test. Hidden keys can be matched by native upsert, so product
validation is not a create-only guarantee. Follow ora_design_enforcement.md and ora_error_handling.md for risk,
independent readback and deployment boundaries. Normal FSM import, including
production, requires verified applicable current-state/protection and full
accommodated affected-scope evidence plus owning approval. If a supported owner
cannot provide necessary evidence, report the exact gap for that import without
inventing a reader or blocking unrelated preparation/status/API operations.

For standalone API deployment, carry forward the common exact application/code
targeting contract for the Project Foundation application/code confirmed in the current request. Record
api_target_scope_source=current_request_confirmation. No new storage allocation, value-set
acquisition, FSM package or complete system-impact inventory is required when
deploying independently verified configured state. Reconcile prior uncertain
operations; use the owning client for privilege checks, exact action approval
and actual target/job/status evidence. This contract does not prove an earlier
FSM import's affected set or transaction persistence.
