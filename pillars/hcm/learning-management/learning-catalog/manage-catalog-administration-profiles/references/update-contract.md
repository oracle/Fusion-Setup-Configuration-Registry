# Sparse basic CAP updates through Data Loader

Before approval or execution, follow the mandatory [security prerequisite report](security-prerequisites.md). Apply this route’s existing readiness and assessment policy; known denials block, and unverified grants remain explicit. This report adds no execution route or approval authority.

This contract governs the loader route. For an explicitly selected shared REST basic-attribute
item update, use [shared REST batch update](batch-update-contract.md) instead.
That route has separate evidence and approval; it never bypasses or satisfies
this route's loader gates. Do not switch routes after an uncertain submission.

Scope: one existing profile, explicit nonempty replacement of description, name
and/or visibility. No identity, status, child, content-default, certificate or
reconciliation edits. No direct REST write; unchanged core owns authentication,
template validation, ZIP packaging, Task Hook, approval, UCM and submission.
Description, name, visibility in both directions, and combined basic-field updates
have passed the dated qualification live acceptance cases recorded below. Each new load
still requires current evidence, exact artifact approval and independent readback.
These results do not introduce a multi-profile update executor.

## Disposable description qualification

Following the user-authorized qualification policy revision on 2026-10-12,
`qualification.kind=disposable_description_patch` may prepare one description-only
PATCH on an explicitly designated disposable, active, nondefault, nonprovider CAP.
Use current verified registration/template, typed writable description metadata,
an exact complete baseline and the source-reviewed PATCH method/URL behavior in
operation-contract-evidence.md. This follows the communities distinction between
an assessed mapping and successful runtime acceptance; it does not claim deployed
adapter parity from a GET or Postman response.

For this bounded test only, identity and omission checks use `status=assessed`,
`loaderMappingVerified=false`, `unchangedIdentityPayload=unverified`, and
`absentFieldsPreserved=null`. Retain hashed project evidence for the disposable
designation and source assessment. No composite keys, name/visibility edits,
lifecycle changes, children, null clearing or general update cutover qualify.
All other checks, shared preflight, immutable ZIP and exact-load approval remain.
The preview must disclose the unverified adapter behavior. Verify terminal loader
success and compare the complete captured root baseline after the load. Failure,
missing coverage or drift is not acceptance; stop without automatic retry,
rollback or REST fallback. Record runtime acceptance only from that result.
The ordinary verified-evidence route below remains unchanged for general updates.
New preparations bind the active project's `config/cap-data-loader.properties`
through shared preflight and frozen submission, as root create already does.
A blank or unrelated shared Run Book default does not replace that project
binding. Older previews without a project run-config binding retain their
original submission protocol.

## Field and source interpretation

| Field | Supported basic-update interpretation |
|---|---|
| description | Explicit nonempty string, source maximum 4000 and tighter verified target maximum |
| name | Explicit nonempty string, source maximum 250; complete exact-name duplicate scan, excluding the same stable number |
| visibility | Verified lookup ORA_EVERYONE or ORA_CONTRIBUTORS, source maximum 30; verified non-system-default profile for an actual change |
| learningCatalogProfileNumber | Immutable lookup/staging identity, never a requested edit |
| status/destinationProfileId | Outside basic PATCH; follow the separate lifecycle contract and its qualification limits |
| processing/audit/system flags | Observations, not update inputs |
| priority/start/end and child/default/certificate fields | Not established basic-update contracts; unavailable here |

Live `updatable=true` alone is insufficient: require string type, `allowChanges=always`
and a verified maximum for each changed field. The number may advertise
updatable while retaining inCreate semantics. An old APEX all-Updatable=No
display is not more authoritative than typed current product metadata.
Omission means unchanged; null, blank, whitespace-only and DAT null markers are
not implemented clearing contracts. Reject pipes, control characters and
overlength values instead of rewriting user text. Preserve supplied Unicode.
Seeded default visibility is protected. Everyone permits catalog-manager
visibility, not contributor management access or learner enrollment.

Saved jkaribee_v2 evidence already contains a number-finder override removing
SysEffectiveDateBindVar; a wiki statement that it is absent conflicts with that
saved source. Do not prescribe adding it again or assume deployment parity.
Date-plus-number canonical URLs, EffectiveDated=Y and Effective-Of handling are
separate facts. A number-only GET is a useful check, never proof of loader PATCH
mapping. Never embed a date in the profile-number input as a workaround.
When the current canonical key is number-only, `observedDate` is null and the
execution-date policy is `server_current`; do not fabricate an ISO date solely
to satisfy an update evidence field. Composite keys still require an exact
observed ISO date matching the registered helper and URL.
For number-only loader preparation, bind the evidence to the published
`/learningCatalogProfiles/<learningCatalogProfileNumber>` PatchUrl, empty root
ObjectUserKeys and ExcludeInPayload, and a template without `dateValue`.
An item GET or direct REST PATCH does not establish that Data Loader emits a
sparse PATCH body or preserves omitted attributes; keep loader acceptance
unverified until the declared source/target evidence establishes that behavior.

## Read-only evidence and preparation

Registration reconciliation may use `cap_loader_registration.assess` with the
current shared loader schema and an attributed APEX metadata override. Its
`inspect_item_path` then uses the standard update inspector and one bounded
shared GET of the exact registered CAP item path, with an explicit ISO test
date. This is the selected read-only registration-qualification step; it accepts
no caller URL or transport. A number-only canonical key remains number-only,
even if the date-qualified probe succeeds. A failed probe blocks dependent
preparation; it does not select another write route. This probe does not prove
SQL execution, sparse PATCH, permissions, or asynchronous lifecycle protection.
An inherited contributor parent key is reported for regression qualification.

1. Resolve one complete accessible baseline using the supported read route.
   `cap_workflow.py inspect-update-contract --request-stdin` performs local
   readiness only; authorized `--execute-read` selects root describe, complete
   number equality lookup and bounded canonical/number-only item GET comparison.
   Use exact-number request shape and confirmed configured host/environment.
   This route does not grant write readiness. Known/unknown access remains explicit.
2. Establish current registration, downloaded live UCM template, mapped root
   attributes, explicit RestAction PATCH, omitted-field preservation and immutable
   number handling from attributable deployment/source evidence. Use the supported
   shared `load_business_object_schema` and read-only preflight, never an alternate
   downloader or private client. Require one verified registered mapping:
   `number_only`, or `registered_composite` with its exact relative PatchUrl,
   template-declared staging date field, type/format and payload exclusion,
   fixed ISO date, and canonical date-plus-number identity. Keep the actual
   profile number unchanged. A canonical GET alone is not loader-mapping proof.
   Missing PostUrl/PatchUrl in a resolver that does not expose those fields is
   unknown, not proof of an empty override. Use current registration-export or
   attributable deployment evidence; request external correction only when needed.
3. Retain core baseline number/name/description/status/visibility/system-default,
   plus other observable settings when available. Record unknowns, actual observed
   effective date and language. A rename needs complete accessible duplicates;
   absence is not tenant-global uniqueness. Privileges must assess update, not
   copy create or GET access. Shared enforcement assessment with no known denial
   is permitted; no separate administrator certificate or permission-probe write.
4. Use `cap_update_validation.validate_changes` to derive the exact sparse diff.
   No change returns no_op: no archive, approval or network request is needed.
   The evidence format is [cap-update-evidence.schema.json](../schemas/cap-update-evidence.schema.json).
   Every check has an attributed target-bound file reference/hash. A status flag
   or synthetic fixture is not proof. At preparation, validate freshness and the
   actual source fingerprint; do not synthesize facts to pass.
   Inspection retains raw `field_metadata` and supplies `typed_field_metadata`:
   only unambiguous positive decimal maxLength text becomes an integer;
   writable permissions are never coerced. Invalid lengths remain unavailable.
5. For a real change, stage one private transient DAT outside the repository/project through the current session route:
   `MERGE` root row with `RestAction=PATCH`, immutable number and only changed
   fields. Number-only PATCH requires `effectiveOf=RangeMode=UPDATE` and its
   verified template/helper mapping. Composite-key mappings retain their
   separately evidenced effective-context policy; do not infer it from
   EffectiveDated alone. Headers must
   match the real template. A verified registered_composite row also includes
   exactly its approved staging date, excluded from the business payload.
   `dateValue` and the canonical URL date stay ISO `yyyy-MM-dd`.
   `dateFieldFormat` describes DAT bytes: verified String helpers require
   `yyyy-MM-dd`; verified Date helpers require `yyyy/MM/dd`. Date values are
   derived deterministically from the same ISO key date. Verify the registered
   SQL DATE formatter converts the staged value back to ISO for the URL;
   a public DataType label alone does not establish deployed conversion.
   Changing helper type/format requires new evidence and preparation, never
   conversion or metadata refresh after approval. Legacy Date+ISO evidence is
   refused; number-only and verified String behavior are unchanged.
   No guessed executable examples are supplied here.
6. Start [current session route](../../references/session-import.md) and use `cap_update_session.evaluate` on the
   captured records with independently established current evidence. It preserves
   sparse PATCH semantics, exact target/Run Book binding and the compiled update
   rules. Missing evidence or no-op stops preparation. Do not use create rules.

## Exact approval and submission

Disclose old/new values, immutable identity, target, unchanged settings and the
mapping-specific effective-date policy. Sparse PATCH remains last-writer-wins;
no ETag or transactional snapshot guarantee is claimed. Core renders the exact
preview and owns approval and upload in that same live session. Send the approved
preview ID only after the actual workflow approval. Never restore a saved
file-based preview, call a retired submit helper or carry approval into another
session. Changed intent requires fresh validation. Registration changes are not
authorized by approval of a profile-data load.

There is no automatic uncertain-write retry. Preserve known external IDs, reconcile
actual load effects and use the current route for any separately authorized new
attempt. A receipt persistence failure must not be described as no effects.

## Verification requirements

On an authorized request to verify results, use shared `get_data_load_info`
for terminal status/counts and all prescribed error resources. Then complete an
exact-number read and `cap_update_validation.verify_readback`: exactly one
matching identity, changed values equal the approved input, other captured fields
unchanged. Missing observed coverage must remain explicit. Loader completion,
field readback and CAP processing completion are distinct. ORA_NEEDS_PROCESSING
is pending; unknown/null state is unverified, not success. Do not trigger reconcile
or cleanup. Never automatically retry an uncertain write.

## Number-only PATCH effective context

Number-only CAP PATCH preparation requires `effectiveOf=RangeMode=UPDATE`
and rejects its omission. Verify requested fields and preservation of unrelated
fields independently. Composite-key mappings retain their separately evidenced
effective-context policy.

## Historical artifact-bound offline completion assessment

This subsection describes retained old receipts only, not an executable submission route.

New successful `cap_update_submission.py` receipts include the approved preview hash, archive hash, environment, profile number and submission time. Preserve older receipts unchanged; they cannot pass the new artifact-bound assessment without separate reconciliation. Existing submission locks and single-attempt behavior remain authoritative.

`cap_update_completion.assess(retained=..., receipt=..., load_result=..., load_target=..., read_result=...)` consumes retained preparation and observations obtained through the selected shared status/read workflows. The CLI accepts the same object through `--request-stdin`. It performs no external calls. Only one correlated dataset with one loaded row, zero errors, complete error lookup and matching complete root readback can return `verified_observed_fields`. It reports missing/mismatched field names without copying values into diagnostics.

Caller-supplied observations are not independently authenticated by this offline helper. The orchestrator remains responsible for fresh observations from the declared workflows. Root equality does not establish causal exclusivity under concurrent writers, processing completion, persona access, preservation of unobserved settings, or retry authorization. Offline payload tests establish local sparse serialization only; live acceptance must be recorded separately in the active project.
