# Costing Descriptive Flexfield Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_costing_flexfield_baseline | Every current-state inspection, difference plan and independent configuration comparison | Exact target and business flexfield name/code or application-qualified identity; applicable ContextCode/SegmentCode/SegmentLabelCode/ValidatorCode | Fresh completed PJC_MANAGE_PROJECT_COSTING_DESCRIPTIVE_FLEXFIELDS data export through shared.setup-export.task-level-export; inspect FND_APP_DESCRIPTIVE_FLEXFIELD.csv and every applicable native child member | All parent and child keys plus every requested/preserved business field; retain task/target/process/package integrity evidence | Complete the native task export. Match one exact business name/code when native keys are omitted, reconcile any applicable task-owned profile, then retain its returned application/code pair and join parent-qualified exact keys. Explicitly supplied keys must agree. Compare child keys in their own branch. Repeated 10036 or PJC-prefixed codes alone do not prove registration, protection, or full eligible scope | Exported exact parent identity, eligible current parent/child baseline, requested differences and independent readback comparison; registration/storage eligibility and complete deployment inventory remain separate requirements | A missing exported row is not_exported, never absence. If the exact requested application/code is independently supplied or resolved by the task-owned registration profile, retain that identity for REST qualification without claiming an exported baseline; otherwise block ambiguous/missing identity. Failed/incomplete export or conflicting keyed rows block; missing baseline eligibility still blocks dependent preparation |
| find_costing_flexfield_template_result | A selected task-template helper reports unknown status with exit 3 after its bound process completed; not a confirmed error or polling timeout | Original completed-process receipt, positive ProcessId, exact task, selected environment/profile, template mode and downloaded archive/hash | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVTemplateExports/{TaskCode}/child/SetupTaskCSVTemplateExportProcess/{ProcessId}/child/SetupTaskCSVTemplateExportProcessResult/{ProcessId} through the existing public REST client; apply Template Export Result Reconciliation below | ProcessId and StatusCode from the result item; original ProcessCompletedFlag and task/target/mode binding | Require one result object, the original process identity and exact COMPLETED status; validate the original immutable template under its normal archive contract | Separate reconciled template receipt and qualification result; retain the helper unknown/exit 3 diagnostic unchanged | Missing or mismatched identity, non-COMPLETED status, malformed/failed read or invalid archive holds acquisition; no collection fallback, new export, metadata-only success or validation override |
| find_costing_flexfield_assignments | Before suggesting or validating a newly allocated column; also when explicit definition qualification is requested | Requested DFF code or business name, resolved exact ApplicationId/code, selected environment/release, fresh native task baseline and scoped coverage evidence | PJC Definition Read Procedure below through the existing core.fusion-api.rest-api-client workflow; exact parent query and actual owner-linked globalSegments, contexts, contextSegment, segmentLabels and each context segments link | Parent and context ProtectedFlag where exposed; complete application/code/context/segment keys, ColumnName, EnabledFlag, RequiredFlag, ReadOnlyFlag, ValueSetCode, requested/preserved business fields, paging and source hashes | Resolve exactly one application/code owner; exhaust unfiltered owner/context collections and preserve branch keys. Reconcile shared fields with the native baseline; account for documented export omissions without dropping REST-only assignments. Apply Assignment Coverage below | All observed assignments by branch, protection applicability/evidence, conflicts, complete-page and coverage findings; configuration_submitted=false | Failed/incomplete/ambiguous reads, missing required links, conflicting keyed values or unresolved exclusions block allocation. No match is not a free column; do not use a different environment, standalone guessed child endpoint or UI answer |
| find_costing_flexfield_value_set | A proposed global/context-sensitive segment needs an existing value set | Exact code or business purpose, requested type/length/restrictions and selected environment | GET /fscmRestApi/resources/11.13.18.05/valueSets through core.fusion-api.apps-common.value-sets and its documented REST client | ValueSetCode, ValidationType, ValueDataType, ValueSubtype, MaximumLength, MinimumValue, MaximumValue, SecurityEnabledFlag, UppercaseOnlyFlag, ZeroFillFlag, IndependentValueSetCode when applicable, ProtectedFlag and returned paging/links | Follow Value-set Resolution below; candidates are not a unique resolved reference. Require one exact compatible code and complete relevant paging | Verified exact ValueSetCode, compatibility results, business-input-to-reference match and target-bound provenance; native CSV receives the code, not a copied numeric ID | Distinguish absent, ambiguous, incompatible, failed and incomplete results; hold the dependent preparation; never create or silently substitute a reference |
| find_costing_flexfield_reporting_registration | BIEnabledFlag Y or equalization is requested | Exact selected ApplicationId and DescriptiveFlexfieldCode, current target and release | Existing exact-owner parent GET under PJC Definition Read Procedure; no new endpoint | ApplicationId, DescriptiveFlexfieldCode, BIEnabledFlag, actual links and response provenance | Require one exact owner and explicit parent BIEnabledFlag. Y satisfies registration enablement only; N means currently not BI-enabled, not permanently unsupported; missing/conflicting values remain unknown | Reporting registration gate and provenance, separate label/equalization and analytics findings | No match, ambiguity or failed read holds reporting. Parent N holds dependent enablement pending the registration owner; no guessed PATCH, alternate owner or value copied from another DFF |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_costing_flexfield_registration | A new segment requires storage or a requested change depends on registration facts | Exact selected ApplicationId and DescriptiveFlexfieldCode; the Task-owned Registration Profile below; fresh completed exact-task baseline; completed find_costing_flexfield_assignments evidence; target release and current coverage | Match the exact parent to one profile. Reconcile target identity, storage type/capacity, known protection and every applicable exported global/context assignment; registration is not a live availability reader | Registered table, SEGMENT/CONTEXT usages, capacity, current assignments, conflicting columns and separate registration_verified, assignment_coverage_complete and available_columns_verified results | Missing/ambiguous identity, conflicting target metadata, unknown required capacity or protection coverage holds the dependent preparation. No profile for another PJC parent is inferred from this example |

## PJC Definition Read Procedure

This task owns the PJC reference lookup and its match/coverage decision. The
existing `core.fusion-api.rest-api-client` owns authentication, transport,
origin/redirect checks, GET retry and response persistence. No new common
workflow, internal Python call or transport implementation is required.

1. Bind the active project, task, selected OAuth environment/profile, exact
   application/code identity and release context. Read the public REST client's
   workflow before invoking its CLI. Missing identity, configuration or resource
   access holds the dependent lookup; do not substitute another environment.
2. Through that public CLI, GET
   `/fscmRestApi/resources/11.13.18.05/descriptiveFlexfields/describe` with
   `REST-Framework-Version: 9` and `Accept: application/json`. Inspect actual
   capabilities before selecting the exact parent query and expected children.
   A failed probe is not permission to guess another resource.
3. GET the `descriptiveFlexfields` collection with the resolved exact
   `ApplicationId` and `DescriptiveFlexfieldCode` using the client's repeated
   `--query` arguments. With the selected Framework 9, use one q expression
   joined by and, for example `q=ApplicationId='10036' and
   DescriptiveFlexfieldCode='PJC_ALLOC_RULES_DESC_FLEX'`, substituting only the
   resolved owner. Quote business codes and double embedded literal quotes.
   A semicolon is not the compound q conjunction; metadata-declared finder
   syntax is a separate contract. Require exactly one owner after complete
   paging; retain its actual returned links.
4. Read Framework 9 item links from `@context.links`; accept legacy item
   `links` only when present. Collection paging links remain collection-level.
   If both item envelopes supply divergent hrefs for the same relation/name,
   hold the read. Preserve advertised href bytes, including encoded composite
   keys; never decode/re-encode an opaque key to repair a failed request.
   Follow that owner's advertised `globalSegments`, `contexts`, `contextSegment`
   and applicable `segmentLabels` links, then each ordinary context's actual
   `segments` link. Before requesting a link, require HTTPS, the selected
   origin/effective port and the exact expected owner/child path; reject userinfo,
   fragments, traversal or ownership changes. Do not invent opaque keys or a
   standalone segment endpoint. Do not filter out protection or disabled rows.
5. Delegate page acquisition to the public client. Retain every returned page,
   keys, count, offset and `hasMore`; continue through validated same-collection
   next links or the advertised offset contract. A failed page, missing required
   link, conflicting/repeated key, inconsistent paging or zero progress holds
   completion. Keep global, discriminator and ordinary-context branches distinct.
6. Before passing any output path to the CLI, the task caller must resolve the
   approved project root, export directory and destination canonically. Require
   the destination beneath that project's `exports/dff-metadata/{run_id}/`;
   reject traversal, symlink escapes and existing destination conflicts. Use
   unique filenames and recheck immediately before each write. The REST client
   does not itself guarantee project containment or prevent overwrites. Persist
   responses only after this preflight. Retain hashes and compare all shared
   assignments with the fresh native FSM
   baseline. Record missing protection as `not_exposed`, not N. Return observed
   definitions and the separate Assignment Coverage findings below; successful
   GETs and complete returned pages do not certify hidden-row absence.

This read procedure creates no segments and enters no transaction values.
Configuration import and deployment retain their existing owner workflows and
all task-local validation, impact, preview and approval guards.

## Expanded Definition Read

For accessor relationships actually exposed by the current describe response,
this procedure also selects the public framework expand query. For the declared
contexts/segments hierarchy, GET the exact-owner collection with the same q
and `expand=contexts.segments`, or its actual advertised contexts collection
with `expand=segments`. Use the existing public REST client and Framework 9;
retain all normal owner/origin/path checks. Do not combine fields with expand.
This is the same read-only metadata route, not an alternate importer or a
license to guess a child accessor or normalize a failed item key. Preserve a
failed child-link diagnostic separately when selecting this documented read.

Check paging independently on the root, embedded contexts and every embedded
segments collection. Root hasMore false does not establish child completeness.
Require actual counts, exact parent/context/segment keys and no duplicate or
conflicting rows; exhaust validated returned next links or the supported
collection paging contract. If an embedded collection is absent, incomplete or
has inaccessible continuation, hold dependent allocation. Compare the resulting
exact-keyed assignments with the fresh native baseline. No skipped context or
empty-on-error interpretation is permitted. A complete expanded read may satisfy
the same assignment acquisition even if an individual advertised item link is
broken; it does not waive protection/registration coverage.

## Native Parameter Validation

This route delegates parameter validity to Fusion's existing native DFF import
validators. It introduces no parameter-definition lookup. The native DFF CSV
import enables full model validation during the native load; direct PARAMETER
default and parameter-based derivation validators resolve the exact owner/code,
require an enabled parameter and compare its type with registered storage.
These are import-stage checks, not a read-only probe or a validation-only API.
Data Loader's local ZIP validation does not perform them.

Before preparation, require the exact intended ParameterCode from the request
and verify the owner, registered storage and all other applicable prerequisites.
An existing default or seed example is not a current parameter catalogue. Do not
guess a code from a business alias, copy the answer from a manual comparison
record or invent a parameters REST accessor. If the intended code is unresolved,
hold only that dependent change and request the precise business choice.
An unrelated existing-row update may preserve omitted parameter/default fields.

During preflight and checksum preparation, preserve the exact code unchanged
and record parameter_registration_status=pending_fsm_validation and
validation_stage=fsm_import. Validate input shape and immutable package binding;
do not mark parameter existence, enablement or native type validation Passed.
Keep every planned Task Hook resource and its evidence. Evaluate preflight
checks in that phase; retain the reason that native checks apply at import and
remain pending. This is a declared stage distinction, not a validation waiver,
readiness override, skipped resource or permission to pass post-import nodes
before submission.

Submit only through the existing approved Data Loader FSM workflow after all
applicable preflight checks and its immutable artifact approval pass. No
additional read route, validation-only upload or alternative importer is
selected. Native import can write configuration and automatically deploy; a
parameter test therefore uses run-created records and its applicable approved
controlled-test scope. Native rejection is not assumed atomic: reconcile every
requested row and affected parent/child, retain any partial successes and errors,
and verify saved state even after failure. Never automatically retry an ambiguous
or failed submission.

After terminal import results, retain native parameter errors, row results when
available, and independently obtain the fresh task export. Report a direct
parameter reference accepted at import time only when the native operation
succeeded for the requested rows and readback preserves the intended exact
owner, DefaultType/DefaultValue or DerivationValue, column and other requested
values. An initiation receipt, local validation or ZIP alone is insufficient.
A failed/rejected or uncertain operation remains Failed/Blocked as appropriate;
no-change checks are an observed acceptance result, never inferred rollback.
A later registration change invalidates any assumption of continuing validity.

SQL and Groovy parameter references retain their own native bind/expression
validation and runtime limits in ora_input_validation.md; direct PARAMETER
storage-type equality is not a rule for every SQL bind. Do not claim automatic
parameter discovery, current registration inventory, SQL result cardinality or
runtime expression behavior from this import contract. Keep source-reviewed
native validation separate from actually executed import acceptance.

## Reporting Registration and Labels

Invoke find_costing_flexfield_reporting_registration before requested reporting
enablement or equalization. The parent BIEnabledFlag is the registration-level
BI enablement gate exposed by the existing parent metadata. Its Y value does
not prove segment labels, analytics extension or OTBI availability. Its N value
means the current registration is not enabled; hold the reporting-dependent
operation and refer that prerequisite to its owner. Do not turn N into missing
metadata or permanent product non-support. This task selects no parent
registration update route. Missing/conflicting flags remain unknown.

Use the same parent's actual segmentLabels and segment definitions for
SegmentLabelCode, BIObjectName, equalization membership and collisions. No
external BI-object catalogue is required merely to inspect these native fields.
A new label must still satisfy native creation rules; zero current labels does
not by itself mean the registration is unsupported. Keep the analytics-owner
extension and named-attribute readback as a separate downstream outcome.

## Task-owned Registration Profile

| ApplicationId | DescriptiveFlexfieldCode | Business name | Master table | Registered SEGMENT columns | Character storage limit | Registered CONTEXT column | Seeded parent protection |
|---|---|---|---|---|---|---|---|
| 10036 | PJC_ALLOC_RULES_DESC_FLEX | Project Allocation Rule | PJC_ALLOC_RULES_ALL | ATTRIBUTE1 through ATTRIBUTE15 | VARCHAR2 length 150 | ATTRIBUTE_CATEGORY, VARCHAR2 length 30 | N; this does not establish current child protection |

This profile establishes registered storage for this exact parent, not free
columns in a tenant or the full scope of this setup task. Reconcile the actual
target release and any conflicting current metadata; retain the profile version,
target context and current export hashes in the project blueprint. The profile
version is the enclosing task skill version. The public
26A table documentation establishes storage capacity; a corresponding table
page in the current 26D book has not been established. Do not describe the
older table reference as current-release verification. Hold a conflicting or
unverified target storage assumption rather than extrapolating another DFF.

## Assignment Coverage

| Situation | What Happens |
|---|---|
| Identity from business request | Start with the requested DFF code or name and resolve one exact application/code owner through the declared workflow. A code alone does not authorize guessing an application ID. Never replace a requested owner with the historical example. |
| Normal REST acquisition | Use the PJC Definition Read Procedure above and the existing REST client's transport, origin, authentication and output controls. Read all returned contexts without a protection or enablement filter. A separate ProtectedFlag=Y discovery query is not required for normal task execution. |
| Protection levels | Inspect the parent's and each context's exposed protection independently. Missing protection is not_exposed, never N. A segment's ReadOnlyFlag, EnabledFlag or missing segment ProtectedFlag does not establish context protection. Retain every returned segment assignment under a protected context. |
| Assignment union | Combine exact-keyed FSM and REST assignments; preserve source provenance and representation differences. Disabled, read-only and protected assignments consume storage. An FSM omission never removes a REST assignment. Shared-key column/value conflicts or unexplained export differences block allocation; do not silently select one source. |
| New global field | Treat every assigned SEGMENT column across global and all ordinary contexts as occupied, including disabled/protected rows and earlier proposed rows. Reserve the discriminator column separately. Apply the existing numeric preparation policy only after coverage and registration pass. |
| Ordinary context field | Evaluate global assignments and the exact selected context; reuse across other ordinary contexts requires that branch's established compatibility contract. Never apply a global-only occupancy test. |
| Current PJC protection applicability | A project-held, target/release-bound product-scope confirmation may establish that protected contexts are not applicable to the selected PJC scope. Record its reference and validity separately from observed flags and complete assignment coverage. Do not require manufacturing a protected fixture in that confirmed scope, and do not skip REST acquisition. No permanent unprotected assumption or cross-module exception is created. |
| Changed scope or unexpected protection | A changed release/scope, or an observed protected PJC parent/context, invalidates an applicable no-protected-context confirmation. Retain and count the returned assignments, mark protection applicability unresolved, and hold new allocation until the owning coverage contract is requalified. Never discard a protected assignment or automatically reuse a prior exception. |
| Coverage decision | Record registered_columns, assigned_columns_by_branch, known_conflicts, returned_pages_complete, protection_applicability, coverage_contract_ref, assignment_coverage_complete and available_columns_verified separately. Bind the qualified operation to its environment/release, execution identity, owner, branch, applicable enterprise/sandbox scope and current-state hashes. Establish applicable exclusions from the owning operation contract and qualified current evidence; do not demand private provider bodies merely because an exclusion can be imagined. An observed conflict, failed/incomplete acquisition or unresolved applicable exclusion still holds allocation. Complete pages or a no-protected-context confirmation alone are insufficient. Do not infer provider binding from metadata audit foreign keys. |
| Operation-scoped qualification | A retained qualified comparison may establish occupancy for the exact current allocation without certifying a universal REST record inventory. Keep the independently resolved FSM/REST union and proposed candidate sealed before comparison. Bind any independent native available-column complement evidence to the same owner, compatible storage family, identity/scope and unchanged snapshot; require complete-set equality and no conflicts. Independent UI acceptance may corroborate this qualification but is never a runtime UI lookup or a source of resolved skill inputs. Record qualification scope separately and leave a universal record-inventory claim unverified. Changed state/scope invalidates reuse. |
| Available column | Require verified registered type/capacity, complete applicable assignment coverage, no conflict in the combined observed union and no earlier proposed collision. Candidate registration alone is insufficient. No new metadata transport, SQL reader or UI lookup is introduced. |

## Value-set Resolution

Use the owning value-set contract's stored ValidationType codes for filters:
FORMAT, INDEP, DEP, TABLE and SUBSET for the corresponding supported business
choices. A zero result for another literal does not establish absence. DEP uses
its actual IndependentValueSetCode and prior-selection dependency; SUBSET
membership alone does not establish an earlier-controller dependency.

Invoke find_costing_flexfield_value_set through the existing Apps Common Value
Sets read workflow. The customer may provide an exact code or business purpose,
text length and restrictions. A purpose/length search produces candidates only:
use the owner's supported collection read and complete relevant paging before
claiming the search complete. Do not invent a server-side business-name filter.
Show compatible candidates and the proposed exact code in the blueprint; a
missing or ambiguous choice requires resolution before package preparation.
An existing shared set is eligible for compatibility review even when it is
not included in the PJC-owned value-set export. No reference is created here.

For the selected exact code, pass the owner's documented query argument
q=ValueSetCode='<exact code>' through its client; encode/escape the literal
using that client's supported query handling. Require complete relevant pages,
actual item counts, forward progress and a terminal hasMore=false. Follow only
links accepted by the owning client for the same target; errors, incomplete
paging and duplicate exact matches block resolution. Do not infer absence from
a failed request, first page, totalResults estimate or missing native PJC row.

Match the actual requested business behavior to the returned ValidationType,
ValueDataType, ValueSubtype, storage length or numeric precision, and applicable
bounds, security, case, zero-fill and dependency settings. Apply this task's
branch-specific validation rules; view-object validation is not accepted for
standard global or ordinary costing segments. Independent, dependent, subset
or other supported validation types require their actual referenced values and
parent dependencies rather than being treated as unrestricted text.

For a requested unrestricted character field, verify compatible character
storage and a FORMAT / VARCHAR2 / TEXT value set without conflicting bounds or
restrictions. When the request specifies a maximum, verify that the resulting
native configuration enforces that maximum and fits the registered column.
For this FORMAT character representation the value set MaximumLength must
match the requested limit; a larger limit does not enforce a smaller request,
and a shorter limit cannot accommodate all requested values. For numeric or
date/time requests, verify their corresponding format, precision/scale or date
storage rules instead of applying a character-field policy.

Null bounds mean unbounded only when the relevant fields are actually returned
as null; a missing applicable compatibility field remains unknown. Names are
not proof of type, length or permitted values. Do not create a reference,
truncate data or silently substitute a different business limit. When a request
leaves a material business restriction unspecified, present compatible choices
and resolve that choice before preparing the dependent native rows.

Do not require an invented root ActiveFlag, EnabledFlag or ValueSetId. A value
set's definition/settings are distinct from enabled/effective child values.
Applicable availability restrictions must be verified through the owner's
contract; absent unsupported attributes do not establish inactivity. Retain
returned identity/links privately when the owner needs them, but map the exact
ValueSetCode to the native segment CSV. ProtectedFlag on a reference does not
prove segment protection or prevent using it solely because its definition
cannot be edited. Do not alter the value set, its owner or its values.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Freshness and integrity | Run Book obtains current task-bound artifacts through the declared export owner. Require matching target/task/mode, completed receipt, complete members and current hashes; re-export independently after an authorized change. Historical fixtures are examples only. |
| Local native row inspection | Follow Native ZIP Inspection Within This Skill in the task manifest on the exact completed export. Use ordinary read-only tools and standard-library ZIP/CSV/XML reads; require task/target/hash binding, exact parent selection and branch-specific joins. No added core helper, source-ZIP edit or external request. |
| Native child keys | Parent CSV uses ApplicationId and DescriptiveFlexfieldCode. Every child retains FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId and FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode. Ordinary segments use ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode; global and discriminator rows use their own ContextCode. Join within the exact parent and branch, never by code alone. |
| Inspection output | Return exact parent/context/branch-keyed business rows, column/value-set assignments, row counts and unresolved links with source hash/task/target/process evidence. Ignore audit fields for business differences and retain immutable source bytes privately. Inspection proves exported state only. |
| Empty exported branch | status not_exported means the selected parent was not in this export, not that it is unregistered. Zero global/context-sensitive rows means no custom segment rows were exported in those branches. A discriminator row using ATTRIBUTE_CATEGORY is not a customer segment and does not establish service-sync readiness. |
| Registration/storage and value sets for the requested segment | Run find_costing_flexfield_registration and find_costing_flexfield_value_set when applicable. Use the exact task-owned profile plus current find_costing_flexfield_assignments and applicable coverage evidence for storage and the owning value-set live definition read for compatibility with the actual requested type, values and limits. Historical columns and value sets are examples only. Missing/conflicting evidence holds only the dependent branch. No UI lookup is selected. |
| No-op | Compare all requested fields and preserved current state; an unreadable state or unresolved dependency takes precedence over a no-op. |
| Read-only scope | Do not invoke import, deployment, publishing, SQL writes or reference creation from this lookup. |

## Completed Export Missing the Selected Flexfield

Apply this diagnosis when the exact-task data export completed and passed
integrity checks but lacks the selected parent. Retain the process ID, ZIP hash,
effective export criteria and matching process log when available. Record whether
the whole archive has zero setup rows or only the selected parent is omitted.
Never use a template export to diagnose missing setup rows.

With an independently established application/code pair, use the parent GET
in PJC Definition Read Procedure. Use the actual definition status when the
target exposes it. A deployment-job response with no request or job ID does
not establish the definition's status.

- If the definition is Edited or otherwise ineligible for migration, report
  the observed state and the deployment prerequisite. For already verified
  configuration, resume through the separately approved targeted deployment
  workflow, then obtain a new exact-task data export.
- If the definition is Deployed or Deployed to Sandbox, report that the
  export omitted an export-eligible definition. Hand off the bound evidence
  for investigation of the FSM task scope and export selection. Do not
  repeat deployment to work around the omission.
- If the status is unavailable, or the parent read is missing or ambiguous,
  record that result as unresolved. Retain the export discrepancy separately
  from a failed or incomplete REST read.

None of these outcomes substitutes for a populated native baseline or
establishes that a storage column is available.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CDFF.BASELINE | decision | 2 | reference_lookup | resolved->CDFF.ASSIGNMENTS;unresolved->CDFF.ISSUES | CDFF.INPUT | stop | Acquire the native baseline through find_costing_flexfield_baseline; when a selected completed template has unknown helper status, reconcile through find_costing_flexfield_template_result. For a completed data export that omits the selected parent, apply Completed Export Missing the Selected Flexfield. REST inspection requires an independently qualified exact identity and cannot satisfy preparation without a native baseline |
| CDFF.ASSIGNMENTS | decision | 3 | reference_lookup | resolved->CDFF.DEFAULTS;unresolved->CDFF.ISSUES | CDFF.BASELINE | stop | For new allocation or explicit definition qualification run find_costing_flexfield_assignments; for preparation also resolve find_costing_flexfield_registration and find_costing_flexfield_value_set when applicable. Other branches record these lookups Not Applicable and use the resolved outcome without claiming coverage |

## Public Read Contract References

- [REST framework versions and expanded child paging (26D)](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Setting_the_REST_Framework_Version.html)
- [Collection query and paging (26D)](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Manage_Collections.html)
- [Nested expand query syntax (26D Common query contract)](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-fscmrestapi-resources-11.13.18.05-setupofferingcsvimports-get.html)
- [Registration BI enablement prerequisite (26D)](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/considerations-for-enabling-descriptive-flexfield-segments-for.html)

26D is the latest available version verified for these public Common topics;
corresponding 27A pages were unavailable during verification. Nested DFF
accessors must additionally be established by the selected target's actual
describe response; the generic query contract alone does not expose a resource.

## Template Export Result Reconciliation

This conditional lookup belongs to CDFF.BASELINE acquisition. It qualifies an
already selected task-template export; it does not start an export or replace
the populated baseline. Use find_costing_flexfield_template_result only for the
unknown-status case in its Live Lookups row. A confirmed failure, incomplete
process or polling timeout keeps the owning export workflow's existing hold
and same-process resume rules.

1. Retain the original helper output/exit code, completed-process receipt,
   selected project, environment/profile, exact task, positive ProcessId,
   template mode and downloaded ZIP/hash. Missing or conflicting binding holds
   the lookup. Do not infer identity from a filename or process display name.
2. Use core.fusion-api.rest-api-client's documented public CLI with method GET,
   REST-Framework-Version 9 and Accept application/json, the same selected
   environment/profile and the Live Lookups item path. Substitute only the
   original bound TaskCode and ProcessId; encode path values safely. Do not
   call framework Python functions, query the result collection or create a
   new export. The shared client retains authentication and transport ownership.
3. Before passing an output path, resolve the project root and destination
   canonically beneath project/{project_id}/exports/export-diagnostics/{run_id}/.
   Reject traversal, symlink escapes and existing output conflicts; recheck
   immediately before writing. Keep source archive bytes unchanged and redact
   secrets from receipts and diagnostics.
4. Require HTTP success and one JSON result object, not an items collection.
   Its ProcessId must canonically equal the original positive decimal ID and
   StatusCode must be exactly COMPLETED. The original process must report
   ProcessCompletedFlag true. Task, target and template mode come from the
   original bound request/receipt; absent TaskCode in the result is not an
   identity failure, and ProcessName/FileName alone are not identity evidence.
5. Validate the same downloaded template's integrity, exact task/target/mode,
   metadata, native member/header contract and retained hash through the
   existing archive checks. Embedded metadata or a populated export's matching
   headers alone cannot establish successful template completion. Native
   metadata ProcessId placeholders are not the external process identity.
6. Record the item-read receipt and reconciled template outcome separately;
   preserve the helper's original unknown/exit 3. Only this successful read
   plus valid bound archive resolves acquisition. Failed/malformed reads,
   identity conflicts, nonterminal status, warnings/errors or invalid/missing
   archive evidence remain held with the original process and safe next action.
   Never resubmit or waive another prerequisite to force resolution.

Successful reconciliation permits preparation to resume at its normal checks.
It is not import/deployment approval, a configured-state verification or a
claim that the shared export helper has been repaired.

Public contract: [Oracle 26D process-specific task-template export result](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-taskcode-child-setuptaskcsvtemplateexportprocess-processid-child-setuptaskcsvtemplateexportprocessresult-processid-get.html).
The documentation release qualification above remains applicable; evaluate the
actual result on the selected target rather than infer behavior from its release.
