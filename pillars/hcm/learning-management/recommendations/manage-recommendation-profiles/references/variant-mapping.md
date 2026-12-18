# Additional local profile mappings

These contracts prepare local candidates through the existing mapping and
proposal entry points. They never select a live route. Current registration,
consumer availability, security, prerequisite evidence and Core approval remain
required. All candidates report `liveReady: false`.

## Resources and objectives

Apply [objective prerequisites](objective-prerequisites.md) for the exact phase
and supported Core history reader. Historical source notes describing blanket
service/recipient prerequisites do not override that phase-specific contract.

| Business input | Prepared resourceConfig | Boundaries |
|---|---|---|
| Specific Learning Items | LEARNING_ITEMS with objectId | Existing item identity and eligibility |
| Specific Career Roles | CAREER_ROLES with objectId | Job Profile ID, not worker JobId; active profile and recipient eligibility |
| Automatic Learning Items | LEARNING_ITEMS without objectId | Existing matching-switch rules |
| Automatic Learning Topics / Official Communities | LEARNING_TOPICS / OFFICIAL_COMMUNITIES without objectId | Gap, popularity and trending mappings; positive matching switches follow the narrow Skills being developed exception in matching-controls.md |
| Automatic Journeys | JOURNEYS without objectId | Manager/peer popularity and trending blocked: no manager popularity processor |
| Career role objective | CAREER_ROLES without objectId | Job plus Person Talent Profile/Person summary history before immediate processing; recipient matching is an outcome check |
| Skills objectives / work-system objectives | SKILLS without objectId | Objective-specific configuration/summary history; recipient relationships and matching are outcome checks; work-system external-input gate retained |

Gap mappings for all four automatic resource types require the captured
[matching prerequisite](matching-controls.md). Source-supported mapping is not
proof of actual generated results or target consumer availability.

Automatic rows still contain the exact `input` Resource type plus its
`objectCategory`. Specific Career Role evidence additionally requires
`identityType: JobProfileId` and a resolved string `id`. This describes identity
semantics; it does not establish authenticity or active status. For specific
Career Role names, use the [scoped owner discovery and exact recheck](career-role-name-resolution.md);
its sealed handoff retains provenance through mapping and proposal.

For objectives, provide one `resources` evidence row for every exact selection:
`{input: <selection>, objectCategory: SKILLS}` (or CAREER_ROLES). Distinct selections
sharing the same category produce one resource child. `lookups.recommenders`
contains every exact selection meaning and its qualified code; unknown codes or
missing rows block the unit. The profile type is ORA_WLF_RECOM_TYPE_OBJECTIVE.
No specific resource ID, matching switch, manual category or inferred audience
is accepted. User group is the currently bounded general objective audience
method. Career role recommendations additionally support Job in local preparation:
the OBJECTIVE / CAREER_ROLES / ORA_WLF_RECOM_BST_CAREER_ROLES / ORA_JOB combination
was independently read on the qualified target. This does not qualify Job for other objective
selections or prove current destination membership or successful delivery.

Directs is additionally prepared for **Skills similar to skills on talent profile**
only: `OBJECTIVE / SKILLS / ORA_WLF_RECOM_SIMILAR_OBJECTS / ORA_DIRECTS`.
Use the existing hierarchy mapping with `identityType: ManagerPersonId`; never
replace the manager with a department ID, a user group or expanded person rows.
Every selected recommender must be that skill-similarity choice. Adding another
objective, including another skill objective or a work-system choice, retains
the qualification block for Directs. Other audience combinations are unchanged.

On 22 November 2026, FaaS4's native administrator form offered Directs with that
exact objective selected, resolved a manager through its Direct reports selector,
and offered the requested attribution and one-time schedule. The unsaved form
was cancelled. This qualifies equivalent local preparation, not REST write
acceptance, saved configuration, generated recommendations or delivery. The
current [Oracle skill-recommendation guide](https://docs.oracle.com/en/cloud/saas/talent-management/faidy/create-skill-recommendations.html)
also describes manager-hierarchy audience privileges; it does not qualify every
cross-product. Current target identity, lookups, manager security, skill-feature
configuration, Skills-summary history and Core validation/preview/approval remain
mandatory under [objective prerequisites](objective-prerequisites.md).

Career-role and skill objectives cannot share one profile in this slice: root
resource and recommender children would form unqualified cross-products. Report
this conflict; do not silently split the requested profile. Current-role
popularity with User group remains blocked for both resources and objectives;
current-role trending shares the same category resolver and is also blocked.
Business mapping, raw requests and captured workbook rows enforce the same
boundary. Do not substitute a different audience or recommender to clear it.

Work-system selections require existing external skill recommendations for each
selected project, code-merge, ticket or work-activity category. A saved profile
does not populate those inputs. No connector, import, summarizer job, global
setting or recurring schedule is started by local preparation.

## Person lists and Analysis

Organization and Directs reference a manager's PersonId. Their mapping evidence
requires `identityType: ManagerPersonId`; a department/organization ID is not a
substitute. Organization expands a manager hierarchy; Directs requests level one.
The inspected destination helper also adds the selected manager when the executing
principal differs (or has no person ID). Establish the execution principal and
manager identity before preview. For current-role Popular/Trending, follow the
[current-role phase contract](current-role-creation-phases.md): complete effective
destination membership is a post-processing observation, not a save prerequisite.
Other scenarios retain their selected qualification requirements. A worker's
DepartmentId or an ordinary direct-report REST result cannot by itself prove
complete destination membership.

Person-number and work-email lists are supported for specific profiles as fixed
person expansion. Preserve an explicit business `representation` of
`expanded_people` or `native_file`. A new `file:` request without that choice is
blocked for clarification; never infer expansion from a filename. The optional
Audiences `Representation` column carries the same value in business workbooks.
For conversational/file intake, capture the choice before resolving people.
`native_file` prepares one ORA_PERSON_LIST or ORA_PERSON_EMAIL_LIST criterion
with one inline FILE attachment, preserving the original bytes. The shared
`native_person_file` validator requires headerless ASCII, one identifier per line,
no duplicates, at most 1 MiB and 10,000 entries. Every identifier resolves and
passes an exact person-ID recheck. Workbook/captured-row qualification requires
current Recommendations criteriaId LOCAL/PARENT registration with both keys
excluded from payloads; staging keys never become Fusion entity IDs. Independent
expanded-child verification checks server IDs, filename, length, errors and exact
bytes. Missing bytes fail verification. These local APIs do not enable live
execution: current registration capture, receipt binding and effective-membership
verification remain required. Core's ordinary approval workflow remains authoritative. Inline legacy lists without this
field retain their prior fixed-person meaning with a warning; existing immutable
local proposals retain their recorded meaning and fingerprint validation.

For explicitly selected `expanded_people`, Commas,
semicolons and newlines delimit entries. Preserve identifier text, leading zeros
and email case. List entries reuse Learning Audience's person-identity rules.
Each list is limited to 10,000 entries; the expanded profile is also bounded.
`file:<exact filename>` may refer to an explicitly registered private TXT, CSV or
XLSX attachment. `capture_attachment(audience, registered_paths)` reuses Learning
Audience's bounded reader: exact unique basenames, no supplied paths in the
reference, no symlink files, storage outside the repository, 10 MiB per file and
50 MiB across the registered set. TXT has one value per line; CSV/XLSX has exactly
one column headed `Person Number` or `Work Email`. Empty entries, formulas and
unsafe workbook structures block preparation. Inline repeated/trailing delimiters
also block instead of silently discarding an entry.

`recommendation_audiences.lookup_requests` describes exact requests for the
existing Learning Audience reader without invoking it. `resolve_workers` accepts
already-read worker pages wrapped in the scoped snapshot contract in
[local preparation](local-preparation.md). `resolve_list` accepts equivalent
normalized snapshots. Missing, inaccessible, ambiguous, incomplete, stale or
scope-mismatched results block the whole list. The reader's work-email identity
recheck is still required before execution.

List mapping evidence contains exactly `input` and ordered `members`. Each member
has `reference`, `id` and the matching `number` or `email`; all values remain text.
Attachment evidence additionally includes `attachment` with its exact filename,
SHA-256 of captured bytes and ordered entries containing value/source location.
Pass that capture to `lookup_requests`, `resolve_list` or `resolve_workers`.
Mapping consumes captured evidence and does not reopen the file. The proposal
retains each entry's filename, hash and row/line so changed source bytes require
a new proposal. Supplied captures remain assertions until the selected intake
workflow authenticates them; a hash cannot confer approval.
Every entry must match in order. Identical resolved person IDs collapse to one
ORA_PERSON/sourceId criterion; `audienceOrigins` retains every contribution in
the immutable proposal. This is a fixed explicit person audience, not a dynamic
list or attachment upload. No ORA_PERSON_LIST/ORA_PERSON_EMAIL_LIST write is made.
Empty person-list placeholders are rejected by request schema and loader-row
preparation. Automatic-resource preparation also rejects ORA_PERSON, including
rows expanded from person lists, so raw captured input cannot bypass the business
audience matrix. Resolved person lists remain available for SPECIFIC profiles.

Analysis evidence contains exactly `input`, `sourceType: ORA_ANALYSIS` and
`reportName` equal to the supplied reference. Preserve its exact whitespace and
case, with a 255-character limit and no controls or loader delimiters. Omit
sourceId and reportPath. Fusion resolves or creates its internal report destination;
that possible effect must be disclosed in the eventual Core preview. Before creation, validate the exact name and ORA_ANALYSIS fields against the
current registered template and retain administrator/Analysis-selection privilege
checks. Do not require a separately enumerated report population or an undeclared
report-access reader as a prerequisite to creating the dynamic criterion. This
rule applies independently of Recommend As, including Self; attribution does not
change audience selection or bypass authorization.

After creation, verify the persisted criterion and observe normal processing with
the declared Core routes. Report access, evaluated membership and delivery as
unverified unless supported current evidence establishes them. Surface known
report/access failures and processing errors; do not turn them into success or
silently replace the report. Configuration or processing success alone does not
prove recipient delivery. A separately requested exact-population verification
remains blocked if its supported reader is unavailable. Do not infer membership
from a valid name or copy a group ID into sourceId.

Contract basis: the inspected source identifies
AnalysisCriteriaHelper.createAnalysisDestination as resolving the
report name to an internal destination and WlfRecommendationProfileCriteriaVO as
accepting transient reportName. The earlier record's requirement for complete
pre-creation membership is superseded by this phase separation; its source facts
and target-parity limits remain unchanged. The local mapper validates structure,
not server access or membership.

Oracle documentation checked 11 November 2026: 26D Learning readiness is
available, but no newer topic-specific replacement for the
[25A Analysis audience introduction](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25a/lear-25a/25A-learning-wn-f35939.htm)
was found. That older topic documents Analysis-based audiences, the
WLF_RECOMMEND_BY_ANALYSIS_PRIV privilege and administrator data-security filtering
of generated recommendations. It does not specify an external population
snapshot as a creation input. This phase separation is FSCR implementation policy,
not a claim that Oracle guarantees report availability or delivery.

Mixed person and Analysis rows use the union of current registered child columns.
If reportName or any other used field is absent from the current template,
column selection fails. Approval always covers the final expanded audience.

## Saved worker-assignment lists

For explicit native selection, use the [saved-list assurance contract](saved-list-assurance.md).
The extraction contract below applies to strict or legacy inputs only.

`recommendation_saved_audiences.qualify(audience, evidence, now=...)` validates
already-captured list definitions and complete extraction exchanges. It does not
make requests. A later supported Core route must qualify the source-derived
worker-list extraction transport, its terminal response and administrator scope
on the target before calling it. A partial preview is not evaluated membership.
A nonempty extraction and terminal response do not establish effective
membership. Independently verify assignments and people through a qualified destination-equivalent
reader (the generic primary-only E/C/N reader is not parity); unavailable or unresolved people block membership and delivery
qualification. A successful observation does not qualify other targets or
waive the released task’s current checks and Core approval.

The mapper requires exactly `{input: <audience>, evaluation: <evidence>}` for this
audience method. Evidence has `scope` (environment, principal, unit fingerprint as
inputFingerprint), HTTPS `origin`, `definitionSnapshot`, ordered `events`,
`checkedAt`, and `sourceReference`. The definition snapshot uses the standard
scoped/page envelope with actual hcmLists fields ListId, Name, Active, Subscriber
and ObjectName. Require one exact active LEARNING / WORKER_ASSIGNMENT_EXTRACT
list. Do not substitute an Analysis, group or broader list.

Each captured event has `request`, `httpStatus`, `body`, and timezone-aware
`observedAt`. The first request must be POST to
`/hcmRestApi/redwood/11.13.18.05/workerListSearches` with only numeric `listId`.
Subsequent GET paths contain the immediately preceding extractionId encoded once
as an opaque path segment. Only an empty 204 after that chain is a local terminal
candidate; its target behavior still needs live qualification. A 404, denial,
timeout, data page or ambiguous initial empty response does not complete a list.
Cursor gaps must be under 60 seconds. All evidence must be at most 300 seconds
old, with at most 100 exchanges and 10,000 assignment rows. Do not automatically
restart expired or uncertain extraction calls.

PersonId and AssignmentId accept lossless JSON integers or decimal strings,
never floats or booleans. Duplicate/conflicting assignment IDs block; multiple
distinct assignments for one person collapse into one member while retaining
assignment provenance. totalResults is not used as a distinct-person count or
completion signal. Cursor IDs and unneeded worker fields do not enter proposals.

The final criterion remains ORA_FILTERED_LIST/sourceId using the selected ListId;
the evaluated members are preview evidence, not replacement ORA_PERSON children.
The proposal binds definition/extraction hashes, members, target, principal and
source input, and rechecks both definition and membership freshness. It discloses
that Fusion may re-evaluate the dynamic list at processing time. Local evaluation
does not establish that the administrator snapshot equals ESS visibility.


For the source-grounded sibling comparison and pre-/post-submit boundaries, see
[native FILE qualification](native-file-qualification.md).

## Work-ticket acquisition requirement

For the ticket selection, local proposals retain recomputed
`workTicketInputRequirements` and explicit unavailable dependency findings. The
[internal staged reader](work-ticket-input-readiness.md) can qualify existing
linked inputs only with current owner context and declared Core GETs. No local
proposal becomes liveReady; missing owner qualification remains a blocker.
