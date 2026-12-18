# FSM existing records and import results

This policy applies to FSM setup imports in the HCM Tool `profile-*` and
`talent-profile-*` skills, including their child tasks. It supersedes older
instructions that require a duplicate-check export, zero existing records, or
removing existing records from the whole ZIP before approval. It does not extend
the supported provider routes or apply FSM semantics to HDL or REST writes.

## Before import

Oracle FSM uses the business object's matching keys: missing records are created,
identical matching records remain unchanged, and matching records with different
values can be updated. A matching display name alone does not establish the
business key or guarantee that no new record will be created.

- Do not initiate an export solely to find duplicates or prove their absence.
  Reuse relevant evidence already available. A template/schema export or an
  existing-row export genuinely needed to serialize the approved payload remains
  allowed; record that purpose and do not turn it into a duplicate gate.
- Use an efficient, supported, bounded REST lookup when available. A failed,
  unsupported, partial, stale, or ambiguous duplicate-only lookup is advisory:
  record its sanitized failure and classify the result as unknown. Continue
  preparation without exhaustive pagination, export fallback, or repeated probes.
  Never describe unknown evidence as zero matches. Complete evidence is required
  only to claim absence within the lookup's scope.
- Show existing keys and known differing fields in the normal immutable preview.
  Offer **Continue with this ZIP** (FSM may leave matching records unchanged or
  update them) and **Optionally remove selected existing records**. Existing
  records alone must not block approval, reject the whole ZIP, or force removal.
  Include unknown duplicate status and possible updates in that same preview;
  the normal executor approval covers continuing with the exact artifact. Do not
  add a separate mandatory duplicate approval. A conditional approval such as
  “only if new” does not authorize updates or an unknown duplicate status.
- If the user chooses removal, rebuild the selected scope with valid parent/child
  relationships, recompute the ZIP hash, and obtain normal approval for that new
  artifact. Never silently drop rows or edit an already approved artifact.
- Required payload keys, parent references, provider support, archive integrity,
  and authorization remain required. Conflicting duplicate keys *inside the
  submitted payload* are input errors. If a REST read also supplies a required
  parent or payload value, distinguish that missing value from the optional
  duplicate check; resolve it through supported metadata or user input.

## After import

Use the same submission's native ProcessLog, ProcessResultsReport, and
ProcessResultsSummaryReport when available through the authorized executor.
If the executor does not download the native reports, this pillar selects
`core.fusion-api.rest-api-client` for bounded read-only retrieval of the
same process's returned report/enclosure links. Require the configured Fusion
origin and the recorded task/process identity; do not guess another process or
probe alternate resources. Download binary enclosures with
`Accept: application/octet-stream` and the managed authentication/TLS settings.
Keep raw reports only in the approved local artifact location and use sanitized
summaries in handoff records. This supplementary pillar reporting step does not
change Core's submission/status helpers or their reports.

Report request/process IDs and retain sanitized evidence references. A missing
optional report is a reporting limitation; do not re-import to obtain it.

- Report business-object totals separately from row/item totals. Include processed,
  succeeded, failed and warning counts only at the granularity actually reported.
- Expose created, updated, unchanged or duplicate-ignored counts and individual
  outcomes **only when explicitly identified by the native evidence**. Otherwise
  say “not reported” (use null, not zero, in structured output). Do not infer
  updates or ignored duplicates from overall success or pre-import matches.
- “This object was already processed … details … under [another] business
  object” describes parent/child processing and is not a duplicate-row count.
- Show actual row errors and unresolved warnings. A skipped row due to a missing
  parent, invalid value, or authorization failure is not a harmless duplicate.
  Explicit successful unchanged/duplicate-ignore evidence may be reported as
  such; unknown skip reasons remain unresolved. Keep saved-state verification
  distinct from successful import processing. No outcome authorizes automatic retry.

## Oracle sources

- [Setup data export and import behavior (26B)](https://docs.oracle.com/en/cloud/saas/applications-common/26b/oafsm/key-information-about-setup-data-export-and-import-processes.html)
- [Setup Task CSV Imports and native report links (26B)](https://docs.oracle.com/en/cloud/saas/applications-common/26b/farca/op-fscmrestapi-resources-11.13.18.05-setuptaskcsvimports-post.html)

These are the accessible published references verified for this policy. FSM's
matching behavior is not a guarantee that every task/provider supports every
requested update; preserve task-specific supported-field and provider checks.
