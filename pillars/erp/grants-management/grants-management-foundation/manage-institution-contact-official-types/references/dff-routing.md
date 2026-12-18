# Institution contact official type lookup-code DFF

## Identify the deployed fields

Use the institution contact official type [read-only resolvers](../ora-resource/ora_reference_lookups.md).
An input label such as `Lookup_DFF` must match one exact deployed writable
attribute. Resolve and disclose the API name, value shape and any applicable
context before forming the request. The resolved name is supplied as a key in
the nonempty `dff` object. Build no mapping from the display label alone.

Accept writable format-only text within the stricter of the API and segment
limits and validate required fields. Context-specific values use the resolved
context on a new code or the verified context on an existing child. Use the returned context list and subtype describe. A saved
`__FLEX_Context: null` permits selecting an enabled context. If the saved
field is missing, read the complete child before deciding. Preserve nonblank
contexts and omitted values. Blank or null clears, context switches, display
fields, protected identity keys and unsupported value-set contracts are blocked.

Bind metadata to the selected target and capture time. The planner envelope
contains `environment`, `captured_at`, `base` (deployed DFF describe),
`by_context` (describes keyed by enabled context code) and `contexts`
(the complete applicable context options, including the enabled flag and
lookup-values flexfield identity). Supply the applicable metadata through
`--dff-evidence`. Use the configured HTTPS origin for item link validation.

## Required fields on create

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

## Create with pending DFF values

1. Preflight all rows, including any base-only rows, using exact codes and fresh
   deployed evidence. Present the target, ordered exact REST base creates and
   resolved DFF values in `staged_create_preview`. Obtain one approval for
   the batch and retain `staged_create_preview_sha256` in the live approval
   context. Disclose possible partial saves.
2. Recheck the approved scope, parent, code absence and Meaning uniqueness
   before each approved POST. Replan the next row with fresh deployed metadata
   and require its POST and planned DFF values to match the approved preview.
   Use Apps Common Standard Lookups and the shared client. Each POST contains
   only the standard code fields. Independently read each saved code by its
   returned item link.
3. Verify every approved base against its independent item GET and a fresh
   complete collection. Refresh the deployed DFF evidence and expand
   `lookupsDFF` on the saved codes. The continuation uses the original request
   with `--snapshot -`, `--dff-evidence`, `--target-origin`,
   `--staged-create-preview`, `--approved-preview-sha256` and
   `--base-readback`. The latter is a target-bound envelope with
   `environment`, `captured_at` and `items` from the independent GETs.
   The original approved fingerprint and the complete set of base readbacks
   are required before any DFF PATCH proposal. Check that the refreshed
   metadata still resolves the same approved DFF values for every new row.
4. Require exactly one matching child per DFF target and its returned self
   link on the configured origin and expected lookup-code DFF resource.
   Send only approved changed values to that child using the shared REST client
   through Apps Common Lookups. Skip exact matches. Independently GET each
   changed child and verify the complete expanded collection and protected
   values.

## Standalone DFF update

Use `update_dff` for an existing exact code. Compare supplied standard fields
only as assertions. Read the expanded code and verified DFF child. Present the
exact changed fields, returned endpoint and target for approval. Check the
scope against fresh readback before submission. An exact match is a no-op.
Codes containing whitespace can be read and compared by exact identity.
DFF writes on those codes are outside the enabled workflow.

Request generation and verification use the ordinary task rules. Always use
the [Apps Common Standard Lookups contract](../../../../../../core/fusion-api/apps-common/lookups/references/standard-lookups.md)
for live preflight and the declared client. Do not construct a DFF child key or
send DFF fields in a lookup-code POST. If a child or deployed field cannot be
qualified, preserve the exact intended values and block that operation.

Stop after failed or uncertain saves or readbacks. Report verified base and
DFF state separately. A verified base with pending or failed DFF changes is
`PARTIALLY_CONFIGURED`. Reconcile through reads and use a new exact approval
for a correction. Never retry a mutation automatically or replay the base
create for a DFF-only failure.
