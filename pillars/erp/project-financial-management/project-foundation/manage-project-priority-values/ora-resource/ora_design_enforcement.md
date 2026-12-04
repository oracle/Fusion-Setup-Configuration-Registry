# Project Priority design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Parent and complete state | Require exact extensible parent and complete reference results |
| 2 | Identity and intent | Classify absent create, explicit existing update, DFF update or no-op |
| 3 | Changes and preservation | Compare requested effects, resulting dates and all protected/unrequested state |
| 4 | Native or DFF readiness | Require declared acquisition/mapping or deployed metadata/current child evidence before proposal |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocker | resolve_project_priority_parent | Parent missing, wrong or not extensible; known access denial | Stop without parent changes or alternate writer | No |
| Every request | Blocker | find_project_priority_codes | Incomplete reads or duplicate identities | Resolve complete state; failed read is not absence | No |
| Any mutation | Blocker | | The selected public write workflow has not established ownership permitted by the applicable mutation-routing policy, or its documented validation/approval prerequisite fails | Apply the execution-route qualification below; hold dependent writes without misreporting a missing Fusion operation or adding an unselected workflow's prerequisites | No |
| New code | Blocker | | Trimmed code outside uppercase ASCII letters/digits/underscore | Reject, never silently uppercase or rename | Only disclosed outside trim |
| Sequence | Blocker | | Invalid numeric sequence under ora_input_validation.md | Apply the input-owned numeric normalization contract; preserve requested order and expose the prepared integer | No |
| Create | Blocker | find_project_priority_codes | Existing code differs in any supplied field or documented create default; another code owns the exact Meaning; customer ownership is missing/protected; existing base has pending DFF intent | Matching eligible customer code is no-op; preserve omitted optionals and exclude from native replay. Any conflict stops the whole package before ZIP creation; never implicitly update | No |
| Existing update | Blocker | find_project_priority_codes | Missing, HIGH/MEDIUM/LOW, seeded-created or seeded-updated target | Update only exact unprotected customer identity | No |
| Date changes | Blocker | find_project_priority_codes | Merged stored/requested dates both exist and end is earlier than start | Equal dates allowed; preserve omitted other date; apply explicit clears before comparison | No automatic date reset |
| Code Meaning change | Blocker | find_project_priority_codes | Another code has exact resulting Meaning | Hold for clarification under task collision policy; parent Meaning is a separate scope and is not a code-label collision | No |
| Parent update | Blocker | resolve_project_priority_parent_schema | Parent text and security intent mixed, unknown fields, requested field not writable, unbound/incomplete preservation baseline or selected write route unqualified | Use separate explicit parent operation and offline parent-state reconciliation; preserve all codes and unrequested parent controls | No |
| Module change | Blocker | | Module change requested | Return unsupported under this task's scope; do not infer permission from writable metadata or select another writer | No |
| Excluded effects | Blocker | | LookupCode/LookupType replacement, configuration-level change, deletion, translations or project assignment requested | Return unsupported; code and parent Meaning are non-key labels under their separate operation allowlists | No |
| DFF intent | Blocker | resolve_project_priority_dff_metadata | Unknown/nonwritable/unsupported type/value-set, overlength or missing mandatory/context metadata | Validate every desired segment before base creation; never discard intent | No |
| DFF existing state | Blocker | find_project_priority_dff_state | Incomplete/ambiguous child, seeded target, space-containing code without verified item-link contract, context switching or DFF clear | Stop the whole pending proposal; preserve omitted values | No |
| Native package | Blocker | inspect_project_priority_native_package | Missing populated parent, source drift, wrong native shape or acquisition evidence failing the owning reference contract without its qualified bounded exception | Apply ora_reference_lookups.md acquisition handling once; preserve parent/ASM and actual owner outcome, including any explicitly waived missing template status | Only the owning public workflow's documented task-rule exception; no metadata fabrication or status rewrite |
| Native clear | Blocker | inspect_project_priority_native_package | A requested changed clear is outside its scope-specific qualified fields or lacks the exact native schema binding | Apply the scope-specific native clear contracts in ora_reference_lookups.md only to their listed fields; otherwise stop before ZIP generation with native_clear_contract_missing. Already-satisfied clears are no-op; zero is a distinct supplied value | No guessed sentinel or route override |
| Pre-dispatch | Blocker | find_project_priority_codes | Target/request/profile/language or baseline changed | Revalidate and obtain valid exact approval; disclose read/write race | No stale write |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_project_priority_parent | Every request | Exact parent/control state | ora_reference_lookups.md |
| resolve_project_priority_update_schema | Standard update | Requested writable fields | ora_reference_lookups.md |
| resolve_project_priority_parent_schema | Parent text or REST-access operation | Actual writable parent attributes and nullable/length evidence; update action only for explicit REST | ora_reference_lookups.md |
| find_project_priority_codes | Every request and verification | Complete identity/base/ownership state | ora_reference_lookups.md |
| resolve_project_priority_dff_metadata | DFF intent | Deployed segment/context contract | ora_reference_lookups.md |
| find_project_priority_dff_state | Existing DFF-bearing code | Complete child/current item | ora_reference_lookups.md |
| inspect_project_priority_native_package | Native preparation and captured-source evaluation | Preserved parent, shape and mappings | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.DESIGN | step | 60 | design_enforcement | satisfied->PJFPR.GATE;issues->PJFPR.ISSUES | PJFPR.DFF_STATE | stop | Apply task-owned protection, intent, merged dates, collision, native mapping and DFF policy |

# Project Priority channel contracts

## Capability and routing

| Business intent | Selected workflow |
|---|---|
| Service-default create, no DFF intent | Native FSM for one or many absent codes after the owning reference acquisition contract, including any qualified bounded template-status exception, and persistent Data Loader validation/approval |
| Automatic create with DFF on one original requested record | Declared REST base then DFF phases; hold both while their selected public write routes lack policy qualification |
| Automatic create with DFF anywhere in multiple original requested records | Declared FSM base then DFF phases; qualify every dependent write route before base creation |
| Explicit REST create | Apps Common Lookups provides a public standard-lookup workflow; its availability does not establish compliance with the independent mutation-routing requirement |
| Existing standard-field update | Service-default auto/fsm uses native FSM through persistent Data Loader; reconcile the exact current customer row and preserve omitted native cells. Explicit REST remains held pending its own qualification |
| Existing DFF-only update | Metadata-driven update_dff preparation; selected standard Fusion REST child workflow still requires policy qualification |
| Fixed lookup Meaning/Description | Separate update_lookup_type defaults to native FSM; validate parent metadata and preserve every code and omitted parent cell; explicit REST remains held |
| Fixed lookup REST access | Separate update_lookup_security defaults to native FSM with an explicit business choice and access-impact preview; preserve text and codes; explicit REST remains held |
| Complete already-configured request | Independently verify every requested value and preserved scope; no write or write approval is needed; missing write capability alone does not prevent a verified no-op |
| Explicit FSM with DFF intent on create | Native base package plus retained non-executable DFF intent; disclose that the package alone cannot configure DFFs |
| Explicit FSM update | Use the same native maintenance contract as automatic service-default updates |
| Qualified native customer-code clear | Use the field-specific native contract after exact current-state/schema reconciliation and normal Data Loader gates |
| Unqualified native clear or FSM non-default language | Hold the affected request; never infer a representation or silently change channel |
| Translations, identity replacement, delete, Module/configuration-level change or project assignment | Unsupported |

Count original validated records to select the automatic DFF route, not the
number left after no-op classification. Preservation requests are not DFF write
intent. An unresolved segment or invalid DFF must stop all phases before base
creation; never discard it to obtain FSM routing. Catalog flags describe the
native task, not support for every operation. A failed phase never selects an
alternative writer. Native preparation is not saved-state verification or submission approval.

Non-DFF native creation and maintenance use the established Data Loader FSM
owner and its acquisition, Task Hook and approval gates. They do not inherit an
Apps Common REST qualification hold. Explicit REST and all existing DFF routes
retain that independent hold; selecting native maintenance is a declared normal
route, never recovery from a failed REST write.

## Preparation support and execution availability

| Requested behavior | Task preparation support | Execution availability |
|---|---|---|
| Minimum create, optional description and Tag | Validate fields and defaults; map Tag to the existing native column | Native Data Loader route exists; readiness requires the owning reference acquisition contract and session gates |
| Disabled creation, zero sequence and equal start/end dates | Preserve N and exact zero; accept equal dates and convert native date format | Same native create route and prerequisites; preparation does not establish saved-state parity |
| Sparse code update, disabling, zero sequence and date changes | Reconcile current customer state and native baseline; preserve every omitted cell and explicit integer zero | Native Data Loader route, subject to normal source, Task Hook and approval gates; no saved-state claim from preparation |
| Customer-code Description, Tag, date or DisplaySequence clear | Retain explicit null intent; reconcile changed versus already-empty state and merged dates; apply only the declared native mapping | Native Data Loader route under the Native customer-code clear contract; independently verify the saved clear and preservation; explicit REST keeps its own qualification hold |
| Changed parent Description null | Retain explicit clear intent and require nullable parent metadata | Native Data Loader route under the separate qualified parent Description clear contract; preserve other parent cells and emit zero child rows |
| Deployed DFF text and enabled context | Resolve target metadata and unique segment labels; validate lengths, required values and complete child state | Execution held: the selected DFF write route is not policy-qualified; exposed child PATCH and valid preparation alone do not clear that gate |
| Fixed lookup text or explicit REST access | Distinct parent-only request, writable parent metadata, sparse business delta/no-op, explicit access mapping and complete preservation state | Native Data Loader route with one parent row and header-only child file; only allowed parent cells differ. Acquisition, exact scope and owner approval remain mandatory |
| Complete exact existing state | Independently read and compare every requested value | Read-only no-op may complete without exports or mutation approval |
| Translations, key replacement, delete, Module/configuration-level change and project assignment | Outside the task contract | Unsupported; do not substitute another operation |

Separate native maintenance support, field-specific holds and actual saved-state
evidence. An optional blank on create does not establish a null-clear contract
for update. Do not label normalization or ZIP generation as completed configuration.
Native-package delivery with DFF intent can describe a base-only local proposal
and retained pending values; it cannot return dispatch readiness while the DFF
route is unqualified. Its execution_availability remains
held_pending_write_route_qualification even when a base-only ZIP is prepared.
Graph validity establishes rule structure, not write-route
qualification.

### Native clear qualification

| Scope | Business input | Missing execution fact | Required behavior |
|---|---|---|---|
| Existing customer code | Explicit null Description, Tag, StartDateActive, EndDateActive or DisplaySequence | Native customer-code clear contract in ora_reference_lookups.md | Preserve the explicit null through normalization, serialize only the changed listed cells by that contract, and delegate to the normal native owner. Saved-state acceptance is separate from preparation |
| Fixed parent | Explicit null Description | Qualified parent Description empty-cell contract in ora_reference_lookups.md | Preserve other parent cells and all codes; require nullable writable metadata and normal native owner gates |
| Already empty optional value | Explicit business clear where complete current state is empty text or null | No mutation is required | Return no-op; preserve original native blank/null representation. This is business equivalence, not a claim of exact native equality |

Any unqualified clear requires an authoritative contract for this task importer
and the selected release, followed by field-specific mapping and saved-state
verification through the existing execution owners. Do not borrow null markers
from a different importer or classify a missing contract as a Fusion restriction. Module,
configuration-level changes, deletion and key replacement remain unsupported.

## Non-key update boundary

LookupCode locates the existing customer row; LookupType remains the fixed task
scope. Neither is a replacement value on update, and neither belongs in a
sparse update body. Meaning is the display label and may change after the same
protection and collision checks as other managed fields. No deletion or
primary-key replacement is performed. Omitted standard/DFF values are preserved;
an explicit supported standard clear is a separate requested effect. DFF clears
and switching an existing nonblank context remain outside the verified contract.

## Business input, normalization and presence

Parent-only requests use operation update_lookup_type with changes containing
Meaning and/or Description, or update_lookup_security with changes containing
only RestAccessSecured as Anonymous, Authenticated or Secure. They have no code
records, DFFs or replacement key. Auto/fsm selects native maintenance and may
deliver a native package. Supply the native arguments below plus --parent-schema;
use the single --snapshot for both parent and code preservation. Explicit REST
instead uses --parent-snapshot, --parent-schema and --environment with --source. The reference resource owns acquisition/envelope mechanics.
The output parent_change contains only changed allowed fields; matching state
is already_configured with no write phase. Code operations retain their existing
records contract below. Parent metadata and security changes are never inferred
from a priority-code request or an access error.

Use scripts/prepare_priority_request.py --source <private-request.json>.
For automatic or explicit FSM update use the native acquisition arguments below.
Explicit REST update instead uses --update-snapshot and --environment for offline
reconciliation. Both apply merged dates, ownership, collision and no-op checks
against host-acquired complete state; neither replaces authenticated freshness,
changed-field schema validation or owner approval.
Code inputs are operation=create|update|update_dff, channel=auto|rest|fsm,
delivery=configuration|native-package, optional language and 1–500 records.
Standard fields are LookupCode, Meaning, Description, EnabledFlag,
StartDateActive, EndDateActive, DisplaySequence and Tag. LookupType may only
confirm the fixed PJF_PROJECT_PRIORITY_CODE scope. Optional dff is a nonempty
object of resolved deployed segment API names and nonblank text values.
update_dff accepts identity and dff only; standard and DFF changes require
separate update and update_dff requests.

The input rules own shape/length/type checks; the default rules own normalization;
the design rules own code spelling, protection, collisions and merged-date policy.
Retain original business input and all mapping/provenance output. No-op, omitted,
explicit zero, disabled and explicit clear are distinct states.

| Requested presence | Working value/effect |
|---|---|
| Omitted optional on create | REST omits it; native CSV empty cell; observe actual saved defaults |
| Omitted field on update | No business change; REST omits the member, FSM copies the exact reconciled current native cell |
| Explicit EnabledFlag false or N | N; never replaced by a create default |
| Explicit sequence 0 | Exact integer zero; never dropped as falsy |
| Explicit null sequence on update | Retain business clear as null; apply the selected route's clear contract. Already blank is no-op; a stored zero is not blank |
| Explicit null Description, date or Tag on update | Retain clear intent, validate merged dates and apply the selected route's field-specific clear contract; already empty is no-op |
| Explicit optional blank/null on create | Leave the requested optional empty through the existing native column; retain original input and presence. An occupied code with a different stored value requires explicit update intent and is never silently cleared |
| Qualified parent Description clear | Use the existing parent Description column with an empty cell, preserving all other cells and emitting a header-only child member |

DisplaySequence metadata may expose string plus precision on a target describe;
apply ora_input_validation.md for numeric normalization and retain its provenance. Native dates
are YYYY/MM/DD, business and REST dates YYYY-MM-DD. Equal dates are valid.
Meaning and Description are not derived from the code. Tag is ordinary supplied
business text, not an audit attribute; never infer or interpret it.

## Authenticated execution and approval

Use the active project's genuine Run Book/task binding, configured environment
and the selected public owner's authentication workflow. Do not substitute a
browser, another importer or a task-local HTTP/authentication adapter.

The task-owned preflight consists of authorized business scope, configured
authenticated target, exact customer identity, successful complete reads,
writable target schema for changed fields, protection/conflict checks and the
current exact approval. GET success and writable metadata do not prove write
permission. The owner has no separate role-probe interface: do not require an
invented check or use a speculative mutation as a probe. Fusion evaluates the
actual approved business operation's authorization. Known access denial stops
before dispatch; a returned 401/403 stops that mutation without replay. If the
applicable deployment requires independently attested role evidence before any
write, require evidence bound to this caller, target and task or report the
missing evidence. Never grant privileges or weaken an external access policy.

### Execution-route qualification

| Selected phase | Existing public workflow | Unresolved prerequisite |
|---|---|---|
| Native base creation, non-key code update or separate parent text/access update | core.data-loader persistent interactive session | Existing supported owner; complete actual acquisition, task validation and owner preview/approval checks for this exact request |
| Standard base creation or non-key update | core.fusion-api.apps-common.lookups, standard-lookups reference, including its current-state validation and immediate approval directives | Establish that this exact route meets the applicable mutation-routing ownership requirement before dispatch |
| Fixed-parent text or REST-access change | core.fusion-api.apps-common.lookups standard-lookup workflow with its parent resource semantics | Same independent policy qualification; explicit parent scope and separate security-impact approval do not themselves supply an exception |
| Separate deployed DFF value update | core.fusion-api.rest-api-client standard Fusion workflow, after task metadata/state validation and separate approval | Establish policy-permitted ownership for the exact DFF child effect before any dependent base write |

Public workflow availability does not waive repository mutation-routing policy.
Before any mutation, apply the selected route's actual requirements. Native FSM
is Data Loader-owned; it does not require an exception for Apps Common REST.
For REST or DFF mutation, establish that its actual owning route is
permitted by the applicable policy. If Data Loader ownership or a documented
exception is required and the selected public workflow establishes neither,
hold the request before all writes, including any preceding base creation.
Report write-route policy qualification as the unmet prerequisite; a generic REST client, dependency
declaration or successful read is not an exception. Never invent a loader
mapping, change writer or weaken a guard to complete the request.

### Standard-field REST phase

Use core.fusion-api.apps-common.lookups and its standard-lookups reference as
the selected public workflow. It already declares target/key/body validation,
current-state reads and immediate approval for standard writes. Do not add a
Task REST payload-validation command or operation document as a prerequisite of
this Apps Common workflow; Task REST is not the selected route. The independent
write-route qualification above must still pass. While it remains unqualified,
return issues before dispatch. Once qualified, delegate through the selected
owner's documented workflow; a raw transport call alone does not clear the gate.
The reference resolver owns the fixed parent and returned exact item URLs.
For create, the owning workflow receives only the validated standard body.
For update, include only changed managed fields in a sparse body, never identity,
parent, audit or nested DFF/translation objects. Do not set Upsert-Mode.

Before approval retain the complete independent parent/code baseline including
managed fields, Tag and available audit state; follow all pages. Require unique
identities and hasMore=false. Resolve the exact returned item and writable
schema for updates. Compare stored/requested merged dates. Display supplied
values, default/clear normalization, omissions, target, code, language, before/
after effect and verification plan. Current session approval must bind the exact
body and baseline. Reuse authorization already provided for this identical scope
when the owning workflow permits it; do not add duplicate approval requests.

Immediately before dispatch reread complete baseline and exact item; drift
invalidates the proposal. Persist sanitized once-only intent and an unknown
submission state before the owning workflow acts. Fresh reads have a concurrency
race window: use a real ETag only if the owner exposes it, never invent one.
The public owner performs the approved action once. Expected acceptance is
HTTP 201 for create or HTTP 200 for update plus the expected code identity.
Do not automatically retry mutations, including after authentication failure,
lost response, timeout or persistence failure. These synchronous operations have
no FSM process identifier. Base text updates may affect source-linked translations;
they do not authorize separate translation writes.

### Fixed-parent proposal

The parent operations are separate from child update and normally enter native
FSM preparation through the established Data Loader owner. Require the exact existing PJF_PROJECT_PRIORITY_CODE parent
with CustomizationLevel E, its actual writable parent schema and the complete
code baseline. The offline preparer binds both evidence captures to the selected
environment, validates changed fields and returns a sparse parent_change plus
mapping and preservation fingerprints. No parent/code key, Module, audit,
configuration level or nested child is a requested change. A matching complete
request is a read-only no-op even if no writable action is available.

For update_lookup_security use only the explicitly supplied business access
choice and the default resource's declared mapping. There is no security default
or clear. Disclose the before/after REST visibility and access effect separately
from a parent text change. Required task/maintenance authorization and the same
write-route qualification remain mandatory. Do not dispatch a parent write
while a selected explicit REST route is unqualified. Native preparation still
requires the actual Data Loader acquisition, validation and approval lifecycle.

The selected owner controls exact preview and approval, fresh baseline comparison
and once-only execution: Data Loader for native, Apps Common for qualified REST. Verify parent
fields and all code values independently, permitting only the explicitly
approved parent delta and its audit freshness. Preserve unrequested controls.
An access change that prevents verification remains unverified; do not reset
security or repeat the write automatically. Source-linked parent translations
may change with parent text; report observed coverage without issuing separate
translation writes or promising unverified preservation.

### DFF phase

Read ora_reference_lookups.md, section "Deployed DFF workflow". All DFF metadata and current state must pass
before the base phase, but a new base must be saved and independently verified
before resolving its DFF item for an executable proposal. The child action also
requires the qualified public operation contract before any base write; the
shared REST client is transport, not a replacement for that gate.
Preserve pending intent and report partial configuration until
every requested DFF is independently verified.

## Native acquisition and package contract

Select the native schema source using ora_reference_lookups.md before acquisition.
Normal preparation uses the successful populated baseline as schema/ASM source;
an explicit header-only template remains supported with a separate baseline.
Use shared.setup-export.task-level-export with core OAuth and token-cache auto
for the selected acquisitions. Store native originals under the selected project's untracked exports.
The baseline is independently acquired, never a manual comparison artifact used
as business input. Reconcile its complete code state and parent controls with
independent same-target Apps Common reads. Require exactly one existing
extensible PJF_PROJECT_PRIORITY_CODE parent. Missing, incomplete or drifted
sources block the entire package; do not manufacture parent/audit values.

Require exactly FND_APP_STANDARD_LOOKUP.csv, ORA_FND_APP_STANDARD_LOOKUP_CODE.csv
and ASM_SETUP_CSV_METADATA.xml with the exact native headers/order, same task,
environment/release, lookup scope, importer service and ASM row/type mappings.
Reject unsafe/extra members, encryption, symlinks, oversized data, changed headers
or populated files supplied as header-only templates. Preserve the selected
source's original ASM bytes; baseline mode does not manufacture a template.
Code creation and
updates preserve parent bytes. Create emits only absent requested codes; update
starts from each exact reconciled customer native row and replaces only changed
requested non-key cells, preserving audits and every omitted cell. Exclude no-op
rows and all unrelated codes. Parent-only maintenance changes only its requested
allowed parent cells and retains a header-only child member. Full no-op emits no
ZIP. Tag maps into the existing Tag column. DFF intent is retained separately and is never a CSV column or nested
native object. New audit cells remain empty and Fusion-managed.

Apply the acquisition-evidence contract in ora_reference_lookups.md, including
its narrowly scoped user-waiver handling when applicable. That resource owns
the acquisition decision; design and execution gates consume the same evidence
without turning an overridden missing status into a successful exporter result.
Retain the owner's binding and result separately from artifact validation. Do
not infer acquisition success from local preparation or select a lower-level
exporter to change a nonzero result into success.

Run the local preparer with --schema-from-baseline or an explicit --template,
plus --baseline, --snapshot, --project-root,
--environment, --output and --allow-provisional-fsm. Snapshot contains environment,
aware captured_at, parent, complete items and hasMore=false. Output is exclusive
create under the project's exports. Parent operations additionally require
--parent-schema and use the same --snapshot; do not supply a second conflicting
parent snapshot. No overwrites, dropped business intent or implicit create-as-update.
All changed rows validate before output. Apply the scope-specific native clear
contracts only to their listed fields; an unqualified clear blocks the whole request.
An exported blank alone does not qualify a clear. Preserve hashes, exact
integer precision, CSV escaping, parent associations and default provenance.
Retain schema_source kind, source/ASM hashes and release from the actual selected
source. Template hash/release/status are null in baseline mode. Source changes
invalidate earlier previews and approvals; never silently fall back after an
acquisition failure. The local acquisition_outcome describes preparation's
evidence limit; successful owner acquisition evidence remains independently authoritative.

## FSM execution ownership and recovery

Delegate the unchanged native package to core.data-loader's persistent
interactive-session workflow. Read its manifest and session protocol, use the
generated task-context, exact task name and actual sequence. Retain one live
process handle. Evaluate every returned Task Hook resource against captured
records/nativeSources; never reopen source ZIPs for Task Hook evaluation.
Require complete current references and no new identity/Meaning conflict.
For update validate exact existing customer identities, the original business
presence/delta and all preserved cells against captured native sources. For
parent-only requests require the exact parent delta and zero child data rows.
Do not apply an absent-create check to an explicit update.

Send complete rules and preview through the public session protocol; display
its Markdown and honor its approval workflow. Only that retained session can
upload/initiate once with the same preview ID. No detached runner, saved-file
approval, internal helper, alternate importer or direct task submission code.
Lost handle or changed input/target/binding requires fresh validation; an uncertain
submission requires supported read reconciliation, never automatic replay.

When status is requested, use the owning status workflow and retain terminal
row results, errors and FSM ProcessLog. Keep Run Book, load request, DataSetId,
underlying FSM process and export process identifiers distinct. For requested
DFF phases, require terminal base success plus independent saved-state checks
before refreshing metadata/state and preparing each separate DFF action.

## Independent verification

For code operations after stable standard writes, independently read returned exact items, parent
and the complete collection using the same configured environment and language.
Compare requested values, normalized clears, observed defaults, every prior
identity, unrequested fields, parent and unrelated base/audit values. Only the
approved target audit freshness may change. Preserve null, empty, zero and N
distinctions. Native verification export through Task Level Export additionally
checks native values when requested; a native file without DFF members cannot
verify DFF values. DFF verification uses independent complete child reads.

For an accepted write with failed readback report verification incomplete;
for a differing readback retain both observations and stop dependent phases.
No automatic corrections, rollback assumptions or production-readiness claims.
Keep raw responses, request bodies, returned opaque URLs, ETags and credentials
private outside the repository. Persist only sanitized mappings, fingerprints,
outcomes and evidence references through project workflows.
