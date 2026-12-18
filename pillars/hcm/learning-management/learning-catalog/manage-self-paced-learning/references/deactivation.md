# Immediate deactivation of a self-paced item

## Calendar-day wire contract

New requests constructed by `self_paced_deactivation_intake.to_request` use
`deactivation_date_transport=calendar_date_utc_v2`. Resolve today from the
authenticated user's discovered Fusion timezone, then serialize that calendar
day as `YYYY-MM-DDT00:00:00Z`. This is a calendar-day representation, not UTC-now
and not an assertion that deactivation occurs at the user's midnight.

The current-target Data Loader error confirmed that converting positive-offset
local midnight to UTC can move the submitted date to yesterday and be rejected
as a past date. The inspected calendar-date comparison below explains this
failure. Tests cover positive and negative offsets, UTC-day rollover and delayed
submission. Current registration, profile discovery, exact approval and independent
readback remain mandatory; offline tests do not establish target acceptance or
universal server-timezone behavior. Verify the actual stored date and transition
after the separately approved load.

For an exact terminal HTTP 400 past-date rejection, the task-owned
`self_paced_session_runner.reconcile_date_rejection` reads Core diagnostics and
the complete current item/content baseline. It requires one failed object, zero
loaded objects/lines, no unprocessed or held work, the exact item-specific error,
and an unchanged original baseline before recording `FAILED_NO_CHANGE`. It
retains the original submission and never authorizes or performs a retry. Partial,
changed, uncertain and differently failed loads remain blocked. Only a newly
validated and explicitly approved corrected request can submit afterward.

Requests without the version marker retain `local_midnight_v1` interpretation
for their original receipts. Never rewrite an accepted request or replay a
failed load under the new contract. A corrected request needs fresh evidence,
a new immutable preview and explicit approval.

The current [public PATCH schema](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-learningselfpaceditemsuniqid-patch.html),
rechecked 2026-11-05, exposes the inactive date as a date-time. It does not
specify these calendar comparison semantics; the source review and target error
are separate evidence. This REST reference is unversioned; quarterly release
availability does not independently qualify a target's runtime date conversion.

This is a declared single-item `core.data-loader` route. It supports one Active,
Open/Private, non-provider item with one supported existing content association,
complete learner/enrollment metrics and visible where-used dependencies, no existing change
requests or messages, and a current `CAN_DEACTIVATE` item action hint. Preserve
the content and independently observed attachment metadata, including AICC/HACP
ZIP content with `autoCommit=P`. This route does not upload content again.

Future scheduling, rescheduling, cancellation of deactivation, reactivation,
provider items and deletion require separate qualified workflows. Never
substitute a browser, collection publish action or direct REST mutation.

## Usage and dependencies are impact, not a prohibition

The current unversioned Oracle HCM REST PATCH reference was rechecked on
2026-11-05; it publishes the inactive date/reason/comment attributes and
Effective-Of header. It does not publish an unused-only precondition or establish
the target build. The indexed Fusion server checks administrator authority, Active state and
non-connector provider type for CAN_DEACTIVATE; it does not require zero learner
or where-used counts. The Active-to-Inactive transition validates attribution,
date, reason and payload, then creates an inactivation change request. The
source review on 2026-11-05 confirmed the cited revisions below. This replaces
FSCR's earlier unused-only restriction; it does not claim target build equivalence.

Use `self_paced_deactivation.impact_summary` on the current snapshot. Require
complete, nonnegative integral metrics with exact parent identity and complete
visible where-used pages. Display all observed counts and visible dependency
numbers in the single Core preview. Report aggregate whereUsedCount and returned
identities separately: neither a mismatch nor nonzero values requires removing
associations. A visible relationship is impact evidence, not a grant.

The payload still changes only inactive date, reason and optional comment.
Preserve content/attachment settings and unrelated parent fields. Explain that
Fusion processes associated learner/dependency impact asynchronously; do not
promise unchanged enrollment states, individually verified learner outcomes or
removal of dependent relationships. No learner or dependency mutation is added.
The immediate baseline refresh detects changed usage/relationships before sending.

Completion contract `spl.immediate-deactivation.v2` retains before/after impact
observations and requires a new, successful receipt-correlated inactivation change
request when either observation has usage/dependencies. Poll the same receipt for
up to 30 minutes. Pending, missing, failed, suspended, multiple or uncorrelated
requests cannot establish success. This verifies server-reported processing and
the exact parent/content result, not each learner or dependent object's outcome.
No new ESS submission or direct REST fallback is introduced.

## Source-backed contract

Claw standalone CodeSpace discovery selected `hcm.learning`, ADE CodeSearch
series `FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64` and VBS CodeSearch
`Main-HCM-Learning/learning-administration-ui` main. Source was read through
authenticated Chrome on 2026-11-04. Indexes were 13:21:05 GMT (ADE) and 14:06:16
UTC (VBS). Target-pod build equivalence was **not verified**. Source establishes
the algorithm, not deployed Data Loader transport or live acceptance.

Server paths below are relative to
`fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/items/`:

| Source | Observed behavior |
| --- | --- |
| `DLStatusTransitionValidationAndProcessingRule.java`, lines 109–149, 182–186, 200–211, 242–251, 325–352; revision `/st_fusionapps_pt-v2mibhcmbronze/24`, 2026-10-26 | Validates date, transition and mandatory/invalid attributes; derives inactive transition from date; may create an inactivation change request; content clearing belongs to content-deleted/deleted transitions; requests SPL knowledge indexing. |
| `DigitalLearningStatusChangeEnums.java`, lines 69–81, 119–155; revision `/st_fusionapps_pt-v2mibhcmbronze/10`, 2025-10-06 | Active can transition to Inactive subject to provider/attribution rules. Inactive requires `learningItemInactiveDate` and `learningItemInactiveReasonCode`; deletion/reactivation attributes are invalid. |
| `simplecourse/rules/util/DigitalLearningUtil.java`, lines 151–177, 212–245 | Rejects an explicit `learningItemStatus=ORA_INACTIVE` payload and past dates; compares calendar dates using user preferences; today's date derives Inactive. |
| `DigitalLearningUserActionHintsEnum.java`, lines 189–200, 254–269 | Returns comma-separated enum names; `CAN_DEACTIVATE` requires Active, appropriate administrator access and a non-connector provider type. Functional grants and CAP scope are checked independently by this skill. |
| `DLInactivateChangeRequestBuilder.java`, lines 44–59; revision `/st_fusionapps_pt-v2mibhcmbronze/4`, 2026-04-13 | Sets change-request date, reason and comments from inactive date/reason/status comment. |
| `DLAbstractChangeRequestBuilder.java`, lines 50–78; revision `/st_fusionapps_pt-v2mibhcmbronze/7`, 2026-04-13 | Creates/reuses the action's Needs Processing request; self-paced jobs are coordinated by CoordinateLearningCatalogChangesJob. |

`LearnChangeRequestEnums.java`,
lines 42–54 and 71, revision `/st_fusionapps_pt-v2mibhcmbronze/9`, 2025-09-17,
defines ORA_INACTIVATE and distinct processing-success/error/suspended states.
Suspended, active or absent processing status is not processing success.

VBS files are under
`extension1/sources/ui/self/applications/learning-catalog/flows/main/pages/learning-catalog-item-details-page-chains/`:

- `updateDeactivationChain.js`, lines 25–31, revision `e5b0f72c8214013588b3de2978a0f4ab80ebe308`: selects inactive date, reason and status comment, converts the administrator timezone to UTC and serializes ISO date-time.
- `deactivateDigitalLearningChain.js`, lines 23–48, revision `89ac294550a1ddb1a02c4017a9e47614daa1f8f7`: validates the form and PATCHes the returned item's opaque key with `Effective-Of: RangeMode=UPDATE`, then checks activation status. This is source evidence, not an alternative executor.

The [current Oracle PATCH schema](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-learningselfpaceditemsuniqid-patch.html)
publishes these inactive date/reason/comment attributes and the Effective-Of
header. [Resource privileges](https://docs.oracle.com/en/cloud/saas/human-resources/farws/11578Learning_Catalog_Items.html)
map the existing all-item management/integration roles to this resource's PATCH;
the current item hint is an additional lifecycle check, not a role grant.

The shared HCM `FusionAiAppsServletUtil.java`,
revision `/st_fusionapps_pt-v2mibhcmbronze/17` (2026-09-23), lines 225–232 and
1249–1289, constructs PreferencesBean and serializes its getUPTZ().getID() into
the saved user timezone. This corroborates preference semantics; the declared
reader uses the existing Apps Common Profile Options REST skill, not this AI servlet.

## Current epoch / UTC-now qualification

Reviewed on 2026-11-05 in ADE CodeSearch series
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`. A current Unix epoch converted to an
ISO UTC timestamp is **not qualified as a timezone-independent immediate
deactivation shortcut**. The public PATCH schema accepts a date-time string;
that does not establish the date's lifecycle meaning. Never send raw epoch
seconds/milliseconds or replace preference discovery with UTC now.

The inspected call chain explains the distinction:

- `DigitalLearningVORowImpl.java:3456–3465` passes the inactive Timestamp through
  its generated getter/setter. Revision `/st_fusionapps_pt-v2mibhcmbronze/127`,
  2026-10-12. `HcmLearnRestViewRowImpl.java:35–39,63–68` captures the patched value
  before chaining to the base setter; no preference conversion is shown there.
- `DLStatusTransitionValidationAndProcessingRule.java:109–110,338–340`, revision
  `/st_fusionapps_pt-v2mibhcmbronze/24`, 2026-10-26, invokes the inactive-date
  validation and status-population helpers described above.
- `DateUtil.java`,
  lines 405–419 and 646–658, trims the submitted Timestamp to a calendar date
  using the JVM's default date formatting, while constructing the current
  comparison Timestamp from the user's preferred wall-clock time. File revision
  was not exposed in the rendered source; the observed index update was
  2026-11-05 04:22:47 UTC. The comparison is calendar-date based, not an epoch
  elapsed-time comparison.

A deterministic local Java reproduction of these helpers with a UTC JVM shows
why one successful midday test cannot qualify the shortcut:

| Current instant / proposed inactive timestamp | User preference | Compared dates: input / today | Helper outcome |
| --- | --- | --- | --- |
| `2026-11-05T12:00:00Z` | `UTC` or `Asia/Kolkata` | Nov 5 / Nov 5 | Same-day inactive branch |
| `2026-11-05T23:30:00Z` | `Asia/Kolkata` | Nov 5 / Nov 6 | Rejected as past date |
| `2026-11-05T00:30:00Z` | `America/Los_Angeles` | Nov 5 / Nov 4 | Same-day inactive branch not taken |

These are source/helper findings, not target-pod acceptance results. Deployed
build equivalence, REST/loader timestamp parsing and final persisted behavior
remain separate checks. They do not independently qualify the existing
local-midnight transport either. Retain its current readiness and readback
gates; do not enable a replacement route without evidence covering parsing,
positive/negative offsets, date rollover and delayed submission. A live mutation
still requires the exact Core Data Loader preview and approval.

## Discover first, then ask for the business choice

For an unqualified “deactivate this item” request, prepare **immediate deactivation
today**. Resolve the effective calendar date in the saved Fusion timezone. Show
the date in the final review; do not ask a separate date question. Preserve an
explicit date supplied by the user. A future date keeps its scheduling blocker
instead of being silently replaced with today.

The only routine question is the **reason selection**, when the user has not
already supplied a reason that uniquely matches a current choice. Fetch all
current eligible, enabled and effective reason values first, then display their
readable names as selection options with `self_paced_deactivation_intake.questions`.
Duplicate names include their codes for disambiguation. Pass the returned
question/options to the host's selection UI; never substitute an open-ended
“What is the reason?” prompt or invent example options. A free-text reply may
match an existing name/code; arbitrary text cannot become a lookup code. Even
one available reason still needs the user's reason intent; the final execution
approval remains separate. For a large list, use the host's list/pagination
controls so all choices remain available.

Do not ask for the environment, item ID, CAP, timezone or reason code when the
existing context and authorized readers can resolve them. Comments are optional:
omit an absent comment and mention that the user can add one alongside the reason
selection. Do not introduce a separate mandatory comment question.

### Declared timezone-profile REST read

Use `core.fusion-api.apps-common.profile-options` and its unchanged Core GET
transport after current identity, independent read access, project, target and
active Run Book checks pass. `self_paced_deactivation_intake.collect_options`
automatically invokes `collect_preference` when no current REST observation is
supplied. New preparation does not navigate the Regional Preferences UI.

Oracle's [26D user-preference documentation](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/how-can-i-bulk-update-user-preferences.html)
identifies `FND_TIMEZONE` as Default User Time Zone. The
[26D profileValues contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-profile-values.html)
returns current-session profile values only when their securing category exposes
them. An empty result is not evidence of an unset preference. The existing Core
Profile Options skill also owns configured user-level reads.

1. Confirm the exact `FND_TIMEZONE` definition through
   `/fscmRestApi/resources/11.13.18.05/profileOptions/FND_TIMEZONE`.
2. Read `/fscmRestApi/resources/11.13.18.05/profileValues` with
   `finder=ProfileOptionNameFinder;ProfileOptionName=FND_TIMEZONE`, limit 2,
   offset 0, and fields `ProfileOptionName,ProfileOptionValue`. Require a complete
   response (`hasMore=false`), at most one row and the exact profile identity.
   A returned row must contain a nonblank supported IANA timezone. Prefer this
   effective-session result and record `basis=effective_session_profile`.
3. If and only if the complete effective result contains zero rows, read the
   exact authenticated user's item at
   `/fscmRestApi/resources/11.13.18.05/profileOptions/FND_TIMEZONE/child/userProfileOptionValues/{principal}`.
   Encode the Core-verified username as one path component. Require the returned
   `UserName` to match it exactly and a nonblank supported `ProfileOptionValue`.
   Record `basis=configured_user_profile`; never describe this fallback as a
   returned session observation. Do not select an arbitrary user or use the
   response's opaque `LevelValue` as a username.
4. Normalize an explicit `UTC` value to `Etc/UTC`. Missing/blank values, denied or
   failed reads, incomplete pages, duplicate rows, mismatched identities and
   unsupported zone values block preparation. Do not substitute a site/product
   value, infer UTC, change securing categories, ask for routine technical input,
   or use a browser fallback. Site/user inheritance without an explicit user
   value needs a separately qualified resolver.
5. Retain only the profile code, selected value, normalized zone, basis, reader
   path, target/principal/item binding and freshness timestamps. Never persist
   full profile responses, audit-user details, credentials or tokens. New
   observations use `fusion.profile-options.timezone-read.v1`; discovery uses
   `self_paced_deactivation_intake.v2` and expires within 15 minutes or with its
   authorization envelope, whichever occurs first.
6. Immediately before Core approval, `self_paced_state.refresh_existing` repeats
   the profile reads as well as the item/content baseline. A changed timezone,
   read failure or date rollover stops submission and requires refreshed
   preparation and a new exact preview. Preserve the selected reason when still
   enabled. Never renew evidence merely by editing its timestamp.

The configured-user fallback was read-only verified on a test target on
2026-11-05, including a returned username match and different user/site zones.
Reusable code retains no target-specific values. Learning's inspected
`LearnPreferencesBean.java`,
lines 43–60, obtains its timezone from `ApplSessionUtil.getSession().getTimeZone()`
and normalizes UTC. Configured-profile retrieval does not independently prove
that an already-open browser session has refreshed its preferences, deployed
build equivalence, or deactivation transport correctness. Keep the existing
current Core identity, date-transport qualification and independent result
verification gates; the fallback does not waive them.

Historical v1/UI observations remain interpretable for their original receipts.
They cannot prepare or approve a new load; refresh through the REST reader for a
new attempt. Accepted receipts resume read-only verification without replaying
an action or changing their original bound request.

### Preparation and exact approval

1. Reuse the active project, Run Book and `CUSTOM_SELF_PACED_LEARNING` task through
   the router and Task Hook. Resolve the exact existing number/ID with finder
   plus returned self links and obtain the current CAP and complete item state.
2. With a current read request/envelope, root Describe, `FoundationReads` and the
   preference observation, call `self_paced_deactivation_intake.collect_options`.
   It follows the exact root inactive-reason LOV and corresponding common lookup
   owner, validates enabled/effective values, derives today in the discovered
   timezone, and binds the current readable choices to the exact context.
3. Present `questions(...)` only for an unresolved reason. Resolve a supplied
   reason directly when unique. Use `to_request(read_request, options, selection,
   row_id=..., comment=..., requested_date=...)` to construct the deactivation
   request. Include `requested_date` only when explicitly supplied. The request
   retains discovery evidence and exact reason-code mapping; the user does not
   author technical date/timezone fields. New requests retain the resolved
   calendar day in the version-2 UTC representation above; historical receipts
   retain their original conversion. Nonexistent/ambiguous local midnight remains
   a conservative validation blocker.
4. `catalog_foundations.collect` obtains current registration, Describe, typed
   date-transport evidence and snapshot; the state owner collects current reason
   evidence and validates the discovered intent. All lifecycle, impact-disclosure,
   current action-hint, content and impact checks apply. Use the existing
   `observe_ordinary` and date-transport owner's current public-contract
   qualification; optional private owner evidence must validate if supplied.
   A preference/profile source review does not waive current loader/control checks.
5. Prepare the sparse parent row through existing Core template helpers and
   `self_paced_write_handoff.source_rows`; run the retained
   `self_paced_session_runner.py` session. The sole populated row contains
   `RestAction=PATCH`, exact number, `effectiveOf=RangeMode=UPDATE`, inactive
   date/reason and optional comment. Omit learningItemStatus, content, deletion
   and completion-choice fields. Current loader columns and writable REST
   metadata must agree.
6. New Core captured-input validation requires fresh discovery evidence as well
   as the exact request and usual readiness. Display target, number/title,
   Active→Inactive, today, the discovered timezone, readable reason, optional
   comment and preserved content alongside Core's unchanged validation table.
   Obtain its one explicit execution approval. Immediately re-read the timezone
   profile and item baseline and validate discovery/date freshness before sending once.

If discovery expires while waiting for a reason or approval, refresh the actual
reads, retain the user's selected reason code when still available, and rebuild
the preview. Do not ask the same business question again merely because evidence
expired. If the code is no longer available, show the refreshed selection options.
Date rollover similarly refreshes the facts for a new preview. An accepted
receipt always resumes independent verification without another mutation.

## Completion

Resume normal receipt-bound load monitoring and independent returned-item/child
reads. Require exact number/ID, `ORA_INACTIVE`, matching inactive instant and
reason/comment, unchanged protected settings/content/attachment identity and
metadata, and complete before/after usage/dependency observations. Compare timestamps as instants, retaining
the original representation. Do not assert draft/published flag values without
a qualified deactivation-specific flag contract; these flags are diagnostic.

The server may create follow-up catalog change requests. An inactive status or
successful loader receipt alone is insufficient. The existing owner must observe
usable Active content, complete message/change collections with no unresolved
processing, and current matching registration before producing the bounded
`spl.immediate-deactivation.v2` completion finding. Pending or unknown
changes remain unresolved and resume through read-only completion for the same
receipt. No automatic global media/index or reconciliation job is authorized by
this route. Search removal, learner history effects and runtime launch are not
certified by the deactivation completion contract. Report these limits.

The completion owner polls independent reads every 30 seconds for at most 30
minutes through self_paced_deactivation.wait_for_processing. Each new observation
revalidates target/principal/registration through the normal owner; no mutation
is repeated. It stops immediately on an observed processing failure. A timeout
retains environment, receipt, operation, item/change-request IDs, last statuses,
elapsed wait and the same-receipt read-only continuation path under the
deactivation-processing evidence record. Report SPL-DEACTIVATION-TIMEOUT; do
not submit a repair job or another PATCH automatically.

For an item with no observed usage or dependencies before and after, an empty
complete change collection remains acceptable. When either snapshot contains
usage or dependencies, require a receipt-correlated successful inactivation
change request, even if the other snapshot becomes empty. Missing evidence
remains pending; no automatic repair or replay is permitted. If a request remains visible, require exactly one new numeric request
ID, ORA_PROCESSING_SUCCEEDED, the exact inactive reason, and creation time between
the retained submission-start timestamp and the independent observation. If
actionType is exposed it must equal ORA_INACTIVATE. Public child metadata can
omit actionType; the returned parent-child link, empty pre-load baseline, matching
reason, receipt interval and independently verified transition bind this bounded
terminal witness. Multiple, historical, failed, suspended, pending or uncorrelated
rows cannot complete it. Retain all raw rows; never remove them to pass checks.

Offline tests establish adapter behavior only. This version has no live
deactivation acceptance receipt; each target still needs its current checks and
the exact user-approved execution preview.
