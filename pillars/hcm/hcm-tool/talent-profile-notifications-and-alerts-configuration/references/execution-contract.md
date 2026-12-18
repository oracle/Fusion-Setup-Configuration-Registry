# Execution contract

Read only for live inspection, implementation, or continuation. The local rule
registry and six Ora Resource files remain the executable rule sources.

## Authenticated Preflight

Run this section only for `inspect_current_settings` or `implementation`.
Guidance, blank-template, and draft-questionnaire requests never reach it.

Resolve the target only from the active
`core.auth.fusion-oauth-authentication` context. Use its `environment` and
`restBaseUrl` values together; do not select a host from user content, an
uploaded file, documentation, prior conversation, or a project artifact. If
the authenticated context is missing, malformed, or conflicts with the
selected project, stop with login or environment-configuration guidance.

Skip the auxiliary REST capability probe on normal inspection and implementation
FSM paths. Only when separately requested for diagnostics, route one bounded check through
`core.fusion-api.rest-api-client`:

```text
GET /hcmRestApi/resources/11.13.18.05/talentNotifications
    ?onlyData=true
    &limit=1
timeout: 60 seconds
```

Use the authenticated context's `restBaseUrl`; never hard-code or accept a
different host. HTTP 200 with a JSON collection whose `items` value is an
array proves read capability, including when that array is empty. The bounded
response may contain zero or one item. It must not supply candidates, provider
identities, current state, package rows, or readback evidence.

The owning REST client may refresh rejected cached authentication once. A
diagnostic failure retains one distinct advisory reason code:

- final HTTP 401: `rest_capability_unauthenticated`;
- final HTTP 403: `rest_capability_forbidden`;
- HTTP 404: `rest_capability_unavailable`;
- request timeout: `rest_capability_timeout`;
- transport failure: `rest_capability_transport_failure`;
- any other non-200 response: `rest_capability_http_failure`;
- invalid JSON or collection shape: `rest_capability_malformed_response`.

Record these optional diagnostic failures as advisory and continue normal FSM
with its own required authentication and authorization checks. They do not prove
FSM access or supply notification evidence. Do not substitute a browser, direct
HTTP client, another endpoint, or a different environment.

`11.13.18.05` is an Oracle REST API resource version, not a Fusion quarterly
release. Never derive a quarterly release such as `26C` from that version, a
hostname, documentation, the current date, a catalog path, or prior
conversation. Quarterly release is optional audit metadata. Record it only
when an explicit quarterly-release field is already supplied by the
authenticated FDOS context or validated same-environment FSM metadata; retain
its source and timestamp. Omit both the value and its source when unavailable.
Conflicting trusted values are an evidence mismatch and must not be resolved
by asking the user for a release.


## Normalized Request Row

Persist for every accepted implementation row (inspection records inventory
and provenance without a requested state):

- source file or direct-conversation reference and row/page location;
- original supplied identity or business-intent text;
- source kind: `identifier`, `label`, or `business_intent`;
- explicit requested `NotifEnabled` as `Y` or `N`;
- resolved provider identifier, identifier field, and `NotifLabel`;
- provider key status;
- mapping or candidate-confirmation evidence;
- FSM scope disposition and exact exported product-scope evidence;
- current value, changed/no-change disposition, and export fingerprint.

Identical duplicates consolidate with all source locations. Conflicting
duplicates block the complete set. A corrected row resumes the same run and
does not discard unrelated confirmed rows.


## Profile Management FSM Scope

Before identity or semantic resolution, partition every row in the fresh
validated current export by the row's exact `ProductCode` value:

- `ProductCode=HRT`: eligible Profile Management FSM row;
- any other nonblank product code: exported but out of scope;
- missing or ambiguous product scope for a selected row: invalid evidence.

Apply matching, candidate discovery, comparison, packaging, and readback only
to the eligible partition. This is a dynamic provider rule: do not embed the
currently observed names or count, and automatically admit a future exported
row when its exact `ProductCode` is `HRT`.

Never infer scope from a notification-code prefix, label, description,
business intent, or user-supplied tab name. The unfiltered export may be used
only after eligible resolution fails to diagnose an exact identity that exists
solely under another product code; it must never supply a candidate or package
row.

Return `validation_failed` with:

- `reason=out_of_scope_notification` when an exact identity matches only an
  exported non-HRT row, including HRA or HRR rows;
- `reason=unsupported_by_current_fsm_provider` when no row in the current FSM
  export establishes the requested identity;
- an evidence error when a selected row has blank, conflicting, or ambiguous
  product scope.

If any requested row is unsupported, out of scope, or has invalid scope
evidence, fail the complete configuration set before preview or package
preparation. Do not partially process otherwise eligible rows.


## Provider Identity Contract

For each confirmed row, use a nonblank unique `NotifId` as the execution and
readback identifier when the provider supplies it. When `NotifId` is blank,
use the same row's nonblank unique `NotifName` provisionally and record
`provider_key_status=provisional_notifname`. Record that `NotifId` is unavailable
internally and disclose the fallback in the technical approval preview. Routine
inventory output uses business names; provide identifier details on request.

Fail closed if the selected provider identifier is blank, duplicated, missing
from a later export, changes before preview or readback, or no longer resolves
to an exact `ProductCode=HRT` row. `NotifLabel` remains the business-facing
delivered name and is not substituted for an ambiguous provider key.


## Authoritative FSM Evidence

For `HRT_MANAGE_TALENT_NOTIFICATIONS`, reuse a validated native template with
correct task, target provenance, members, metadata, headers, and hash. Template
age alone is advisory. Export a template only when required metadata is missing
or invalid. Obtain required fresh current-state and post-import exports through
`shared.setup-export.task-level-export` and validate all evidence with
`shared.validation.setup-data-validator`. Current business-state evidence used for
inspection, identity, or row preservation must still be fresh. Do not export solely
for duplicate detection. Apply the parent's preparation and existing-record policies.

The current export must contain these required identity/state fields in any order; retain every additional server-exported column and its native bytes:

```text
NotifName, ViewInstanceName, GroupingKey, Description, NotifEnabled,
NotifLabel, ProductCode, NotifId
```

Validate the authenticated target, task identity, catalog flags, ZIP
integrity, every required member, FSM metadata, header order, encoding, BOM
state, quoting, native line endings, export time, and fingerprint. If trusted
FSM metadata explicitly supplies a quarterly release, record it with its
source and require any other trusted release value in the run to agree. Its
absence is valid and never blocks processing.

Do not substitute direct REST, HDL, browser automation, a provider API, or a
task-local adapter. The declared bounded REST GET is optional diagnostic capability
evidence only; it is never a runtime discovery, persistence, or readback
source for this skill.


## Minimal FSM Upsert Contract

Oracle FSM setup import is additive/updating: a package record absent from the
target can be created when that setup business object supports creation;
identical records are ignored; differing records are updated; target records
omitted from the package remain unchanged and are not deleted.

This skill remains update-only for existing delivered notifications. Every
selected notification must resolve in the fresh target export; it must never
invent or create a new notification definition.

For every approved selected `ProductCode=HRT` row:

1. Preserve the complete raw export row, including additional server columns.
2. Compare only `NotifEnabled` with the requested `Y` or `N`.
3. Keep an already-matching row in the business preview but omit it from the
   import CSV.
4. For a changed row, preserve the serialized value of the other seven fields,
   including blanks and quoting, and replace only `NotifEnabled`.

Build one minimal package from the fresh export contract:

- retain `ASM_SETUP_CSV_METADATA.xml` unchanged;
- retain every required CSV member and its exact header and column order;
- include only approved changed rows in the applicable CSV;
- keep any required unused CSV member header-only rather than deleting it;
- preserve member names, row order among included rows, encoding, BOM state,
  quoting rules, and native line endings;
- do not include unrelated export rows as transport context;
- document omitted target rows as unchanged, never disabled or deleted.

When all selected rows already match, return `exact_match_no_change` without a
package, approval request, or import. For a package, record baseline export,
member inventory, header-only members, changed identities, omitted exact-match
rows, package row counts, and the final SHA-256.


## Approval Preview Evidence

Pass the existing technical evidence to the authoritative Data Loader preview:

- original source intent, resolved labels/provider keys and fallback status,
  and mapping or selection confirmations;
- current/requested states, changed and already-matching rows, validation
  results, eligible/excluded scope, and the single enabled-state channel model;
- changed package rows, omitted exact matches, required header-only members,
  archive fingerprint, and mandatory task evidence;
- notification-delivery verification not performed by this configuration flow, and the explicit
  Alerts Composer handoff status.

Any input, scope, key, export, selection, member, or archive change invalidates
the preview and its approval. Never reconstruct Task Hook envelopes or rewrite
the required Data Loader report. The local helper does not approve submission.


## Resumable Readback

Apply [status continuation](../../profile-types-and-content-section-configuration/references/status-continuation.md)
after accepted submission: the pillar automatically checks the same request every
30 seconds for up to 1800 seconds, with submission-only and stop options. Core
submission returns its unchanged receipt. A terminal registry result ends that
Core invocation, not the pillar's authorized monitoring window. Never resubmit,
reset a deadline, or treat job success as verified configuration. Readback exports
require their existing separate authorization.

Continue with the same `project_id` and `run_id`; do not re-enter requirements.

1. Verify continuation and approved archive fingerprints.
2. Ask `core.data-loader` for the existing load status. If active, retain
   `pending_readback` and continue only within the authorized monitoring window.
   A monitoring deadline or user stop preserves the last status and offers the
   linked policy's next-check choices; it does not prove load failure. A failed or
   uncertain load returns `readback_failed` without replay. Inspect the required
   FSM result/log evidence before reporting import success.
3. After successful completion and separate readback authorization, obtain and validate a fresh current export and
   partition it again by exact exported product scope.
4. Resolve the same provider identifiers to exactly one `ProductCode=HRT` row
   and compare saved `NotifEnabled` with the approved values.
5. Return `verified` only when every requested row matches. Otherwise return
   `readback_failed` with discrepancies and do not auto-correct.


## Alerts Composer Boundary

Enablement does not imply alert customization. Record recipients, channels,
conditions, message or template content, schedules, and timing only when the
user explicitly supplies them; never infer them from notification intent.

Use these handoff states:

- `not_requested`: no Alerts Composer requirement was supplied;
- `ready_for_handoff`: `hcm.hcm-tool.alert` exists and the structured handoff
  can be routed;
- `deferred`: the requirement is retained because Alert Foundation is absent
  or unavailable.

The handoff contains local source references, original intent, resolved
notification context, explicitly supplied alert requirements, notification
execution status, open questions, and evidence references. This skill never
executes Alerts Composer or reports it configured. A deferred handoff does not
block supported Talent Notifications enablement.


## Durable Project Record

Require this record for live inspection and implementation. Guidance-only,
blank-template, and conversational draft-questionnaire responses do not require
a project or create an implementation run.

Persist each live inspection or implementation run below:

```text
project/{project_id}/artifacts/pillars/hcm/hcm-tool/
  talent-profile-notifications-and-alerts-configuration/runs/{run_id}/
```

Use immutable or append-only artifacts for run state, sources, normalized rows,
candidate and mapping evidence, provider identities, exports, validations,
comparisons, preserved rows, package manifest, permitted execution references,
readback, alert handoff, final summary, and token usage. Core's submission preview
and approval state remain only in the live Data Loader session; do not serialize
them or recreate approval from local review artifacts. Never persist secrets,
tokens, authorization headers, or unnecessary sensitive customer data.


## Error and Retry Discipline

Classify failures as `input_validation`, `catalog_or_metadata_mismatch`,
`auth_expired_or_invalid`, `authorization_or_privilege`,
`transport_or_environment`, `fusion_api_error`, `process_timeout`,
`process_failed`, `artifact_persistence`, or `approval_blocker`.

The owning REST client may refresh rejected cached authentication once; do not
otherwise retry the optional diagnostic automatically; its failure is advisory for FSM. Never retry an import without an
idempotency guarantee and new explicit approval, and never retry an uncertain
result. Preserve sanitized evidence and one safe next step.


## Source Boundary

The effective task catalog, Talent Profile Notifications requirements, approved HCM foundation baseline,
fresh target exports, and current Oracle FSM documentation define the source
boundary. Oracle documents upsert and non-deletion behavior for omitted setup
records. The baseline still describes separate worklist/email enablement, but
the live export and documented notification-field contract establish one `NotifEnabled`
field; record this mismatch without editing the baseline.

The fresh target export is the sole runtime scope authority. The source-backed
Talent Notifications GET is authorized only as an explicitly requested bounded
capability diagnostic, never a mandatory FSM prerequisite. Retain only its sanitized status/count receipt, not returned notification
records. It cannot drive discovery, execution, or readback.
Other Talent Notifications product scopes are outside V1 even when the same
setup page displays them.

Reference basis, checked 2026-10-08:

- [Oracle FSM guide, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/index.html)
  is the current available guide entry point. Prefer its current topics when
  available; this reference version does not identify the target environment's release.
- [Setup data update rules](https://docs.oracle.com/en/cloud/saas/applications-common/26b/oafsm/key-information-about-setup-data-export-and-import-processes.html)
  document updates, unchanged identical records, and unchanged omitted records.
  This readable 26B topic is retained as the semantic reference because the
  corresponding 26D topic could not be retrieved during this review.
- [REST API versions and URL paths](https://docs.oracle.com/en/cloud/saas/human-resources/farws/URL_Paths_for_REST_Services.html)
  distinguish the API resource version from a quarterly release.
- [Talent Management 23D readiness, historical capability basis](https://docs.oracle.com/cd/F13257_01/tutorial/cloud/r13/wn/talent/releases/23D/23D-talent-mgmt-wn.htm)
  lists talentNotifications GET and its management privilege. It does not
  establish the current target's supported notifications; only fresh FSM
  evidence supplies that inventory.
