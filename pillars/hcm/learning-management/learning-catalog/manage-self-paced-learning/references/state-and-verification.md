# SPL state, preparation and independent verification

This is the executable Catalog-local contract for one explicit Active or Draft Web URL
create, one separate Draft activation, or one sparse Draft/Active public,
non-provider parent update. It supplements the assisted SPL rules. It does not
grant permission, own approval, submit a load, or qualify a live loader route.
The exact core Data Loader approval and executor remain authoritative.
[Existing-item metadata/CAP updates](existing-item-updates.md) extends this contract
to preserved PDF/AICC and supported file associations and update batches.
[Immediate deactivation](deactivation.md) extends it to a single
Active→Inactive parent PATCH with date/reason and optional comment, including
preserved uploaded AICC content. Its separate scope/date/action-hint checks,
normal date-transport qualification and exact Core approval are mandatory.

## Retained request and scope

Use the existing Catalog request envelope: environment, host, principal, task
manage-self-paced-learning, operation, row_id, runbook_ref, inputs, cap_number
and execution_route=data_loader. Every mutation requires self_paced_snapshot,
even when scope flags are omitted or false. Every existing-item mutation also
requires content readiness, lifecycle and assignment-impact assessment.
New content eligibility runs only for new-child intent; an existing-content
readiness flag never sends activation into the create-only checker.

For the bounded status-only Draft-to-Active PATCH, access-contract.json maps the
documented Learning Specialist and Integration Specialist resource PATCH
privileges to activate. Current identity/role evidence and object scope are
still required; an explicit activation denial wins over role inference. This
mapping also covers the bounded deactivation PATCH under deactivation.md and its
additional CAN_DEACTIVATE hint. Other lifecycle actions remain unqualified;
neither mapping bypasses snapshot checks.

Create inputs contain learningItemTitle,
learningItemType, learningItemTypeIntent, learningItemVisibility=PUBLIC,
learningItemStatus=ORA_ACTIVE by default and one supported content intent.
Use ORA_DRAFT only when explicitly requested. Add current loader-required fields.
If no number is supplied, use the version-7
[Fusion-generated numbering contract](generated-numbering.md) and omit the
number from business values. New accepted requests bind publication intent to
this status. Default publication requires Active/N/Y plus independent content
and processing verification; Draft does not satisfy it. The create load itself
carries Active, so ordinary creation requires no second activation load or
activation prompt. Do not omit status even though the reviewed backend defaults
omission to Active. Preserve older accepted requests under their original rules.

Update/activation requests also retain object_key (number) and object_id from
exact owner reads. Activation inputs contain the number and optionally
learningItemStatus=ORA_ACTIVE and effectiveDateIntent. The snapshot must be
Draft. Its payload changes only status, with identity, RestAction=PATCH and
effectiveOf=RangeMode=UPDATE (or an explicitly requested qualified start date).

Sparse update inputs use the exact parent fields in self_paced_fields.FIELDS:
title, short/long description, Objective, Ideal Learner, effort in seconds,
publication/feature/enrollment dates, publisher, business driver, level,
languages, supported author/instructor/coordinator and enrollment/completion
settings. Normalize generic description through the existing description_values
helper before building this request; retain any explicit remapping agreement.
Omission preserves; null, blank and #NULL clearing remain blocked. No lifecycle,
content replacement, visibility change or optional child write can be mixed in.
Do not silently remove unsupported requested values. An accepted text omission
must be recorded by its existing owner before producing new normalized intent.
CAP changes are a dedicated extension through `self_paced_cap_replacement`; retain
the source CAP separately and validate destination eligibility. They are never
enabled merely by adding a field to the scalar whitelist.

## Collect and review evidence

Run Catalog preflight --execute-read through the selected workflow. Its existing
FoundationReads adapter supplies the core client, exact Run Book/target,
independent read access, current Describe and live loader schema. The SPL
collector never constructs opaque item or child keys and never uses UI routes.

self_paced_state.resolve performs a bounded exact number/ID finder followed by
an independent returned self-link GET. self_paced_state.search uses current
queryable learningItemTitle metadata and exact equality for intake/collision
warnings, then resolution repeats through the technical finder. It does not
assume title uniqueness. Collections retain items, count, offset, limit and
hasMore; incomplete pages, repeated title identities and exhausted 20-page or
60-second read budgets block. Query escaping for apostrophes, backslashes and
control characters is not qualified; resolve those titles by number/ID.

An empty title-only result is unavailable/inconclusive unless a known positive
item has first been independently resolved by number and is returned by its
own title-only query in the same bounded read. Pass control_number to search
when qualifying a missing title. A title query missing that known item is a
failed control, not proof of absence. Optional duplicate checks record this
limitation without suppressing mandatory number-collision or identity checks.
The only additional title route is the explicitly qualified specialist index adapter
in [search and read-back qualification](search-and-readback-repair.md). No browser
or undocumented-finder fallback is allowed.

The specialist adapter resolves enrolled OAuth endpoints and the selected external
profile cache through Core authentication. It never reads the retired repository
token cache or starts its own login flow. An expired cache requires Core sign-in;
a rejected explicit cache path must not fall back to another session.

Generated-number creation uses version-7 guarded discovery and current registration/source checks.
Prior file-upload acceptance is optional; Web URL rollout retains its acceptance contract. Reuse that capability for matching ordinary creates;
refresh request evidence through the [current numbering procedure](generated-numbering.md#qualification-and-guarded-discovery).
Course title uniqueness does not establish SPL title uniqueness. A title match,
zero-match baseline, aggregate loaded counts or import key alone cannot identify
which SPL item a submission created. Index visibility remains a separate
diagnostic; missing results never justify replay.

Existing-item snapshots require all supported parent settings, including nulls,
and complete content, metrics, whereUsed, changeRequests, messages,
userActionHints, learningItemDFF, assets and relatedMaterials pages. Version
markers are retained when returned. Missing children or missing counts are not
empty/zero. Web URL content requires one ORA_WEBLINK with ORA_ACTIVE/Y child
status/autoCommit and an absolute HTTP(S) source URL. The current
`self_paced_existing_content` extension also preserves supported file associations
through independent attachment metadata and external AICC through its existing
player/autoCommit=P contract. See the operation-specific update contract.
Validate URL syntax locally without contacting its destination. Retain foundations.content_readiness
with the existing provider, request envelope, attributable content_type_supported
and content_usable check results, plus baseline_fingerprint matching this exact
snapshot. The collector attaches this owner evidence without renewing the
baseline; child Active/Y flags alone cannot pass it. The owner must assess
current Fusion processing/messages and URL format through the declared content
procedure; external learner access is not a creation or maintenance prerequisite. Pending change requests block a further mutation.

The snapshot has provider learning-catalog.manage-self-paced-learning and
source self_paced_state.collect_observation, with the Catalog binding and
15-minute maximum evidence lifetime. collect_mapping checks the exact current
UCM registration, LOCAL number key, supported POST/PATCH, template columns,
writability, types and limits. Parent type resolution is retained as the
row-bound parent_type finding using the existing write-contract format. Its
lookup type comes from the current root learningItemType LOV, independently of
the child content.type LOV.

Core's tuple-based attribute details are copied to a list at the SPL boundary,
so in-memory and JSON-retained contracts have identical mandatory-field rules.
Current Describe datetime metadata is accepted for the six supported calendar
date fields; input remains YYYY-MM-DD and read-back equivalence is limited to
that date or its UTC-midnight timestamp. Effort also accepts string/BigDecimal
metadata, while values remain nonnegative whole seconds with existing limits.

Enrollment mode, enrollment dates and publication dates form one affected
settings group. Explicit enrollment dates on POST require an explicit,
qualified learningItemEnrollCondition. On PATCH, resolve the mode and omitted
bounds from the complete baseline. ORA_DATE_RANGE supports an independent
window. ORA_WHEN_VISIBLE follows publication visibility: reject conflicting
explicit enrollment dates and include exact publication-driven changes in
derivedChanges in the preview. Current lookup/reference and settings owner
findings must cover the resulting group. Derived dates are verification
expectations, not silently added write fields. Compare calendar dates strictly;
31 October and 13 November can never normalize to equality. Publication-only
POST without a mode makes no promise about unresolved enrollment defaults.
Specific date range also requires known, non-null publication and enrollment
start dates. The reviewed backend copies a When visible publication start only
when non-null, but always copies its end (including null); never infer a derived
start-date clearing. See [the source qualification notes](post-oscs-repair.md).

Missing optional reference fixtures block only requests using those fields.
Post-load processing evidence belongs to completion verification; it is not a
prerequisite for a new Draft submission. Existing-item readiness still checks
current content usability and pending changes before a further mutation.

Codes/references and dependent settings require reviewed owner evaluations.
These are source-attributed findings, not caller-authored success flags. Store
them under foundations.field_references, field_semantics or field_impact; the
collector attaches them without renewing the snapshot. Each finding contains:

- The same binding, checked_at/expires_at, provider, source=reviewed_owner_evaluation
  and report_reference identifying the actual owner review.
- baseline_fingerprint from self_paced_state.baseline_digest(snapshot).
- fields keyed by the exact affected field, each with its exact value,
  result=pass, evidence_ref and named checks (each with result and evidence_ref).
- Reference checks: exact_identity, active_state, compatible_scope. Include
  complete language codes, people scope, lookup validity or questionnaire
  version/subscriber evidence as applicable, using the declared owner routes.
- Settings checks: compatible_settings and source_contract for resulting
  coupled values. Date pairs are also compared locally against the baseline.
- Impact checks when any complete metric is nonzero or whereUsed is populated:
  complete_impact, history_preserved, no_reconciliation for every changed field.
  A reconciliation requirement remains a blocker, never an inferred capability.

CAP, person data scope, required DFF metadata, migration/runtime prerequisites,
local URL format, Fusion access and final assisted rule findings remain separate
Catalog requirements. A prepared snapshot cannot substitute for them.

## Specialist catalog discovery


`self_paced_search.collect` uses one declared read-only POST through Core:
`/hcmRestApi/indexSearch/learningItemSearches`, finder `manageLearningCatalog`,
`securityFilters.type=SPECIALIST`, query equal to the supplied title, searchFields
`learningItemTitle,learningItemNumber`, limit 25. It shares the selected reader's
target, session lock and request budget. No selected-item context is supplied.
The total budget is 20 pages / 60 seconds; incomplete or inconsistent paging is
inconclusive. Exact title comparison and `learningItemTypev2=ORA_SELF_PACED`
filter the returned candidates. Minimal requests may omit Typev2; retain their
ORA_ELEARNING candidates provisionally and confirm them through the public SPL
reader rather than inventing a missing-title result. The index subtype must match the public parent
type; its generic ORA_ELEARNING type is not the public SPL type.

Before use, retain `foundations.title_search_qualification` with the current
request envelope, source `reviewed_owner_evaluation`, exact route/finder,
report_reference and checks `draft_match`, `active_match`, `missing_title`,
`ambiguity`, `pagination`. Each has result=pass, mode and evidence_ref. Positive
and missing-title controls must be live. Ambiguity/pagination may use the tested
offline protocol controls when live fixtures are unavailable; disclose that
limitation. `probe=True` is allowed solely to collect read-only qualification
evidence and does not authorize title resolution. Do not renew old control
timestamps or rebind another principal's findings.

Use `self_paced_search.resolve` for qualified title intake. Multiple exact
matches require the user to select a number/ID. The resolver then independently
reads that technical identity and compares title/subtype. A supplied number/ID
does not rerun the public title filter. A zero index result means no index match,
never confirmed item absence. Exact-number create-collision checks remain required.

`self_paced_state.search` retains the public q-title diagnostic and its positive
control. `catalog_title_search` / `catalog_search_visibility` report the index
route separately from `title_search` / `search_visibility`. Neither title route
is a prerequisite for number/ID activation. Do not query hidden database fields for general title search. The sole current
exception is v7 generated-number guarded discovery through
`self_paced_generated_identity`, qualified as specified in generated-numbering.md.

## Current preparation and historical submission bindings

See [current-execution.md](current-execution.md) before preparing a new load.
Use fixed-execution.md only for an explicitly selected grouped acceptance run. Core
requires a memory-only interactive session. The old file-based prepare/preview
commands now fail closed before output or upload with SPL-RETIRED-HANDOFF.
New sessions use self_paced_load_session.LiveSession and the attached
self_paced_session_runner host. Contract 4 validates exact captured inputs,
retains the original independent baseline, and binds the successful initiation
report to exact status-reader identifiers. Core owns the subsequent immutable
serialization and same-session approval. No archive digest is fabricated.
Do not create saved Core approvals or reuse historical ones in new sessions.

Historical accepted receipts retain their original request, exact artifact,
validation time and independent baseline. self_paced_readback.bind_submission
and validate_submission preserve validation contracts 1–3 for historical
read-only verification; neither authorizes a new write through the current
Core session. Do not replace an original baseline with a post-write snapshot
or manufacture missing hashes. Unknown processing and exact-date mismatches
remain explicit under their original contract.

## Monitor and verify

Execution settlement, polling, stop/resume and unattempted-row recovery are defined
only in [fixed execution](fixed-execution.md#monitor-and-report). The Core
get_data_load_info.py response must retain phases, counts and diagnostics;
status-only summaries cannot qualify successful settlement. Failure settlement
never makes a failed data set successful and never authorizes a retry.

After qualified data-set completion or required execution-settlement evidence, call self_paced_readback.collect with fresh independent
read authorization and the retained submission. It resolves the exact parent
again and reads all required children; it never accepts the mutation response
or catalog index search as full verification. Feed that observation to assess.
Keep these outcomes independent: load, identity, lifecycle, content,
changed_fields, preserved_fields and processing. The one-parent route requires
core load success with one total/loaded parent and zero failures. A different
loader count convention requires target qualification, not an inferred pass.
For the binary uploaded-file route, a terminal `Warning` with an exact matching
server attachment is handled as server-verified upload success under the
[file-content procedure](file-content-dataloader-procedure.md#terminal-warning-and-attachment-reconciliation);
retain the loader warning and verify processing and search independently.
The collector and final assessor support this path directly: a terminal Warning
permits receipt-bound file readback, and exact attachment verification qualifies
upload success without rewriting the load outcome. Normal final verification
still checks attachment metadata and required processing. Use `settle_attempt`
after verification to close both durable ledgers, including on recovery.

Comparisons preserve exact approved text/HTML. Languages compare exact code
sets after comma whitespace normalization, effort compares integral numeric
values, and dates compare calendar dates or UTC-midnight representations only.
Only the exact enrollment effects retained in the qualified preview and the
separately qualified read-only effects below are allowed as derived changes;
any other omitted-field drift remains a mismatch.
Unknown content configuration remains protected; transport links and documented
derived delivery/cover links are excluded. DFF/assets/related-materials are
compared for preservation. Activation allows only the observed derived
completionWorkflowEnabled null-to-N change; other protected drift is reported.

DraftExists/PublishedExists are backend derivatives of status. They cannot
prove background catalog processing. Processing remains pending_or_unverified
until a current reviewed processing owner finding is bound to the exact
post-load snapshot fingerprint. Its fields.learningItemId.value is the exact
ID string; processing_kind must be catalog_changes and applicability is
required unless a qualified exemption is provided. The finding timestamp must
not precede the post-load observation. Named checks are terminal_success, content_usable and
no_pending_changes with references to independent process/content evidence.
Do not infer these checks from Active/N/Y, an empty list, HTTP success or the
load result. Explicit attributable failure is reported as failed. Nonempty
changeRequests/messages require owner interpretation of terminal outcomes;
their mere presence or absence does not prove success. This assisted processing
gate remains until the target's asynchronous status semantics are qualified.

Use self_paced_processing.assess to interpret owner findings. A qualified
not_applicable result requires applicability=not_applicable, an exact
applicability_scope (operation, status, learning_item_type, content_type), a
source-backed applicability_reason, row result=not_applicable, and passing
source_contract, deployment_contract, target_configuration, operation_not_applicable,
content_usable and no_pending_changes checks with references. deployment_contract
requires a matching deployed implementation or a qualified comparison of the
relevant files; a nearby source label alone is unverified. target_configuration
requires current evidence for the settings used by that operation. Reuse the
existing owner-check envelope; do not create a second approval or transport API. Draft status alone never qualifies an exemption.
An attributable failed check wins over an exemption claim.

For a supplied existing ESS request ID, use core.fusion-api.ess-job-submitter
in read-only --request-id / --full-status mode; do not submit another job.
self_paced_processing.ess_summary preserves raw state and conflicting Core
classification separately. A SUCCEEDED state with no job definition, parameters
or item attribution cannot satisfy processing. Search-index ingestion and
Process Learning Catalog Items have separate purposes. Qualify the target's
applicable job/configuration through existing Core readers; when they do not
expose the required attribution, retain a named blocker. Never infer success
from an empty child collection or launch another ESS job as a fallback.

Passing current Describe to readback.collect as describe= also evaluates exact
title visibility. assess reports search_visibility separately; unavailable
search does not hide successful independent number/ID/content reads, and a
search hit does not establish catalog processing.

Only all seven satisfied dimensions (processing verified or a qualified
not_applicable finding) produce VERIFIED. A successful load with unknown
processing produces AWAITING_PROCESSING_VERIFICATION; mismatches remain ISSUES.
No automatic repair or resubmission is performed.

For batches, batch creates unique row/item checkpoints. Persist before_submission
before invoking each approved executor so an interrupted response becomes
submission_uncertain. accepted retains the exact receipt, progress retains the
same row's monitor/readback results, and summary preserves successes alongside
failures or uncertainty. Persist transitions with persist under the selected
project. Stop on uncertain submission; recover its receipt with the core owner.
Never submit verified, failed or uncertain attempted rows automatically again.

## Content language projection


An approved `learningItemSupportedLanguages` change also changes the read-only
content field `sourceSupportedLanguages`. The deployed-label `LearningContentVO`
SQL derives it by joining the content activity to its parent language rows and
aggregating with commas; the parent reader uses comma-space aggregation. This is
metadata projection, not a content replacement or child write.

Include this effect in new previews. For updates, qualify it only for the bounded
Web URL path when the complete baseline child languages match the baseline parent
languages. Require the new child languages to equal the approved tags using the
existing language comparison, and retain every other content preservation check.
Missing child language evidence, shared/discordant baseline languages, extra or
missing tags and unrelated content drift remain blocking. Creation with approved
languages also requires the matching child projection. Without language intent,
a change remains unexpected drift unless the following read-only qualification
establishes that only the projection's multiplicity/order changed.

Read-back contract 4 records raw derived values and the qualification fingerprint.
It can reassess retained receipts without modifying their artifact, approval,
baseline or submission contract. Preserve the earlier failed assessment as history.

### Qualified repeated language output and DFF row dates

`self_paced_derived.QualifiedEffects` accepts additive `derived_readback` owner
evidence for preparation and `qualified_effects=` for read-back. Evidence uses
the existing request envelope, provider, reviewed-owner source, report reference,
15-minute lifetime and exact baseline fingerprint. `qualification_contract=1`
contains only named `rules` for `content.sourceSupportedLanguages` and legacy optional
`learningItemDFF.EffectiveStartDate`. Each rule requires a passing result,
evidence reference and passing source/deployment contract checks. Read-back also
requires the accepted submission fingerprint, post-load observation fingerprint
and a finding timestamp no earlier than that observation. Qualification is an
owner evaluation of actual source and current reads, never a caller-set override.

The language rule additionally requires an association-contract check, exact
`parent_id`/`content_id`, `association=same_parent_content`, a single usable Web URL,
complete zero-impact metrics and empty whereUsed. Qualify that association from
the exact item's returned child/parent links and unchanged content identity; this
does not claim a global inventory of every other possible content association.
The aggregation source must agree with the observed parent language set. Parent and supplied language
values remain strictly validated, including duplicate rejection. Only derived
child output allows repeated tokens: its exact code set must equal the baseline
parent or the approved new language set. Extra/missing/malformed tokens, changed
content identity, URL, options or unknown configuration remain failures. Keep raw
duplicate output as a backend diagnostic. Current-session input validation checks
this baseline before approval; historical receipts retain their original rules.

DFF row dating is an ordinary readback rule for supported main-item updates and
activation. No independent server-operation-date finding is required. Permit
only a start-date advance within the original range, with the same item/type,
end date and every segment/unknown value preserved. Record the expected split
without changing retained evidence. See [derived readback](derived-readback-contract.md).

Absent or insufficient language qualification keeps the strict language comparison.
Qualified comparisons do not establish catalog processing, authorize writes or
make source equivalence a deployment attestation. Keep the seven dimensions.

## Qualified item-level processing witness

An owner finding may use completion_basis=qualified_item_state without an ESS receipt.
Retain the exact request, post-load snapshot fingerprint, item ID and timestamps.
operation_scope must equal self_paced_processing.operation_scope(request, approved_snapshot, observation).
Require referenced passing source_contract, deployment_contract, target_configuration,
operation_completion_contract, terminal_success, content_usable and no_pending_changes checks.
Pending content, OLC-MSG-102 and unresolved change requests cannot be overridden by a success claim.
An attributable failure wins over a not-applicable declaration. Search and knowledge indexing
remain independent diagnostics; missing evidence remains AWAITING_PROCESSING_VERIFICATION.

## Qualification limits

### Successful creation rows and generated-identity qualification (1.8.3)

The read-only [Catalog executor-results helper](../../scripts/self_paced_executor_results.py) reuses
Core transport through `result_reads(project)`. Its declared additional GET route
is `/hcmRestApi/resources/latest/dataLoaderDataSets`, followed by the selected
dataset's `child/dataSetObjects`. Call `collect` with the original request,
foundation facts and accepted submission binding, plus fresh read authorization.
Historical archive and current live-session bindings retain their own validators.
Require exact target, principal, Run Book, request ID, UCM content ID and dataset
name. Complete pagination is bounded to 20 pages and 60 seconds per collection;
incomplete reads produce no recovery result. Diagnostics do not settle workers.

Retain raw logical IDs, surrogate keys and discriminator names. Do not coerce
string keys into numbers. The inspected loader view returns top logical objects
and UI discriminator labels: it is not a complete enumeration of serialized
content rows. Classification requires matching registered component `UIName`
values; absent labels leave roles unqualified. No one-row assumption applies.
Empty rows, null keys and observed-but-unqualified keys are distinct outcomes.
Even a key equal to a supplied number does not prove REST-generated identity.

The helper's `discover` alternative performs bounded public collection reads,
local exact-title and reviewed server-time-window matching, then exact number/ID
and complete child reads. It does not use the index or invent title/date filters.
A unique candidate is current-state evidence only, with load correlation still
unverified. Missing, ambiguous or incomplete discovery must never trigger replay.
Inspect raw content association and all seven dimensions independently.

The historical executor-results helpers remain diagnostic-only. Both routes
return `generated_number_qualified=false` and `write_eligible=false`. New v7
execution instead uses the separately qualified guarded-discovery reader.
At intake, an omitted number means **Generated by Fusion**; do not ask for a
custom number as a required business field or manufacture one to bypass this
blocker. See [generated numbering](generated-numbering.md).
Do not convert these diagnostic outputs into initializer or manifest approval.

Offline tests verify the adapter contracts, not Fusion behavior. See
[gap-closure-assessment.md](current-execution.md). Current writable metadata,
loader registration and the existing exact-load approval remain required before
controlled acceptance. Shared transport, loader approvals and Courses are
unchanged.

## Generated-number create identity

For version-7 creates, follow [guarded discovery](generated-numbering.md). A
zero-before/one-after exact database-title query plus independent number/ID and
content verification establishes identity, with the accepted external concurrency
risk recorded. Keep the loader receipt separate. The receipt does not itself
return this identity. Missing or ambiguous outcomes never authorize resubmission.

Automatic preparation and completion use the shipped [derived readback contract](derived-readback-contract.md).

### Preparing title-search qualification for Recommendations

The routed Recommendations title entry selects
`learning-catalog/scripts/self_paced_search_qualification.py::prepare`. Follow
[qualification preparation](search-qualification-preparation.md) for owner fixture
configuration, bounded live probes, offline protocol checks, per-request binding
and project evidence. This is a read-only preparation step; existing number/ID
activation and maintenance routes do not acquire this prerequisite.
