# Goal Management create/update routing

Use `scripts/goal_management_route_selector.py:select_route`. Supported mutations
use `core.data-loader`. Resolve the owning object and every requested field and
child before choosing a provider. Evaluate native HDL first, then FSCR HDL
if fresh evidence shows a native capability gap or a classified native failure
with confirmed non-submission. Review Period skips inapplicable native HDL.
Explicit FSCR selection remains subject to the same current checks.

Record a native pre-submission failure, including a timeout, as a failed attempt
with unknown capability. Continue internally through independent FSCR HDL
preflight. A failed FSCR attempt, or exhaustion after a recorded failure,
returns `LOADER_FAILED` with the attempt evidence. Proven capability gaps
without a failed attempt return `NO_SUPPORTED_MUTATION_ROUTE` when exhausted.
Preserve original source bytes and prepare a separate validated artifact for
the selected loader.

Explicit REST mutation requests and persisted recovery choices return
`DIRECT_REST_MUTATION_UNSUPPORTED`. Read/search, including read-only POST search,
and delegated FSM, ESS and Common workflows retain their owning routes.
Unknown or partial submissions require reconciliation before a new attempt.
Core's preview and approval remain required for every supported loader write.
Remaining REST payload helpers are offline validation contracts, not dispatch
routes. See [the execution boundary](rest-execution.md).

## Capability evidence

Use `mutation_route_capabilities.py:select_capability_route` with a trusted
owning-workflow context. Never accept capability assertions from a document.
The context contains `environment` (configured HTTPS origin without trailing
slash), `object` (canonical owner path such as `goal-plan/goal-plans`),
`operation` (create/update), full-scope `recordCount`, `dispatchState` equal to
`not_submitted`, `requirements` grouped by semantic component, and `candidates`.
Requirements must cover every requested writable field and child; validate the
same business values regardless of transport.

Discover candidates sequentially through Core Data Loader's declared metadata
reads and the owner's declared REST describe/reference reads. Do not infer an
object from pluralization or a file extension. For each candidate record:

- `freshRead: true`, `evidenceRef`, `state` (available/unavailable).
- Available: exact `businessObject`, reported `objectType` (validated against
  the native ADF_VO or FSCR ADF_REST contract under the compatibility rule below),
  `contractRef`, `operations`, `writableFields` by actual component, and
  `fieldMappings` by semantic component/field to `{section, attribute}`.
- Verify `keysVerified`, `relationshipsVerified`, and `concurrencyVerified`
  against the actual requested operation. Resolve required IDs and dependencies.
- Set `maxRecords` only from the verified loader execution bound.
- An unavailable candidate must have an evidenced reason: object_not_registered,
  operation_not_supported, unsupported_relationship, unsupported_concurrency,
  or unsupported_key. Missing fields are computed from mappings and metadata.

### Provider-specific schema compatibility

Use `goal_management_operation_contracts.py:provider_schema_evidence` on the
actual Core schemas and `validate_provider_metadata` for provider checks. Keep
`objectType` as reported; the expected native family `ADF_VO` is not a claim
that Fusion returned that value. A successfully retrieved native schema may
report an empty type. Accept that only with `providerSchemaEvidence` proving
the exact native root, strict UCM template, component hierarchy and requested
field/operation support. Missing or failed metadata reads are not this case.
Explicit conflicting types still block. FSCR requires `ADF_REST`.

The rule covers GoalPlan, the separate Goal/GoalPlanGoal template package, and
both Library Goal variants' ContentItem packages, including their declared
translation/relationship members. Reuse the existing native package profiles;
do not grant support to additional components merely advertised by a template.
Review Period remains FSCR-only. Parent and child payload fields and values
remain provider-specific. Other identity, reference, privilege and business
checks are unchanged; classification is not execution permission.

Supply the same stable evidence from every immutable `session.schemas` member
as `preconditions.capturedLoaderSchemas`. The existing guard compares it with
the selected candidate and refreshes the current metadata before approval.
Use this shared rule in host preparation; do not add project-specific
`schema.object_type == 'ADF_VO'` gates or manufacture that reported value.
Library Goal identity contracts carry the same evidence through their existing
resolver and native identity validator. Failure records preserve reported type
evidence separately from the expected provider family.

Core remains unchanged. Empty-type compatibility does not enable Core features
that require an explicit `ADF_VO`, including special workbook directives and
reference hints. Validate the actual source path and stop precisely if it needs
an unsupported feature. Do not mutate Core schemas to enable it. Past projects
and successful loads are not classification inputs.

Missing candidate evidence requests the next internal lookup. On any failed
attempt, the owning host calls `record_hdl_failure(context, provider,
failure_class=..., stage=..., evidence_ref=...)` and passes the returned context
back to `select_route` / `select_capability_route`. On owning-operation metadata
failure, `metadata_preflight_blocker(..., evidence_ref=...)` supplies the same
context in `capabilityContext`. Catch and classify Core failures at the owning
workflow boundary; do not change Core or retry the failed call there.

The host must supply a current `scopeFingerprint` (SHA-256 of the full canonical
business values and identities) and stable `operationId`. Retain current project,
Run Book/task and plan binding fields when present. Persist sanitized attempt
evidence and the returned context through the existing project services; do not
persist secrets or raw customer payloads. Rebuild business scope and dispatch
state on resume, validate the stored attempt binding, and refresh the provider
under evaluation. Never replay the first attempt merely to reconstruct history.

Failure evidence has `state: failed`, `freshRead: false`, `failureClass`, `stage`,
`evidenceRef`, `dispatchState: not_submitted`, and `attemptScope`. This is distinct
from unavailable capability. The next provider must independently pass all input,
identity, authorization, catalog, artifact and approval checks; a shared unresolved
prerequisite may prevent its submission too. Declined approval never authorizes
a replacement submission. Keep native/FSCR identities in internal diagnostics.

For submitted, unknown, failed or partial dispatch, reconcile the original request
and business records first. Confirm success or derive a fresh unapplied scope
before any new preview. Never reset an uncertain dispatch to not_submitted or
create another operation ID to escape its claim. If reconciliation is unresolved,
report status and wait; REST is not a bypass. A metadata failure before submission
is not a failed load and has no invented request ID. Review Period has no native
provider; the selector records it as not applicable and evaluates reviewPeriods.

For an omitted External ID on a successfully created native or FSCR HDL Library
Goal, the remaining scope is a separate narrow update under
`library-goal-identity.md`. Prepare it from confirmed load and fresh exact
read-back evidence. Retain the create provider when its current update contract
supports the field and key. A new Core preview and approval govern the update;
the original create approval and payload cannot be reused.

## FSCR loader execution

Core already supplies registered-object resolution, UCM schema validation,
source capture, Task Hook evaluation, preview, approval and submission. Reuse it.
For Goal Plans select exact `goalPlans`, validate type ADF_REST and
`METADATA|goalPlans`. Native `GoalPlan` and `GoalPlanTranslation` remain separate.
Validate all supplied FSCR child sections against current registered components.
Do not run the native `hdl_dat_preflight.py` on an FSCR source. Run the same owner
business rules through DESIGN and HDL_VALIDATE/HDL_READY (these historical node
names represent the loader handoff for both providers), then the loader guard.

Create maps to RestAction POST; update maps to PATCH with an exact existing key.
Preserve ADF_REST date strings. Exclude read-only audit/display/derived fields.
Resolve parent IDs before dependent stages when Core cannot bind a new parent's
child keys in one load. Each stage uses its normal approval and verification.
The four Goal Setting fields are supported only when the live FSCR template and
writable metadata advertise them; the supplied template is evidence to discover
this route, not permission to assume that a future registration supports it.

Pass `loaderCapabilityContext` and `loaderBusinessObject` in loader guard
preconditions, with the configured `serverUrl`, matching the Core-captured business object. Refresh evidence and
all business checks before approval. Keep volatile observation times outside the
stable precondition comparison; current read evidence must be real, not cached
assertions. Native routes retain the existing native validator.

## REST execution

Direct REST mutation execution is disabled. Existing payload and preview helpers
remain offline validators only. Neither capability evidence nor explicit REST
intent or an old approval authorizes a write. Use Core Data Loader's current
registered operation, immutable artifact preview and approval contract.

## User communication

State the verified loader outcome and the action needed to resolve the blocker.
Say “No load was submitted” only when evidence confirms that. For uncertain
submissions, reconcile status before continuing. Do not offer REST or ask the
user to bypass the failed provider. Retain exact Core approval payloads and
artifact filenames; keep provider diagnostics in sanitized evidence.

## FSCR registered template failure

For Library Goals, strict Core schema loading must resolve `libraryGoals` with
ADF_REST registration and actual METADATA sections. A COMMENT-only registered
DAT is an incomplete metadata blocker. Core sample generation may reconstruct
sections from live attributes; that does not repair the registered template and
must never authorize upload. Re-run strict `load_business_object_schema` with
attribute fallback disabled after any maintenance action.

Use the existing Core diagnostic/metadata workflow to identify the exact
registration and UCM content. The registered Business Object Attribute Update /
template-generation owner must regenerate the schema and its UCM binding. If no
supported maintenance execution route exists, report that workflow gap and the
exact object to its owner; do not replace UCM content, invent an action endpoint,
modify Core's parser, or substitute direct REST. Library Goals native identity
finalization remains a native route and is not an FSCR fallback trigger.
