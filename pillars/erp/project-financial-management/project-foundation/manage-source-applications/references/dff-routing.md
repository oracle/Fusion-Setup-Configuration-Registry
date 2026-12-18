# DFF-aware execution

This is the DFF validation contract for new codes and explicit DFF requests.
The ora-resource graph validates the selected route and returns a proposal.
The host executes the declared steps using the public owning core CLI. No task script
implements authentication, HTTP or approval storage.

## Intake and route

Map the user's actual intent into records with standard fields and an optional
nonempty `dff` object. Use exact deployed API names inside it. Resolve UI labels
such as Lookup_DFF and Context Segment against metadata: accept only a unique
writable match, disclose the mapping, and ask for ambiguity or missing values.
Do not use a keyword match alone. A request to preserve DFFs is not a change.
Apply the manifest's code and Display Sequence rules. A new code with whitespace
blocks the entire request. Suggest an underscore-separated replacement and wait
for its confirmation. Existing spaced codes can be compared by exact identity
for a read-only no-op. Any DFF or context change on an existing spaced code
blocks the entire request. Do not alter saved identifiers or discard DFF intent.

Controlled checks observed GET HTTP 404 and DFF PATCH HTTP 405 on returned
spaced-code links. The underscored control passed PATCH and independent readback.
An unknown segment, vague DFF request, empty object or missing context requires
resolution before any write proposal.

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

Use Apps Common Lookups REST for single and bulk creates and explicit DFF
updates on existing codes. The task has one write route.

## Metadata and current state

Use the exact resolvers in ora_reference_lookups.md. Apps Common Lookups owns
Standard Lookup reads and preflight and selects the shared REST client with
REST-Framework-Version: 9. Bind every read
to the selected environment, project, task and capture time. Fully paginate the
code/DFF state and context options. The host must establish evidence freshness,
source authority, configured origin, read/maintenance privileges and active
Run Book/task binding; an offline planner cannot authenticate those facts.

Acquire the default deployed lookupsDFF describe and the polymorphic describe
for each applicable requested, saved or deployed default context. Use the
returned schema references and context LOV links. Check
enabled context, API name, writable flag, type, required status, value-set
validation and the stricter configured segment length. Never send identity or
display-only fields. Resolve every requested DFF value before proposing a base create.

The deterministic planner supports writable format-only text segments and
enabled context selection. Other types or value-set contracts stop with the
specific unsupported field; a live LOV must not be treated as free text.
Context-specific fields use the resolved context for new rows or a verified
context for existing rows. When assigning a context, do not reuse an old
context's hidden values.

Before proposing any new lookup code, acquire the selected target's deployed
base DFF describe. Use it across the batch and check each absent code, including
rows without an explicit DFF request. For global and applicable context-specific
segments, check both `mandatory` and `FND_ACFF_IsRequired`. Use an enabled
explicit context, or an enabled context established by a concrete deployed
default, and verify its matching describe. Ask for the missing field on the
exact code and hold all creates in the request if a required value is missing
or cannot be validated. A concrete deployed default may supply a required
value if it passes the same validation. Show any DFF values derived this way
in the staged approval preview. If the request resolves to no DFF writes, use
the ordinary create workflow.

Setting context on a saved item requires the actual `__FLEX_Context` field.
An explicit JSON null confirms that the context is blank. An exact match
preserves the current context. A missing field requires a complete item read.
If it is still missing, stop the context assignment. Apply this check after a
new base is saved as well as on a standalone update. Selecting a blank context
can expose server-managed null fields. Compare observed schema changes and
retain unrelated stored values.

`scripts/plan_request.py --request ... --snapshot ... --dff-evidence ...
--environment ... --project-id ... --dry-run` prints an offline proposal only.
All input paths must be in the selected project's artifacts/baselines.
The target-bound snapshot supplies parent, items and captured_at, with
complete expanded lookupsDFF children for codes with DFF intent. For a PATCH
proposal, call the planner with `--snapshot - --target-origin <configured HTTPS origin>`.
Pass the target-bound snapshot containing the live Apps Common response through
standard input. Capture the planner's output privately in the running workflow
and use the returned DFF endpoint for the approved PATCH. Persist only sanitized
business values, code identities and verification results. Apply this handoff
to both staged creates and standalone existing-code DFF updates. DFF evidence is:

```text
environment, captured_at,
base: actual default lookupsDFF describe object (attributes, properties, ...),
by_context: {exact context code: actual polymorphic describe object},
contexts: actual complete context LOV collection (items, hasMore=false, ...)
```

Use actual deployed attributes and preserve DFF intent by exact LookupCode.
The planner's pending DFF entries have no executable endpoint or approval.

## Staged REST execution for single and batch creates

Require the routed project gates, full rule validation and fresh protected
baseline. For a REST create with pending DFF values, present one
`staged_create_preview` and obtain explicit approval immediately before
starting execution. Name the configured environment, project and exact
`PJF_PM_PRODUCT_CODE` codes. Show the POST endpoint and body for each absent
code in `base_creates`. Show the exact DFF field/value pairs for each child in
`dff_updates`. Explain that all base saves must be independently verified
before PATCH, each PATCH uses the child link returned by Fusion, and only
changed approved values are sent. Disclose that successful writes can remain
saved if later work stops. When the user approves, retain the planner's
`staged_create_preview_sha256` in the active approval context with the exact
project, environment and task. The fingerprint binds the full approved preview
and does not grant approval by itself.

POST standard fields for the absent codes in preview order through Apps Common
Lookups. Use one POST per code and omit nested `lookupsDFF`. Keep ISO dates and
integer precision; default EnabledFlag Y only for an absent code. Keep the
original scope and check absence and Meaning uniqueness before each POST.
Replan the next row with fresh metadata. Require its POST and planned DFF
values to match the approved preview, then independently GET each saved item
using its returned link. Stop on conflict or any failed, uncertain or mismatched
save. After all POSTs, read the complete
collection to verify the exact codes, standard fields and baseline preservation.
A POST response alone is insufficient.

Retain `pending_dff_after_verified_base` as non-executable intent. After
independent base verification, refresh deployed DFF metadata and read the
lookupsDFF items and self links through Apps Common. For the continuation use
the original request, fresh snapshot via `--snapshot -`, DFF metadata and
`--staged-create-preview ... --base-readback ... --approved-preview-sha256 ...`.
Supply the fingerprint retained when the user approved the full preview.
Validate it against the continuation preview and confirm the refreshed
metadata still resolves the same approved DFF values for every new row.
Pass a target-bound `{environment, captured_at, items}` envelope with sanitized
standard fields from one independent base item GET per approved POST. The
planner checks all approved standard fields, including defaults, in both item
and collection reads before deriving the `update_dff` proposals. The host
verifies source and freshness, baseline preservation and live approval.

Verify every proposed DFF item belongs to its saved code and each self link is
on the configured HTTPS origin before sending any PATCH. Submit at most one PATCH
per code, containing only approved field/value pairs that differ from current
state. Verify and skip already matching values. Continue under the same active
approval while the changes match its scope. Stop if a base write was
unsuccessful or uncertain, either read disagrees, an exact child cannot be
established, or the approval is lost or out of scope. Stop on the first failed
or uncertain PATCH and reconcile saved state before any newly approved correction.
Never guess a child key, send a speculative PATCH, replay the create, or send
parent controls, audit attributes, translations or Upsert-Mode:true. Report
PARTIALLY_CONFIGURED when the base is verified but requested DFF values remain
unverified.

For `update_dff` use a minimal PATCH containing only changed, validated DFF
fields on the exact existing DFF item self link returned by Fusion. Require one
item; zero or many is a blocker. Do not construct the composite key, PATCH the
lookup-code parent, or send unrequested fields. For a standalone update to an
existing code, display the exact target, endpoint and PATCH body and obtain
explicit approval immediately before submission. A complete matching request is
ALREADY_CONFIGURED with no approval or write. Under create, an existing code
with differing DFF values is a conflict, not an implicit DFF update.

Delegate through `core.fusion-api.apps-common.lookups` and its standard-lookup
workflow, using `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py`
using its documented --method, --body-file, --header and --output options.
Read that skill and its standard Fusion REST instructions first. Let it bind
the configured HTTPS origin and private OAuth cache. Do not import its functions
or implement a task HTTP executor. Submit each approved operation once.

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

Record base_state and dff_state separately per code. Business success requires independent saved-state verification. Report PARTIALLY_CONFIGURED when base
creation succeeded but DFF work failed or remains pending. On timeout, lost
response or persistence failure, mark the affected step UNKNOWN and stop writes;
reconcile through reads before considering a newly approved correction. Never
replay create after a DFF failure, promise atomic batch rollback, clear values,
delete fixtures or silently call a partial run done.
No automatic mutation retry. Preserve errors and known external identifiers.

Keep source snapshots in the untracked project workspace. Persist business intent, sanitized per-step outcomes and verification references. Live opaque links/ETags belong to runtime memory; resolve
them fresh on resume. No source changes to core/shared services are needed.

## Source and acceptance limits

Latest public Applications Common root resolved to 26D on 2026-11-10.
[Standard lookup code operations](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf.html)
document collection POST and item reads;
[Create a lookup code](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-post.html)
documents collection POST (this workflow deliberately omits its optional nested DFF array);
[DFF operations](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf-lookups-dff.html)
document item PATCH. Target describes are authoritative for deployed segments.

For production use, follow the staged REST workflow, including base-record verification, DFF readback, no-op handling and preservation checks. The manifest's controlled sandbox acceptance
gate remains a prerequisite for production rollout; assess applicable completed
acceptance evidence against the supported scope. Support remains limited to the
field types and operations explicitly declared by this skill.
