# DFF-aware execution

This is the task's execution contract for DFF-bearing requests. The ora-resource
graph validates the selected route and returns a proposal; the host executes
only the phase declared here using the public owning core CLI. No task script
implements authentication, HTTP, approval storage, or Loader internals.

## Intake and route

Map the user's actual intent into records with standard fields and an optional
nonempty `dff` object. Use exact deployed API names inside it. Resolve UI labels
such as Lookup_DFF and Context Segment against metadata: accept only a unique
writable match, disclose the mapping, and ask for ambiguity or missing values.
Do not use a keyword match alone. A request to preserve DFFs is not a change.
Apply the manifest's code-spacing decision and Display Sequence guidance on
every route. Carry approved_spaced_codes as top-level host intake metadata,
filtered to the rows retained in each FSM request. Never serialize that list as
a lookup field in REST bodies or native CSVs. A later DFF phase must retain the
same exact code decision; it is separate from mutation approval.
DFF and Context Segment writes on lookup codes containing spaces are currently
unsupported by this skill. This applies to a new
single-record REST request,
a spaced DFF-bearing row in a batch, and updates to existing spaced codes.
Explicit keep-spaces approval does not waive the capability limit. The planner
must stop the whole request before any base creation or submission when such a
write would be required; an exact existing-state no-op is still permitted.
Suggest an underscore-separated replacement for a new code and wait for the
user's decision. Preserve an existing code, retain DFF intent and report the
limitation instead of renaming, stripping fields or creating partial work.
A spaced row that requires no DFF change may still use the supported FSM phase,
including in a batch whose other rows have supported DFF changes.
For that base-only row, an authorized fresh successful native FSM setup-data
export plus complete parent/collection reads can supply independent standard-field
verification when the item URL is unusable. Require exact requested values and
preservation; retain export/process-log evidence. This alternative verifies no
DFF values and does not change the separate DFF-write availability boundary.

Use the manifest's short practical warning in the user-facing prompt; do not
include environment or testing details. The limit is specific to current skill
support, not an Oracle-wide ban on spaces. Controlled checks confirmed native
FSM base creation/export, but returned spaced-code links gave GET HTTP 404 and
global-DFF/context PATCH HTTP 405. The underscored control passed both PATCH
tests and independent readback. No alternative numeric ID or working returned
link for the spaced code was found. The
root cause remains unconfirmed: Oracle documents double-encoded special-character
keys from framework version 8, so double encoding alone is not a defect or a
reason to rewrite keys. See [framework key encoding](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Setting_the_REST_Framework_Version.html).
Do not use an FSM DFF column or another endpoint as a fallback. Remove this
capability hold only after a supported contract and controlled acceptance are
verified through the normal authoring/review workflow.

An unknown segment, vague DFF request, empty object or missing context is a
blocker, never permission to strip it and select FSM.

For example, after live metadata confirms the mapping:

```json
{"operation":"create","records":[{"LookupCode":"EXAMPLE_SRC","Meaning":"Example source","dff":{"lookupDff":"EXAMPLE","__FLEX_Context":"EXAMPLE_CTX"}}]}
```

These are synthetic examples, not configured defaults. Never hardcode the
experimental context or segment names as universal Fusion fields.

Use `create` for absent records or complete exact no-ops. Use `update_dff` only
when the user asks to change DFF values on existing records; standard inputs
become equality assertions and are never PATCHed. Use `validate` for a create
proposal without any write. Omitted DFF fields are untouched on existing rows.
Null/blank clears, standard-field updates, deletion and context deployment are
outside this scope. Selecting a context on a blank record or retaining its
current context is supported; switching an existing nonblank context is held
until a separate cross-context preservation contract is verified. One invalid row blocks every phase before any mutation.

The original row count selects REST for one DFF-bearing record or
FSM_THEN_REST for two or more records with any DFF intent. No DFF intent means
FSM even for one row. All-existing DFF updates skip FSM because no creation is
needed; a batch still records its original route and skip reason.

## Metadata and current state

Use the exact resolvers in ora_reference_lookups.md, through
core.fusion-api.rest-api-client with REST-Framework-Version: 9. Bind every read
to the selected environment, project, task and capture time. Fully paginate the
code/DFF state and context options. The host must establish evidence freshness,
source authority, configured origin, read/maintenance privileges and active
Run Book/task binding; an offline planner cannot authenticate those facts.

Acquire the default deployed lookupsDFF describe and the polymorphic describe
for each requested/current context. Follow actual returned schema references
and context LOV links, not guessed context URLs or made-up opaque keys. Check
enabled context, API name, writable flag, type, required status, value-set
validation and the stricter configured segment length. Never send identity or
display-only fields. Resolve all prospective new-record DFFs before FSM starts.

The deterministic planner supports writable format-only text segments and
enabled context selection. Other types or value-set contracts stop with the
specific unsupported field; a live LOV must not be treated as free text.
Context-specific fields require an explicitly requested context for new rows
or a verified current context for existing rows. Required fields for a new or
changed context must be supplied; do not reuse an old context's hidden values.
Selecting a previously blank context can expose server-managed null fields: compare observed schema
changes and retain all unrelated stored values, rather than assuming a clear.

`scripts/plan_request.py --request ... --snapshot ... --dff-evidence ...
--environment ... --project-id ... --dry-run` prints an offline proposal only.
All input paths must be in the selected project's artifacts/baselines.
Snapshot uses the FSM helper's target-bound parent/items/capture envelope, with
each existing code's complete expanded lookupsDFF collection. DFF evidence is:

```text
environment, captured_at,
base: actual default lookupsDFF describe object (attributes, properties, ...),
by_context: {exact context code: actual polymorphic describe object},
contexts: actual complete context LOV collection (items, hasMore=false, ...)
```

Do not manufacture attributes or replace metadata with a custom permissive
schema. `fsm_request` is a derived standard-field business input, not a Loader
capture. Preserve the original DFF intent and association by exact LookupCode.
The planner's pending DFF entries have no executable endpoint or approval.

## Single-record REST execution

Require the routed project gates, full rule validation and fresh protected
baseline. Display the target, exact code, method, full request body and effects,
then obtain explicit approval immediately before submission. Authoring approval
or a previous FSM/DFF experiment does not approve a new setup write.

For an absent code, first POST only standard fields to the declared lookupCodes
collection. Never include nested `lookupsDFF` or a DFF value in this POST. Keep ISO
dates and integer precision; default EnabledFlag Y only for an absent code.
Save/commit the base, then independently read its returned item and the complete
collection to verify the exact code, standard fields and baseline preservation.
A POST response alone is not this verification gate.

Retain `pending_dff_after_verified_base` as non-executable intent. Only after base
verification, refresh deployed DFF metadata and actual DFF state, resolve the
returned DFF item self link, and plan the retained values with explicit
`operation=update_dff`. Obtain separate exact approval for that PATCH phase.
Do not guess a child key or emit a speculative PATCH before the saved base is
observed. Report PARTIALLY_CONFIGURED until all requested DFF values are verified.
Never send parent controls, audit attributes, translations or Upsert-Mode:true.
A failed or uncertain base create stops the DFF phase; never replay the create.
This staged sequence is the chosen route, not an error fallback.

For `update_dff` use a minimal PATCH containing only changed, validated DFF
fields on the exact existing DFF item self link returned by Fusion. Require one
item; zero or many is a blocker. Do not construct the composite key, PATCH the
lookup-code parent, or send unrequested fields. A complete matching request is
ALREADY_CONFIGURED with no approval or write. Under create, an existing code
with differing DFF values is a conflict, not an implicit DFF update.

Delegate through `core.fusion-api.apps-common.lookups` and its standard-lookup
workflow, using `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py`
using its documented --method, --body-file, --header and --output options.
Read that skill and its standard Fusion REST instructions first. Let it bind
the configured HTTPS origin and private OAuth cache. Do not import its functions
or implement a task HTTP executor. Submit each approved operation once.

## Multi-record FSM then REST

Prevalidate every standard and DFF input, metadata requirement, conflict and
preservation baseline first. Prepare only absent standard rows through the
unchanged FSM helper. Keep all native members, headers, parent and metadata
unchanged. Evaluate Loader-captured native rows against this explicitly
projected FSM business input, while retaining the full DFF request separately.
Do not waive unsupported-column checks or inject DFF values into the CSV.

Use the owning Loader preview and approval once. Return its accepted-initiation
response as required; retain pending DFF intent and a resume stage. On a later
status/continue request, use the owning status helper and ProcessLog, then verify
every created base row and baseline preservation. Acceptance alone must never
trigger DFF PATCHes. A failed, partial or uncertain FSM phase stops all DFF writes
until the actual state has been reconciled; never automatically rerun the ZIP.

After verified creation, refresh metadata and full DFF state, resolve each actual
returned DFF item link, and rebuild minimal PATCH proposals for the retained
desired values. Reuse the planner with explicit `operation=update_dff` and the
DFF-bearing records only; retain the original top-level route/count in the run
record even if this phase's planner labels its smaller selection REST. This is
the approved workflow's separate DFF phase,
not a conversion of the original create into a standard-field update. Refresh
the baseline to include all newly created rows. No-op DFFs require no PATCH.
Show the exact environment, codes, before/after values and bodies for this
separate REST phase and obtain explicit approval. Loader approval covers the
FSM phase only. Submit each DFF PATCH once, recording individual outcomes.

## Verification and recovery

Use independent item GETs and a fresh complete collection with expanded DFFs.
Persist the actual sanitized observations and field presence, not just computed
success flags. A later conflicting readback invalidates an earlier success claim;
retain both observations, stop writes and report the discrepancy. For UI acceptance,
save and verify the base before entering DFFs, and reopen the task after backend
changes before any later UI Save; a stale UI view is not a current baseline.
Require all requested standard values and DFF values, one code and one DFF item
per identity, unchanged parent controls and unchanged unrequested business/DFF
values on every existing row. Report omitted new fields as actually observed.
Keep context code and its display value distinct; write only the code.

Record base_state and dff_state separately per code. HTTP success or FSM success
alone is not complete business success. Report PARTIALLY_CONFIGURED when base
creation succeeded but DFF work failed or remains pending. On timeout, lost
response or persistence failure, mark the affected step UNKNOWN and stop writes;
reconcile through reads before considering a newly approved correction. Never
replay create after a DFF failure, promise atomic batch rollback, clear values,
delete fixtures, fall back between REST/FSM, or silently call a partial run done.
No automatic mutation retry. Preserve errors and known external identifiers.

Keep exports and source snapshots in the untracked project workspace under
repository policy. Persist business intent, sanitized per-step outcome and
verification references, not credentials, private Loader captures or replayable
approval material. Live opaque links/ETags belong to runtime memory; resolve
them fresh on resume. No source changes to core/shared services are needed.

## Source and acceptance limits

Latest public Applications Common root resolved to 26D on 2026-11-10.
[Standard lookup code operations](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf.html)
document collection POST and item reads;
[Create a lookup code](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-post.html)
documents collection POST (this workflow deliberately omits its optional nested DFF array);
[DFF operations](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf-lookups-dff.html)
document item PATCH. Target describes are authoritative for deployed segments.

For production use, follow the staged REST and combined FSM/REST workflows
defined above, including base-record verification, separate DFF updates, no-op
handling and preservation checks. The manifest's controlled sandbox acceptance
gate remains a prerequisite for production rollout; assess applicable completed
acceptance evidence against the supported scope. Support remains limited to the
field types and operations explicitly declared by this skill.
