# Resolve business names before mapping

Apply this contract at REC-LOOKUPS for supported creation and audience/resource
maintenance, including conversational, XLSX and CSV/TSV business intake. Accept
an existing audience's name or learning item's title in the existing Reference
field; do not require the customer to look up its number or ID. Preserve that
original text and source row. Numbers and IDs remain valid inputs and retain their
existing exact owner-read path. If a name and identifier are both supplied, both
must agree; never fall back to the name after the identifier fails.

Names are discovery inputs. The owner reader resolves an existing record and
supplies the internal ID required by the unchanged mapper and Core loader. A name
does not establish eligibility, access, membership, processing or approval.

## Selected routes

All reads require the active project/Run Book, configured environment, current
principal and operation-specific checks. Use the configured Core REST client and
the owning provider's current metadata, bounds and exact-identity recheck.

| Business reference | Name route and final identity |
|---|---|
| User group destination | The task's [bounded group discovery](../ora-resource/ora_reference_lookups.md#existing-user-group-discovery-for-creation-and-audience-maintenance) now applies to creation and maintenance. Use the supplied name in `findByWord;SearchTerms=...`, then Learning Audience's exact group ID/number resolver. Preserve the returned opaque context key and map the positive group ID to `ORA_LEARNING_ORGANIZATION`. |
| Individual person destination | Reuse Learning Audience's [name/number and explicit-selection resolver](../../../learning-audience/ora-resource/ora_reference_lookups.md), `resolve_criteria_person_by_name_or_number`, followed by `validate_criteria_person_id`. Its identity, privacy and primary-assignment rules remain authoritative. The Recommendations profile type must support a Person audience. Person-number/email list fields retain their typed list semantics. |
| Directs manager | Use `recommendation_directs.prepare_and_capture_audiences(project, unit, scope)` at REC-LOOKUPS. It reuses Learning Audience's full-name discovery and fresh exact PersonId recheck through Core. One exact manager is selected internally; duplicate exact names require a displayed choice. The output retains `ManagerPersonId` and `ORA_DIRECTS`. |
| Existing Course resource | Use the bounded exact-title candidate route below, then Catalog's [resolve_course_identity](../../../learning-catalog/manage-courses/ora-resource/ora_reference_lookups.md). Retain the current Course title, number, ID, type and status. Existing recommendation applicability checks still apply. |
| Existing Event / Learning Path / Self-Paced resource | Use the scoped Catalog title federation below, with the exact known kind; identity resolution remains separate from recommendation eligibility. |
| Specific Career Role resource | Use the [scoped active Job model profile reader](career-role-name-resolution.md) at REC-LOOKUPS for creation. Preserve the name, resolve a unique exact/explicitly selected candidate, reread its exact JobProfileId and carry the sealed handoff through mapping and proposal. |
| Other audience or resource kinds | Preserve names at intake and use a name resolver only when its existing owning workflow explicitly supports that kind. Saved lists use the explicit native-selection or strict evaluated-membership contract; Analysis report paths remain exact literal paths. Organization, Job and Position do not inherit a Course/group endpoint or gain execution support from this contract. If the selected owner has no qualified name route, report that specific gap and offer its existing exact-reference path. |

For an unspecified learning-item kind, use the complete four-kind federation
below. If any provider is unsupported, inaccessible or incomplete, preserve
unresolved coverage and report the specific owner prerequisite or technical blocker.
Do not ask for a kind or identifier to repair incomplete technical coverage. Never
search Courses alone and conclude that an item of another kind is absent. Automatic
resource categories and recommender labels still resolve through current lookup
codes; they are not individual item titles. Existing profile identity recovery
and maintenance target selection retain their separate contracts.

## Course title candidates

REC-LOOKUPS selects read-only Course title discovery for a user-supplied Course
name in creation or resource maintenance. Reuse the Course owner's
[exact-title query and metadata contract](../../../learning-catalog/manage-courses/references/parent-only-create.md#functional-contract-and-provenance):

1. Read current `learningCourses/describe` through Core. Require collection GET
   and queryable `learningItemTitle`, plus advertised `learningItemStatus`.
   Build the structured query using Catalog's `course_parent_create.title_query`
   and append `learningItemStatus` to its `fields` parameter for the choice display;
   preserve case, punctuation and Unicode.
   Its unsupported quote/backslash/control-character escaping remains a blocker;
   request the existing item number or a supported owner route for that title.
2. Read at most two pages of 100, within a shared 20-second deadline including
   all page reads. Require contiguous offsets, exact counts, distinct IDs/numbers
   and terminal `hasMore=false`. Reject a late terminal page. Reuse the owner's
   `page_rows` checks with `learningItemType=ORA_COURSE`. That helper projects only
   identity fields: after it validates the raw pages, normalize the original raw
   rows' ID/number/title/type **and status** for `review_name`. Require a nonblank
   status on every candidate; never invent one from create defaults or discard it
   by passing the owner's identity-only projection. Truncation is unresolved;
   do not infer uniqueness or absence from a bounded sample.
3. Treat title rows only as candidates. Independently resolve the chosen number
   through `resolve_course_identity`, follow its returned item link, and compare
   ID, number, title and type. Retain current status from that exact read; assess
   requirements at their actual stage using the [resource contract](resource-selection.md). Do not treat Draft/Public creation eligibility or catalog
   title-uniqueness assumptions as recommendation-resource eligibility.

This route does not select an unfiltered scan, index-search fallback, item
creation, profile mutation or ESS job. The separately declared delegated-test-item
sampling route remains available only for that explicit user intent.

## Unique matches, choices and refresh

After complete scoped discovery, one **exact** name match can be selected
automatically. Preserve exact text: case/whitespace-normalized or fuzzy matches
are suggestions requiring an explicit choice. Multiple exact matches require a
choice showing name, kind, number and status; do not use list order, first active
row or prior project popularity to pick one. Do not filter away an ineligible
exact match to manufacture uniqueness. No match means no accessible match in
the checked scope; offer a corrected name, item kind or existing identifier.
For partial suggestions, ask the user to select the displayed existing record.

`recommendation_references.review_name` consumes complete normalized snapshots
under the existing [reference evidence contract](local-preparation.md#reference-evidence).
Add `kind`, exact `number`, `name` and current `status` to each normalized record;
retain owner eligibility fields privately. The review exposes only display
identity, with at most 200 candidates. `select_name` accepts a unique exact match
without another question; ambiguous/partial selection requires a candidate ID
and the exact displayed review fingerprint captured by the caller. The user can
choose a label; the caller translates that choice to its retained ID.

Before mapping, use the declared owner reader to obtain a fresh exact ID/number
snapshot. `verify_name_selection` compares ID, number, name, kind, status, current
scope and explicit owner eligibility predicates. Snapshots and selections expire
after five minutes. A changed target, principal, input, identity, displayed status
or name requires resolution/review again. These helpers validate supplied
evidence; they do not authenticate it or grant execution approval.

Use the verified ID with the original business input in `recommendation_mapping`
for creation or the resolved technical maintenance proposal. Keep duplicate
target detection, child relation IDs for removals and preservation checks intact.
For removals, resolve the selected identity against the complete profile baseline
and require one matching existing relationship; never delete by a title alone.
Refresh the selected record and applicable baseline before submission. Display the
resolved names and numbers during preparation; preserve Core's unchanged immutable
preview format and single approval. A choice of reference is not load approval.

## Scoped Catalog title federation

For new typed Event/Path/Self-Paced or unspecified-kind title discovery at
REC-LOOKUPS for creation, call
`scripts/recommendation_item_discovery.py::prepare_and_capture_resources` with the selected
project, exact environment/host/principal/Run Book scope, intake fingerprint,
original specific Learning Items selections, and current owner access envelopes
by selection index and kind. Optional `item_kinds` comes from explicit user or
project context, not a guess from the title. Explicit Course titles keep the existing Course title and resolve_course_identity
route above; do not replace that qualified route with this staged federation.
This is a routed host API, not an
automatic call from offline `recommendation_prepare`.

The owner is `learning-catalog/scripts/learning_item_title_discovery.py`:
`Course -> learningCourses`, `Event -> learningEvents`, `Learning Path ->
learningPaths`, `Self-Paced -> learningSelfPacedItems`. Each child has operation
`read`, plus the exact consumer task, operation, input fingerprint and resource
index. It never rebinds a parent write envelope or calls Path's update-only
resolver. The existing Path update guard is unchanged.

`TitleProvider.from_project` uses FoundationReads and independently verifies the
current cached OAuth subject through Catalog identity collection under the same
budget; a supplied identity is not accepted as authentication. Owner functional
access and whole-search scope must pass. Bounded resource reads use the existing
Core REST authentication behavior under the selected workflow, including sign-in
or renewal when required. Complete initial authentication before owner identity
capture. The overall deadline bounds subsequent Core authentication and reads;
late or failed results remain incomplete and identity is rechecked before handoff.
No role grants, custom privilege inference, index search or update operation is introduced. Current
Describe must advertise collection GET, all identity/status
fields, and the exact-number finder. Course requires its own type code. Event identity uses Catalog's shared
`catalog_event_title.event_identity`: scheduled delivery types (in-person/webinar),
generic eLearning only with explicit Event category, and the existing Event parent
type accepted by this Catalog caller. Wrong categories and Self-Paced Learning
Event formats do not qualify. Path/Self-Paced exact reads use their distinct resource rather
than a guessed common type. These are identity checks, not recommendation eligibility.

Search preserves the exact title and uses structured Core query arguments. Quote,
backslash and control characters with no qualified escaping contract require an
exact reference. Validate contiguous pages, counts, boolean terminal `hasMore`,
distinct canonical IDs/numbers and exact titles. A positive integer page limit is
required and actual rows cannot exceed the requested 100 or reported capacity;
Event can retain a larger server-reported capacity. Path additionally reuses
`learning_path_duplicate_check.query`, `verify_describe` and `page_rows`, preserving
its existing limit=100 response contract without calling create/update policy.
Duplicate Describe attributes, conditional-only GET and malformed/duplicate finder
parameters stop before collection. Keep all statuses. The budgets are two
pages of 100 per kind, 200 candidates across kinds, 20 seconds for discovery per reference
(including owner identity/access, metadata and all kinds), a separate maximum
20 seconds for exact identity recheck, and 120
seconds per batch. Late responses and missing coverage are unresolved, never
absence or uniqueness. These are FSCR bounds, not Fusion guarantees.

Display one consolidated choice list with kind/title/number/status. A choice is
bound to the immutable review fingerprint; only a complete single exact identity
may select automatically. Independently re-read the exact number and returned
same-origin self link and reject target, identity or status drift. No constructed
opaque key is used. Five-minute freshness does not grant submission authority. Exact recheck rejects
candidates whose title differs from the bound request before issuing any read.
Nonfinite/expired deadlines stop before transport; late Describe, collection,
finder or item responses cannot release identity evidence.

The shared Event primitives preserve Assignment's separate 20-page/60-second
engine and apostrophe escaping through its compatibility wrapper. This
Recommendations route retains the stricter literal restriction above; reuse does
not silently expand its escaping contract. The provider API and result shapes
remain unchanged; the coordinator owns cross-kind coverage and batch deadlines.

**Profile preparation uses the stage-specific [resource contract](resource-selection.md).**
A complete batch releases sealed mapper evidence, while processing eligibility
remains unverified. No arbitrary status predicate can qualify evidence. Mapping
and proposal construction recheck its scope, original input and freshness.
Exact-number/ID routes and maintenance preservation/removal remain unchanged.

### Federation review and host result contract

The fixed discovery scope is Course, Event, Learning Path and Self-Paced. It is
not a claim to cover every Oracle learning-item subtype. An explicit kind narrows
that scope; changing the provider registry requires contract qualification and a
new review. The four owner resource mappings are source-qualified for local profile preparation;
Community specialist-search permissions
are not inherited. No new provider or live activation is introduced here.

`discover(reference, scope, consumer, providers)` returns a detached snapshot of
all required owner coverage and exact candidates. Each complete owner result must
match its child request binding, current timestamp, kind and exact title, with a
metadata fingerprint and distinct canonical IDs/numbers. Incomplete coverage
cannot establish uniqueness or absence. Across kinds, the same ID/number remains
separate; the choice key is `(kind, id)`. No status filter manufactures uniqueness.

The returned `fingerprint` is a process-local keyed integrity seal over reference,
scope, consumer, provider policy, coverage, choices, timestamp and status. The key
remains in memory and must never be persisted. Recomputing the public intake
digest does not produce an accepted review. This is tamper detection for the
local host, not authentication of supplied evidence, an access grant or load
approval. Reviews cannot be reconstructed after a process restart: rediscover and
show fresh choices. Keep the review and owner adapters in the active session.

Use `resolve_selected(review, providers, selected=(kind, id),
reviewed_fingerprint=...)` for an explicit choice; omit `selected` only for a
complete single exact match. Validate every required provider request, including
unchosen providers, and every coverage timestamp before the exact read and again
after it. Five-minute expiry applies to the oldest required observation, not just
the aggregate timestamp. The exact response must retain identity, binding and
freshness and remain `liveReady=false`. A changed provider request, selection,
registry, review, status or identity requires a new discovery; old answers cannot
be applied to rebuilt reviews implicitly. Checks protect ordinary API consumers,
not arbitrary code with access to the host process memory.

`prepare_and_capture_resources` is the ordinary REC-LOOKUPS entry. Its optional
`access_by_index` defaults to fresh owner identity collection; it collects current
access without requiring Self-Paced fixture controls before calling the lower-level evidence-injection
API, `capture_resources`. Both return:

| Field | Meaning |
|---|---|
| `identities` | Original input and selection index plus independently rechecked identity; eligibility remains unverified |
| `reviews` | Sealed discovery reviews; `consumer.resourceIndex` binds each to its input even when another input failed before discovery |
| `questions` | One ordered list of answerable actions: `choose`, `not_found`, or `provide_exact_reference` |
| `blockers` | Provider, literal, exact-recheck or handoff gaps; never ask the user to certify eligibility or fix provider access by answering a type question |
| `status` | `resolved_locally`, `needs_user_input`, `blocked`, or `needs_user_input_and_blocked` |
| `identityResolutionComplete` | All input identities rechecked; does not mean processing-eligible or live-ready |

No-provider, failed typed-provider and partial unspecified-kind coverage cases
produce blockers only. Technical failures do not ask the user to narrow the
item kind. Complete
zero-match results request a corrected reference; complete ambiguous results
include candidate choices and `reviewed_fingerprint`. Unsupported literals offer
an exact reference through its existing route and retain the owner-contract gap.
A complete resolved batch releases `resources` and `resourceScope`; partial batches
release neither. Late/failed identity rechecks remain blockers. The host must
render blockers separately from questions and cannot treat an empty questions
list as readiness.

Within each title, the four independent owner factories run concurrently, then
qualified owner discovery runs concurrently (at most four calls per phase).
Every owner independently verifies identity/access and uses its own reader. Only
local reader construction is serialized to protect dynamic module initialization.
No authentication result or mutable reader is shared. Results are aggregated in
declared kind order, not response order. Late or failed results remain incomplete;
all request bindings are checked before discovery reads begin.

The batch preserves input ordering/indexes and continues independent supported
references within the existing 120-second budget. No remaining provider factory
starts once the budget is exhausted. Each reference has a 20-second discovery phase including owner
construction, followed by a separate 20-second exact-recheck phase. Both deadlines
are capped by the original batch deadline; a late discovery cannot gain more time
by entering recheck. No identity or principal checks are skipped. One malformed structural input fails
preflight before reads; an unsupported title literal affects that reference only.
There is no partial profile release and no change
to the explicit Course/number/ID path or native-file stage transitions. The caller
must classify technical references before this title-only entry; title text is
never heuristically reinterpreted as a number or vice versa.


### Shared Analysis catalog selection (local integration)

`recommendation_analysis.select` uses Learning Common `analysis_catalog`, extracted
from Assignment with compatibility wrappers. The selected workflow supplies its
Core query callback and verified identity. Two exact configured-folder reads must
agree on report name, owner and modification identity. Recommendations evidence
uses its own owner and input fingerprint; it never borrows Assignment's learning
item or selection privilege. The mapper retains this observation, and proposal
building rechecks its age, target and principal. Empty, denied, changed and stale
reads cannot establish selection. Existing name-only local mapping remains
compatible and does not acquire a catalog-access claim. Neither path establishes
report execution, Evaluate As security parity or complete audience membership.

After explicit choices, assemble every original indexed identity and call
`mapping_resources(selections, identities, scope, input_fingerprint)`. Retain its
`resources` and the same `resourceScope` in mapper evidence. A restart, expiry or
changed input requires rediscovery. `resolved_locally` never authorizes a write.

### Self-Paced search qualification

Self-Paced title discovery uses the Catalog owner's `self_paced_search.collect`
specialist index adapter, not public `learningItemTitle` equality filtering.
The latter is known to return false negatives for existing Draft/Active items.
Known Active/Draft fixture controls are optional owner diagnostics, not a prerequisite
for ordinary title discovery or selected-item verification. No control registry or
qualification envelope is required from the user or project.

The declared read-only specialist search uses `manageLearningCatalog` and
SPECIALIST security. It retains exact-title candidates and owner pagination,
type and status validation within the stricter federation deadline. Each selected
Self-Paced candidate is re-read by its public number finder and returned self link;
its indexed subtype must match both exact reads. Current access and review freshness remain required.
A zero indexed result means no match in this checked index scope, never proof
that an item does not exist. A user-confirmed existing item requires owner
diagnostics, not a demand to change its title. This route does not claim parity
with the native Recommendations Grow selector or grant write authority.

Legacy specialist results without Typev2 are provisional: Events also use
ORA_ELEARNING. Before adding a Self-Paced choice, issue its exact-number finder
against the public Self-Paced owner. Only a complete zero-row response excludes
that provisional candidate from this owner; failure or truncation is incomplete.
A positive owner row must preserve ID, number, exact title, status and subtype.
An explicit indexed Self-Paced identity missing from its owner is contradictory,
not an empty result. The selected candidate still receives a fresh finder and
independent returned-item read. This avoids presenting one Event twice without
collapsing legitimate cross-kind collisions by ID.

## Automatic Self-Paced qualification preparation

Use `prepare_and_capture_resources(project, scope, input_fingerprint, selections,
access_by_index=None, item_kinds=None)` for ordinary title intake. The scope must
come from the active project workflow; do not infer it from a catalog result.
The entry validates the entire batch and collects missing current access evidence,
then calls bounded federation and sealed resource handoff. It does not load a
control registry or run fixture probes. Do not construct an ad hoc resolver.
Exact identifiers and explicit Courses retain their existing routes.

Access denial, incomplete pagination, timeouts and identity changes remain blockers.
Complete duplicate results require user selection; complete no-match results describe
only the checked index scope. Preparation retains a separate total 120-second cap,
including identity reads; it does not extend discovery's phase or batch limits.
Optional owner control probes remain available under the
[owner diagnostic contract](../../../learning-catalog/manage-self-paced-learning/references/search-qualification-preparation.md).

### Accepted receipts and evidence age

Recording an already accepted Core load receipt retains the original query
evidence at the original baseline timestamp. Approval delay does not erase
the accepted operation or authorize replay. The binding retains the original
timestamps and reports whether the baseline was fresh at acceptance. Recovery
requires fresh scoped discovery and access evidence, the complete successful load diagnostics, and
independent exact configuration reads. Configuration matching still does not
establish creation provenance. This changes no Core session expiry or approval.


## Directs manager names

For every named Directs audience in a supported locally assessed profile, call
`recommendation_directs.prepare_and_capture_audiences(project, unit, scope)` at
REC-LOOKUPS. This is the ordinary conversational/workbook name route; do not ask
the user for an internal Fusion PersonId when they supplied a manager name.
Scope contains exact `environment`, `host`, `principal`, `runbook`, and
`task: CUSTOM_MANAGE_RECOMMENDATION_PROFILES`. The entry checks the active project's
Run Book and host, then the configured Core target. Each worker request verifies
the authenticated Fusion principal before and after the owner's GET.

The adapter delegates full-name and exact-ID lookup to Learning Audience's
`person_lookup` (`SharedPersonReads`, `lookup`, and `person_resolution` selection
rules). Its workersLov finder, fields, 20-page bound, primary-assignment/security
scope, literal equality and denied-versus-empty semantics remain unchanged.
A shared 120-second budget bounds the whole adapter batch, including principal
checks and exact rereads. It does not assert manager eligibility, effective
membership or expanded reports. Those remain their existing execution checks.

- A complete single exact DisplayName match is selected internally, followed by
  an independent exact PersonId read. Name, person number and returned identity
  fields must agree. A PersonNumber is never substituted for PersonId.
- Multiple exact people return `questions` with labeled candidates, names, person
  numbers, department, location and assignment status. Ask which manager the user
  means; do not ask them to obtain an internal ID or choose the first match.
  Keep `reviews` only in the active process. Pass the answer as
  `choices[index] = {label, version}` plus those original indexed `reviews`.
  The sealed review binds original profile input, audience index, target,
  principal and Run Book; changed/expired reviews require rediscovery. A selected
  person is reread by ID before release. Reviews expire after five minutes.
- No accessible exact match asks for a corrected name; it is not proof of global
  absence. Nonexact/fuzzy suggestions are not automatically selected.
- Auth, transport, incomplete coverage, changed identity or stale evidence returns
  `blockers`; never turn a technical failure into an internal-ID question.

On `resolved_locally`, merge the returned Directs `audiences` rows with the other
owner-resolved audience rows in original intake order before calling the existing
mapper. Do not release a partially resolved Directs batch. The rows use the
unchanged `{input, id, sourceType: ORA_DIRECTS, identityType: ManagerPersonId}`
shape. Existing explicit identifier validation remains on its original exact
owner-read path; do not infer that a digit-only name is a PersonId. Other audience
methods, supported profile combinations, resource lookup, duplicate handling,
Core immutable preview/approval and post-load checks are unchanged. Refresh
manager discovery/selection before preparation if the evidence expired.
