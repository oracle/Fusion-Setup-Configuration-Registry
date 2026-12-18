# Published profile URL defaults

Use the complete authenticated `MetadataOverride` enclosure returned by the
existing Core metadata reader for each component that advertises it. Do not infer URL
defaults from the object detail projection, missing enclosures, an editor
snapshot or a caller-supplied reduced dictionary.

For this enclosure, `published_override` resolves a missing, null or blank
`PostUrl`/`PatchUrl` to no override. It follows the inspected server's
case-insensitive key lookup, rejects competing case variants and duplicate JSON
members, and rejects non-string URL values. A real override remains subject to
the existing allowed-address checks. No new endpoint or registration write is
introduced, and Core Data Loader remains unchanged.

## Current child schema routing

The criteria item can expose the registered hierarchy without an override
attachment. That response is not a hard blocker for audience edits. The normal
Core Data Loader route uses fresh schema evidence: the exact ADF REST root and
criteria component, matching LOCAL/PARENT profile keys, the generated criteria
key, supported actions and template controls. `read_current` retains this as
`EvidenceSource: CORE_SCHEMA`, separately from a published override. It never
fills in unobserved `PostUrl`, `PatchUrl`, `ExcludeInPayload` or `EffectiveDated`
values. When an override attachment is advertised, its validation is mandatory;
a denied, malformed or conflicting attachment cannot select schema routing.

Core owns the actual registered routing. The task checks emitted keys and
standard hierarchy addresses against the independently returned profile and
criterion links, validates changed business fields against current REST
metadata, and repeats the schema check before dispatch. A removal requires
delete support and the current template's `effectiveOf` control, and emits
`RangeMode=DELETE_CHANGES`. Render the task summary warnings before Core's
unchanged preview: hidden child routing and payload flags are not independently
observed. Live load and
complete saved-state/learner readback remain separate acceptance evidence.

The old 17 November 2026 observation of an unavailable standalone child item
does not prohibit preparing audience edits against an updated business object.
No standalone endpoint probe, registration save, browser inspection, source
confirmation or publication is needed for this schema route. Explicit source
comparison and confirmed-deployment routes retain their own distinct contracts.
Number-key source registrations may have no import user key; preserve and
compare the legacy import-key definition when present.

The current schema/template and registered LOCAL/PARENT attributes remain
authoritative for key shape. With `assignmentProfileNumber` as the root
surrogate, keep the literal number in the root and each direct-child parent
column; retain numeric profile IDs separately for identity and saved-value
verification. Resolve the standard path through the registered hierarchy and
require it to equal the independently returned profile or criterion link.
Observed payload exclusions, deletion controls, schema equality, target
binding, fresh reads and the ordinary Core approval still apply. A missing URL
in already-prepared evidence continues to fail qualification: only the
published-enclosure reader resolves defaults.

## Source evidence and limits

Inspected through Claw's ADE browser CodeSearch on 17 November 2026, series
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`; index updated 16 November 2026.
The resolved dated ADE label and correspondence to the target deployment were
not established. These are implementation findings, not public API promises.

- MdmImpl.java, getStringifiedRestResourceMetadataOverride (maintainer source evidence retained outside distribution):
  reads the business object's override document; SQL at lines 145–148 prefers
  `metadata_override` to the legacy `rest_metadata_override` value.
- MdmVo.java, getRestUrlOverrides (maintainer source evidence retained outside distribution),
  revision `/st_fusionapps_pt-v2mibhcmbronze/132`, 12 November 2026:
  extracts both optional URL members. `getRestValue` at lines 17019–17039
  returns null for an absent key and supports case-insensitive matches;
  `getRestStringValue` at lines 16974–16982 preserves null.
- DataLoaderAMImpl.java, getConfiguredRestUrl (maintainer source evidence retained outside distribution),
  revision `/st_fusionapps_pt-v2mibhcmbronze/99`, 12 November 2026:
  null/blank mapping selects normal routing. `buildRestPatchPath` at
  lines 11790–11831 and `getRestLogicalLineBatchPartPath` at 11834–11870
  build the root item and child addresses from LOCAL/PARENT keys. Runtime
  mapping values are read from the generated VO map, so a readable override
  alone does not prove metadata generation or the URLs emitted by a queued job.

The latest available cumulative [Oracle HCM REST guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/index.html)
and [Profiles update operation](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-patch.html)
were rechecked on 17 November 2026. The public guide is cumulative rather than
release-specific and does not document Data Loader's internal URL-override
storage. It does not establish source-to-deployment correspondence. Current
target schema, exact saved-profile readback and terminal Core load results are
separate evidence; future learner renewals remain independently unverified.

## Historical enclosure limitation

A read-only inspection on 17 November 2026 confirmed that the top-level object
advertises a `MetadataOverride` enclosure while its criteria item returns the
child hierarchy/attributes projection without that enclosure. The root document
contains root settings, not the child registration. Consequently there is no
safe child-override default to infer from that root, the current template or a
previous successful create. It limits independent override inspection; it does
not prove that the child lacks edit support or the user lacks access. The current
schema route above removes the enclosure-only blocker without claiming those
hidden values were observed.

The creation path uses the ordinary Core schema/template and its separate rule
graph. Happy-path edit integration fixtures supplied synthetic child enclosures;
an existing negative test already expected an absent child enclosure to block.
The initial flow stopped at this observation before detailed business intake.
`profile_edit_registration.preflight` now checks only the selected components,
and `profile_edit_dialogue.next_questions` requires its current bound result.
The projected-child tests verify schema-backed intake and capture, key/action diagnostics,
root-only availability, stale/cross-user rejection and no automatic source or
endpoint fallback. Duplicate identical enclosure links in the two supported
link containers are accepted; conflicting links still block.

The public cumulative HCM REST guide, last updated October 2026 and rechecked
17 November 2026, documents the profile update operation and returned-resource
addressing. It does not document this internal Data Loader child mapping
exposure. The current parent/child observations establish that limitation
separately. These changes do not establish live edit acceptance. Explicit source
verification retains its separate source-to-deployment checks.
