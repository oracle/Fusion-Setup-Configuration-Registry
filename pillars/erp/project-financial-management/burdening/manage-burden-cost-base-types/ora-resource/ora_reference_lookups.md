# Burden Cost Base Type Reference Lookups

Live resolvers use the selected core.fusion-api.apps-common.lookups read-only
route. They never authorize writes. Export planning uses shared.setup-export.task-level-export.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_pjf_task_context | Routed project work | Selected task context and core runbook preflight evidence | Exact project, active runbook binding, task code PJF_MANAGE_BURDEN_COST_BASE_TYPES and selected nested task skill agree | Validated task/runbook binding | Stop with missing or mismatched context; do not invent an approved runbook |
| verify_pjf_capability_preflight | Before a selected external step | Configured environment/auth context; owning capability readiness; fresh deployed operation metadata for lookup mutations | Exact selected target and configured identity; supported method/body; no known denial; applicable privilege checks preserved. No separate role-probe receipt is defined by Apps Common, so do not require an invented passed attestation. GET and advertised methods do not prove write permission; Fusion enforces it on the approved single write | Target/authentication context, operation readiness, known-denial checks, authorization pending Fusion enforcement and approval pending owning gate | Stop on missing configuration, known auth/authz failure, unsupported operation or explicit unmet privilege requirement; do not replace missing required evidence with a generic ready assertion |
| inspect_pjf_cost_base_type_package | Supplied-package import or DESIGN after prepare_create construction | Immutable candidate ZIP, current native baseline ZIP, requested create/update delta list | Apply all Package Inspection Checks below; compare every row by exact parent and LookupCode | Archive SHA-256, task identity, metadata status, full row delta report, unchanged baseline rows | Block import on any missing evidence, mismatch, duplicate, unknown change, or deletion; do not use import for delete |
| resolve_pjf_lookup_dff_values | Nonempty DFF values on an existing code, before preview; never on omitted DFF | Business labels/values; fresh deployed lookup metadata, exact current DFF child and exact referenced value-set definitions acquired as described below | Execute scripts/resolve_dff.py with target-bound response/receipt evidence; match one writable global text segment per business label and one exact returned child; validate every supplied value against the full released FORMAT text profile, then compare with current values; reject duplicate native segment aliases even when unchanged | Minimal changed-field PATCH and returned endpoint, or no_change_local_only with empty payload, null method/endpoint, no pending actions and execution_authorized false; retain every supplied field mapping, current value, change indicator, constraints/default provenance and preserved omitted values; follow the owning design rule for no-change routing | Block ambiguous/missing metadata, unsupported profiles, absent child, clears or identity mismatch; do not invent CSV columns or native values |
| resolve_pjf_business_update | Ordinary update at DESIGN after exact parent/code reads | Business fields and fresh target-bound deployed metadata/current evidence | Execute scripts/prepare_update.py; apply the owning design rule's predefined-code eligibility, released optional-clear and exact numeric profiles against fresh metadata, then validate the effective delta and dates | Minimal changed-field delta with explicit presence, clear intent, metadata and derivation provenance; an eligible OTHER Enabled-only request yields only EnabledFlag or the normal no-change result | Block invalid fields, unsupported metadata or stale evidence; omission never implies clear. Existing metadata, identity, drift and saved-state requirements also apply to the predefined-code exception |
| resolve_pjf_sequence_normalization | Fractional business sequence at DESIGN before original create/update construction | Original JSON numeric lexeme and fresh deployed describe capture | Use the task-local numeric profile through prepare_fsm.py or prepare_update.py; require exact fresh 18-digit integer metadata and the input rule's decimal transformation | Exact decimal-toward-zero mapping with original lexeme and current metadata authority/hash; not saved-state proof | Block missing, stale, wrong-target or incompatible metadata; retain the original token and derived integer |
| resolve_pjf_parent_update | Explicit parent-update at DESIGN after parent read | Intended parent fields, bound current parent and deployed metadata, conditional complete taxonomy collection and exact Module item | Execute scripts/prepare_parent_update.py; exact parent, item PATCH, writable requested attributes, exact Module resolution and allowed REST security choices | Minimal parent metadata PATCH; preserve omitted values and identity; require explicit security-impact approval | Block other fields, clears, defaults, missing intended text or mismatches |
| resolve_pjf_lookup_context_values | Explicit context or contextual text update before preview | Business labels; deployed metadata, returned context LOV/query, polymorphic and selected/previous subtype, current DFF and complete value sets | Execute scripts/resolve_context.py with the Context evidence acquisition contract below and complete identity/profile/constraint/data-loss checks | Minimal context PATCH, native mappings and preserved global/omitted values | Block ambiguous metadata, required/default semantics, old-context populated data loss or invalid values; never guess context codes |

## Package Inspection Checks

In prepare_create mode, run parent/code live lookups before construction. At
DESIGN run scripts/prepare_fsm.py against business records and the verified
current baseline, including optional explicit nonblank description updates to
existing nonprotected codes, then apply every inspection check below to its output.
Exact current GET and baseline comparison are required for each update; preserve
every other field and audit cell. For
supplied-package import, preserve the original immutable input. Preparation
never derives native values from a manual UI counterpart's comparison export.
The local helper's baseline absence check does not replace exact current GET
absence evidence, environment/privilege preflight or source freshness checks.

| Check | Required result |
|---|---|
| ZIP safety | Read without extracting; reject duplicate member names, nested/path-traversal names, unreadable/encrypted members, and unexpected members. Exactly ASM_SETUP_CSV_METADATA.xml, FND_APP_STANDARD_LOOKUP.csv, ORA_FND_APP_STANDARD_LOOKUP_CODE.csv at root |
| Metadata | Native metadata identifies only PJF_MANAGE_BURDEN_COST_BASE_TYPES, ObjectType TASK, ProcessType EXPORT, ProcessStatus COMPLETED, and scope PJF_COST_BASE_TYPE; retain native metadata unchanged from baseline |
| Headers | Match current native baseline header names and ordering for both CSVs; reject duplicate/missing/unknown columns, malformed CSV and row-width mismatches; do not guess a release-specific schema |
| Parent | Exactly one parent row for PJF_COST_BASE_TYPE; every cell preserved from baseline |
| Child identity | Every child parent reference is PJF_COST_BASE_TYPE; nonempty LookupCode; no duplicate parent/code key in either archive |
| Complete diff | Compare all candidate and baseline rows, not just the named code. No baseline row may disappear. Classify unchanged rows, creates, and field deltas; reject any delta not requested by the user |
| Unchanged baseline | Seeded and other baseline rows may remain unchanged. Retaining INDIRECT COST or OTHER is not a mutation; reject any native FSM change to them. The ordinary Apps Common exception does not qualify a native import delta |
| Create columns | New row has valid code, Meaning and EnabledFlag; optional business fields including Tag follow input rules; CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate, LastUpdateLogin are blank; omitted Tag is blank and supplied Tag is preserved exactly |
| Update columns | Only explicitly requested task-supported field deltas may differ. Preserve parent/code identity, audit columns, omitted values and all other columns unchanged. Requested Tag or Description clearing through FSM remains blocked because native blank-update clear semantics are unverified; Apps Common PATCH/null qualification does not authorize FSM clearing. Retaining an unchanged baseline blank is allowed |
| Native dates | Validate calendar dates in YYYY/MM/DD for StartDateActive and EndDateActive. Normalize solely for comparison with REST YYYY-MM-DD and evaluate the resulting row's date order |
| Native sequence | Require blank optional or integer text of at most 18 digits; reject fractional/boolean cells without archive rewriting. Business-derived integer additionally requires original request and qualified conversion provenance |
| Current-state evidence | Resolve every requested child delta through find_pjf_cost_base_type_code. Creates must be absent and updates must exist. In addition, use verify_fsm_snapshot.py to compare every parent/child cell in the preparation baseline with a fresh full native export before preview and immediately before the owning workflow's approval. Any unrelated retained-row drift, added/deleted row or schema change blocks the complete submission; invalidate the proposal and reconstruct a new original package through the owning workflow |
| Immutable handoff | Compute SHA-256 over the complete ZIP after inspection; preview the full delta report plus preserved rows. Data Loader verifies approved archive bytes before upload; any changed bytes invalidate approval |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| read_pjf_lookup_metadata | Ordinary/parent/DFF maintenance or fractional business create | Selected target and request freshness boundary | Apps Common GET /fscmRestApi/resources/11.13.18.05/standardLookups/describe | Full standardLookups parent/code/DFF attribute and operation descriptors | Require fresh same-target capture; resolve exact requested attributes and supported operation without filling missing properties | Deployed datatype, optionality, precision, writable flags, operation and metadata authority | Stop on missing, duplicate, stale or incompatible descriptors |
| find_pjf_module_reference | Explicit parent-update supplies Module | Business module name and optional type/key; current parent ModuleId | BOSS GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes with $limit=10000 and $offset=0 | Complete items, hasMore, $id, moduleId/moduleGUID, moduleName, userModuleName, moduleType, moduleKey, returned self links | Apply Parent Module reference acquisition below; require unique exact returned-label/type/key match and current-parent correspondence | Selected Module business labels, returned native identity, self link and complete collection authority | No match blocks; duplicate names require business qualifiers; incomplete or unstable pages block |
| read_pjf_module_item | A unique Module reference has been selected | Selected returned taxonomy self link and collection identity | BOSS GET the selected same-origin self item under /api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes/ | Returned native identity, business labels/type/key and self link | Exact item must follow collection acquisition and agree on identity and business fields | Independently verified Module identity and item authority; no inferred locale | Block unsafe links, reference drift, missing fields or inconsistent supplied language evidence |
| resolve_pjf_cost_base_type | Review, REST mutation, import, prepare_create | Literal PJF_COST_BASE_TYPE | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_COST_BASE_TYPE?fields=LookupType,Meaning,Description,ModuleId,CustomizationLevel,RestAccessSecured&links=self,canonical | LookupType, Meaning, Description, ModuleId, CustomizationLevel, RestAccessSecured, links | Returned LookupType exactly equals PJF_COST_BASE_TYPE | Parent state and canonical link | Stop on absence, mismatch, ambiguity or REST failure; never create a type |
| find_pjf_cost_base_type_code | Specific-row review, REST mutation, each requested import delta or prepare_create row | Exact LookupCode and resolved parent | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_COST_BASE_TYPE/child/lookupCodes/{LookupCode}; URL-encode the exact code as one path segment, or use its returned canonical item link | LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag, links | Returned code exactly matches requested code; confirm absence only from a definitive item-not-found response, never from auth/transport failure | Current row or confirmed absence, canonical link | Absence permits Create only; it blocks specific-row review/update/disable/end-date. Ambiguous or failed reads stop |
| resolve_pjf_cost_base_type_meaning | Default-view specific-row review or mutation with Meaning but no code | Exact business Meaning, complete unfiltered target-bound codes and per-code translations, then selected translations and exact item GET | Apps Common GET fixed-parent lookupCodes and documented translations resources through stock public CLI | Meaning, Description, LookupCode, Language, SourceLang, links and complete collection metadata | Derive one global body projection; exact case-sensitive Meaning must match exactly one code and current item/translation identity must agree | Exact code, projection_language and body evidence for normal exact-code workflow | Block no match or multiple matches with requested_name, lookup_type, environment, match_count, execution_authorized false and candidates containing only validated matching code/name pairs; no match returns an empty candidates list. Incomplete/ambiguous projection, unsafe identity, drift or failed reads block without claiming business matches. Follow the owning error resource for customer disclosure; never invent code, locale or response header |

For name-only resolution, follow the complete body acquisition below. Acquire
an unfiltered complete collection in one response (offset zero, hasMore false,
count equals returned items), with only pagination query options and retained
canonical links. Read every code's complete translations collection before the
selected code's fresh translations and exact item. Do not infer completeness
from an expanded child array without its own collection metadata.
For both name-only resolution and changed-Meaning uniqueness checks, omit
onlyData=true. Acquire complete unfiltered code and translation collections
with their required canonical and parent links. Knowing the selected code
does not remove the requirement to verify every collection item's identity.
Pass `request` (environment, target, not_before, meaning) and `evidence`
(collection, meaning_translations keyed by all codes, current_translations,
current) to `scripts/resolve_meaning.py --input`. Captures use the body/receipt
contract below, with actual query on collection receipts and no invented
response headers. Pass the uniquely resolved code
and current item to the existing exact-code update workflow; re-read for drift
before approval or execution. Creates still require an explicit business code.
For a changed name, pass the same complete base capture as
`evidence.meaning_collection`, plus all `meaning_translations` and the selected
`current_translations`, to `prepare_update.py`. Capture the exact current item
after all of them.
Reject a conflicting exact Meaning on any other code and stop on current-state
drift. The unchanged-name case does not require the collection.

## DFF Evidence Acquisition Contract

The local resolver consumes JSON with request and evidence objects. Request has
environment, target (configured HTTPS origin), not_before (aware run-start time),
exact existing code, and fields (business-label/text pairs from dff). Evidence
contains metadata, current, and value_sets keyed by the independently resolved
value-set code. Every entry contains response (unaltered UTF-8 GET response text)
and receipt (environment, target, method GET, endpoint, http_status 200,
captured_at, sha256 of that response text, and a safe source_ref). One-item collections require integer offset zero, integer count one, exactly
one item and hasMore false; missing, boolean or contradictory count/offset
metadata blocks. Receipts bind observations; they are not authorization or proof that a caller actually made
a request. Retain raw artifacts through the owning project workflow and never
put credentials or headers in these objects.

| Evidence | Owning read route | Exact selection and mapping |
|---|---|---|
| metadata | Apps Common lookup client GET /fscmRestApi/resources/11.13.18.05/standardLookups/describe | Resources.standardLookups.children.lookupCodes.children.lookupsDFF; require item update PATCH; match title or FND_ACFF_SegmentName to exactly one attribute; resolve name, FND_ACFF_ColumnName and FND_ACFF_ValueSetInfo from that attribute, never from manual comparison exports |
| current | Apps Common lookup client GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_COST_BASE_TYPE/child/lookupCodes/{encoded exact code}/child/lookupsDFF | Require hasMore false, exactly one matching parent/code item and one same-origin self/canonical item link; preserve its opaque key, context and omitted properties |
| value_sets | core.fusion-api.apps-common.value-sets GET /fscmRestApi/resources/11.13.18.05/valueSets with q=ValueSetCode='<exact resolved code>' as a client query argument | Require complete collection with one exact ValueSetCode; acquire all rule-bearing properties listed in scripts/resolve_dff.py, including explicit nulls; no name-based length/default inference |

The released resolver handles global writable FORMAT_ONLY / FORMAT VARCHAR2
TEXT values. It verifies deployed and value-set maximum length, uppercase rule,
explicitly disabled zero fill, and acquired typed bounds. Character min/max
applicability follows Oracle's documented _VALIDATE_CHAR_MINMAX suffix rule;
configured opted-in bounds require a separate comparison contract. FORMAT data
security applicability uses the documented value-set validation scope; nullable
security is retained, not rewritten as N. Other profiles, context changes,
clears and required creation/default semantics are not inferred.

Native FSM exports cannot contain or verify this DFF payload. Read back the
same child resource after a single approved PATCH and compare requested,
omitted and context values. Missing readback blocks completion.

Sources: [Lookup DFF endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf-lookups-dff.html),
[character bound applicability](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/validation-type-options-for-value-sets.html),
[value-set scope](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/overview-of-value-sets.html).

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| LOOKUP_TYPE node | Run resolve_pjf_cost_base_type for review/mutations/import/prepare_create; export selects not_applicable without a live lookup |
| LOOKUP_CODE node | Run find_pjf_cost_base_type_code for exact-code requests or each import delta or prepare_create row; parent-only review, explicit parent-update and export select not_applicable. Record each result for a multirow import; any failed read selects failure |
| Parent-only review | Return parent state only; do not claim that all child codes were listed or reviewed |
| Protected code review | Reads of INDIRECT COST or OTHER are allowed; mutation protection belongs to design enforcement |
| Code exists for Create | Return the current row and require an explicit Update request; do not upsert |
| Exact code absent for Update/Disable/End-date | Stop; do not convert the request to Create |
| Read failure | Classify auth/authz, transport/environment, or Fusion API failure; follow only the selected capability's bounded recovery |
| Mutation outcome uncertain | Reconcile once with exact code GET; never replay the mutation automatically |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCBT.LOOKUP_TYPE | step | 30 | reference_lookup | matched->PJFBCBT.LOOKUP_CODE;not_applicable->PJFBCBT.LOOKUP_CODE;failure->PJFBCBT.FAILED | PJFBCBT.DEPENDENCIES | stop | Every supported request; select only resolve_pjf_cost_base_type, or not_applicable for export |
| PJFBCBT.LOOKUP_CODE | step | 40 | reference_lookup | resolved->PJFBCBT.LOOKUP_METADATA;not_applicable->PJFBCBT.LOOKUP_METADATA;failure->PJFBCBT.FAILED | PJFBCBT.LOOKUP_TYPE | stop | Select resolve_pjf_cost_base_type_meaning for name-only specific-row review or mutation, otherwise find_pjf_cost_base_type_code for an exact code, or not_applicable when no code delta or specific-row review |
| PJFBCBT.LOOKUP_METADATA | step | 41 | reference_lookup | resolved->PJFBCBT.LOOKUP_MODULES;not_applicable->PJFBCBT.LOOKUP_MODULES;failure->PJFBCBT.FAILED | PJFBCBT.LOOKUP_CODE | stop | Select read_pjf_lookup_metadata only for maintenance or fractional business create; otherwise not_applicable |
| PJFBCBT.LOOKUP_MODULES | step | 42 | reference_lookup | resolved->PJFBCBT.LOOKUP_MODULE_ITEM;not_applicable->PJFBCBT.LOOKUP_MODULE_ITEM;failure->PJFBCBT.FAILED | PJFBCBT.LOOKUP_METADATA | stop | Select find_pjf_module_reference only when explicit parent-update supplies Module; otherwise not_applicable |
| PJFBCBT.LOOKUP_MODULE_ITEM | step | 43 | reference_lookup | resolved->PJFBCBT.LOOKUP_DETAILS;not_applicable->PJFBCBT.LOOKUP_DETAILS;failure->PJFBCBT.FAILED | PJFBCBT.LOOKUP_MODULES | stop | Select read_pjf_module_item only after unique Module selection; otherwise not_applicable |
| PJFBCBT.LOOKUP_DETAILS | step | 45 | reference_lookup | resolved->PJFBCBT.DEFAULTS;not_applicable->PJFBCBT.DEFAULTS;failure->PJFBCBT.FAILED | PJFBCBT.LOOKUP_MODULE_ITEM | stop | Acquire only requested DFF/context and value-set evidence through the declared extension read routes before local preparation; otherwise not_applicable |

## Ordinary maintenance reference acquisition

### Default-view body projection for changed Meaning

Use the existing Apps Common workflow and stock public
`core/fusion-api/rest-api-client/scripts/fusion_rest_client.py` GET with
`--output`. The client does not expose Content-Language. Qualify default-view
bodies against complete translation data instead; never invent that header or
map a Fusion language code to an HTTP locale. Translation GETs are already
supported by the owning capability.

1. Capture the complete unfiltered fixed-parent lookupCodes collection with
   limit/offset and full fields/canonical links. Require offset0, hasMore=false
   and count equal to items; block this single-response profile when incomplete.
2. For EVERY returned code, capture its complete `/child/translations`
   collection with limit/offset through the same public client. Require nonempty
   unique Language values, SourceLang present in that language set, explicit
   Meaning/Description and safe canonical/self/parent links for that exact code.
   Bare expanded arrays do not prove completeness or replace these captures.
3. For each code, find languages whose Meaning AND Description exactly match
   the base row; preserve null versus blank. Intersect those sets across ALL
   codes and require exactly one language. Otherwise block. The result is
   `projection_language`, not HTTP Content-Language or proof of PATCH locale.
   A user override or Accept-Language cannot supply this proof.
4. After all global captures, reacquire the selected code's complete translations,
   then its exact current item. Require identities, Meaning/Description and
   projected translation canonical identity/SourceLang to agree with the global
   snapshot. Reject a proposed Meaning matching ANY other code in this projection.
5. Before writing, repeat the complete acquisition and preparation; hold snapshot,
   identity, projection or payload drift. Serialize coordinator writes through the
   single owning code PATCH. Afterward read the exact code and ALL its translations,
   obtain the applicable native export; preserve/report SourceLang and fallback
   propagation using the actual returned translation bodies.
   This is not an atomic lock against external preference/data changes. Reconcile
   uncertain outcomes and never replay a mutation automatically.

Assemble each `{response, receipt}` from the actual public CLI read without
reserializing its UTF-8 body. Codex records environment/target, GET, endpoint/query,
observed status, aware completion time, SHA-256 and source_ref under the existing
capture contract. These record actual owning-workflow observations, not automatic
client header receipts or authorization. Do not fabricate reads, copy manual
comparison-export answers, add framework flags, change core/shared, duplicate
HTTP transport or call framework Python functions.

Name-only input uses request environment/target/not_before/meaning and evidence
collection, meaning_translations keyed by ALL codes, current_translations and
current. Do not provide a response_language override in body mode. Updates use
meaning_collection as the base plus the same translation captures. Helpers remain
offline; unchanged Meaning and non-name updates skip this extra acquisition.

Scope is ordinary default-view code Meaning. Named-language mutation, translation
PATCH and all-language rename remain unsupported. Historical header-qualified
inputs stay validator-compatible only with genuine owning-workflow evidence;
the reverted client is not a fresh header-acquisition route. Oracle documents
the returned Language/SourceLang/Meaning/Description body fields in the
[26D resource contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-get.html).

Run scripts/prepare_update.py --input <project-input.json>. The CLI resolves the
selected project from a project-contained input path; --project-root may specify
it explicitly and must match that input's project. Input has request
(environment, target, aware not_before, exact code, fields) and evidence
(parent, metadata, current and optional tag_clear_verification or
description_clear_verification). Supported
business fields are name, description, enabled, display_sequence, start_date,
end_date and tag. Each captured GET uses the response/receipt format of the DFF
evidence contract. Resolve parent and current code through the task's declared
read resolvers; obtain deployed standardLookups/describe through Apps Common.

For a changed default-view name, provide `meaning_collection`, the complete
per-code `meaning_translations` map and fresh selected `current_translations`,
then the exact current item, using the body-projection contract above. The
collection and projected translation must agree with the current code, Meaning
and Description. An exact proposed Meaning match on any other code in the
projection blocks the change. No case folding is assumed. An unchanged name
and non-name updates do not require this collection.

### Optional-field clear resolution

Exact empty business description, tag, end_date and display_sequence are explicit
clear requests in the owning input contract. Existing-code maintenance represents
those requested native values as null; omission preserves the independently read
current value. This profile does not change native FSM blank-update interpretation,
create defaults, parent fields or DFF values.

Require the requested attribute exactly once, writable metadata, explicit
mandatory false and its released datatype: Description/Tag string,
EndDateActive date, DisplaySequence integer with precision 18. The helper returns
field-specific clear_contracts and mapping intent clear, with metadata authority
and saved_state_verified false. The owning execution workflow retains preview,
approval and exact post-write readback. No old test artifact or qualification
path is needed.

An explicitly supplied historical Description/Tag proof is additionally
validated for its exact field, target, metadata, request bytes, chronology and
preserved values. It never replaces current reads. Legacy indexed-proof helpers
remain compatibility validators; normal maintenance does not scan an artifact
index or manufacture evidence. Invalid explicitly supplied proof is not silently
replaced by another artifact.

## Business numeric resolution

Use the task-local released numeric profile through the existing public
preparation commands. It reads captured request/describe evidence only; it
performs no authentication, transport, test activity or project-index discovery.
Require one DisplaySequence attribute of type integer and precision 18 from fresh
same-target standardLookups/describe. Bind its raw bytes/hash and source reference
to the input contract's exact numeric rule.

Before fractional create, provide --sequence-evidence with request environment,
target and aware not_before plus evidence.metadata in the established capture
shape. Fractional update uses its already-required metadata. Original business
numbers remain unchanged in the input; prepared native values are derived integers
with lexeme and authority retained. Preparation is not execution authorization
or saved-state evidence. Explicit historical conversion evidence, when supplied,
is additionally validated; normal execution never creates it.

## Parent update evidence

Run scripts/prepare_parent_update.py --input <project-input.json> for an explicit
parent-update request. Request contains operation, environment, target,
not_before and fields (name, description, module and/or rest_access_secured); evidence contains current
parent GET and deployed standardLookups/describe GET captures.

## Parent Module reference acquisition

Use the existing core.fusion-api.rest-api-client BOSS route and unchanged
boss-rest_client.py, with boss_scope and its approved external token cache.
GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes using
$limit=10000 and $offset=0. Require a single complete unfiltered response with
hasMore=false and unique item identities. Authoring observations found overlapping smaller unsorted pages and rejected
moduleName sorting; do not assume stable pagination. Multi-page resolution is therefore not released;
if the collection cannot fit in one response, block rather than guess completeness. Never substitute
the standard REST client for BOSS or modify core/shared configuration.

Match moduleName or userModuleName exactly. module may be a name or a business
object such as {"name":"Common","type":"LBA","key":"PjfCommon"}.
Name alone can be ambiguous: the designated target returns many Common modules.
Request the distinguishing business type/key; never infer the current parent's
module or a matching ID from the manual UI comparison export.

Require returned $id, moduleId (or deployed moduleGUID) and same-target $self
identity to agree. The independently read current parent ModuleId must exist in
the taxonomy collection. Follow the selected $self item GET after the collection read
and reconcile its label/type/key/identity before emitting ModuleId.

prepare_parent_update.py --input <project-json> retains its request/evidence
shape. Module adds evidence.modules (one complete collection capture) and
module_item (the independently read selected item), using the existing
environment/target/method/status/time/hash/source_ref receipt. Bind only
$limit/$offset on the unfiltered collection.

Resolve exact returned moduleName or userModuleName, optionally constrained by
the supplied business type/key, against the complete body. Require a unique
match and selected-item label/type/key/identity agreement. This establishes
returned-label matching, not an inferred language. Missing Content-Language is
not a blocker for this body-based contract. If language/header evidence is
supplied, validate its actual source and collection/item consistency; a copied
request-language assertion is invalid.

The result records complete_returned_taxonomy_body authority and locale_inferred
false. No response-language field or internal client option is invented.
Omitted Module skips discovery. No native identifier is accepted as a business
Module choice. Duplicate Common labels require business type/key, never a
guessed current module or a comparison export.

## Context evidence acquisition

Run scripts/resolve_context.py --input <project-input.json>. Request contains
environment, target, aware not_before, existing code, business context label
and fields keyed by business segment labels. The input's evidence keys and
required captures are defined by the helper and behavioral fixtures; acquire
all through existing lookup/value-set core routes:

1. Current deployed standardLookups/describe, with declared DFF item PATCH.
2. The context LOV resource and finder query returned in that metadata. Match
   one enabled label; retain the independently resolved native context code.
3. The returned polymorphic descriptor and selected subtype metadata. Follow
   returned links; do not invent contextual property or storage names.
4. Exact current code and DFF child, and previous subtype when applicable.
5. Exact value-set definitions for every affected global/contextual segment,
   including all rule-bearing properties required by the released text profile.

## Parent metadata sources

Oracle 26d references:
- [Parent PATCH](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-patch.html)
- [Taxonomy GET](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-taxonomynodes-get.html)
- [Lookup security enum](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-standardlookupcodes-query-post.html)

The deployed resource returns moduleGUID where 26d documents moduleId. The
resolver binds actual returned identity and checks current-parent correspondence;
it does not assume another field or method from the documentation difference.

## DFF preservation and unresolved-field handoff

Preserve complete existing DFF values and context. Resolve only requested existing
business fields against current deployed metadata and applicable value sets.
Omitted fields remain unchanged; an empty field is not a deletion request.
Never truncate, allocate storage, create/deploy a definition or submit a partial
affected request.

No-match means field_not_resolved in inspected metadata, not proof of absence.
Retain the original request, selected context, metadata authority and unresolved
reason. Distinguish missing, disabled/read-only, wrong-context and ambiguous fields.
Return one safe next action to the coordinator. A separately authorized
configuration journey belongs to its owning task; this value-maintenance task
does not start it.

A populated-context switch stays blocked without changing context or values.
Keep the requested target context in the unresolved request; no discard option
is accepted. After an independently authorized configuration change, reacquire
metadata/constraints and re-evaluate the retained request. Never drop requested
fields to make another change proceed.
