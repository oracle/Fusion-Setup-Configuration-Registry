# Analysis report audience contract

As of 11 November 2026, existing **Analysis report criteria** are supported for
administrator profile creation, alone or mixed with other released audiences.
This is source-backed implementation with local regression coverage, not live
Fusion assignment acceptance. Required/Voluntary and Once/Continuous follow the
administrator matrix; Events retain Once-only processing and specific Required
deadlines. Report authoring, folder changes and lifecycle mutations are outside
this route. No report-based assignment was loaded during this development work.

## Product and source evidence

The latest available HCM readiness release checked for this review was 26D.
The cumulative [Oracle Learning guide](https://docs.oracle.com/en/cloud/saas/talent-management/famla/create-learning-audience-analysis-reports.html)
requires a **PersonID** column and subject-area analyses; Simple Logical SQL
analyses are unsupported. The [profile option guide](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/profile-options-for-oracle-learning.html)
describes WLF_RBA_BI_FOLDER and specialist folder/report access. Catalog visibility
is not proof of execution rights, a valid PersonID projection, eligible learners
or a nonempty result. Existing report owners remain responsible for that setup.

Authenticated source inspection on 10 November 2026 established:

- HCM VBS Main-HCM-Learning / learning-administration-ui, main, index
  2026-11-10 14:06:20 UTC. Analysis catalog OpenAPI (maintainer source evidence retained outside distribution),
  revision 0800cf13b96326a872949ec2ea1b1206d13f59e6, declares POST
  /hcmRestApi/redwood/11.13.18.05/analysisReportList, offset/limit input,
  analysisReportPath plus analysisReports output, and x-vb actionHint getMany.
  Each report has analysisReportName, lastModifiedDate and owner.
- Assignment UI `extension1/sources/ui/self/applications/learning-assignments/flows/main/pages/assignment-details-page-chains/getAllAnalysisReportLists.js`,
  revision ff2894863502d084fb3cc8ba5f086a19e57c1747, lines 25–37, sends
  offset 0, limit 25 and searchTerm through that POST operation.
- ADEHub label FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261028.1142, not asserted
  latest or deployed. Under `fusionapps/hcm/components/hcmLearn/grow/indexSearch/publicModel/src/oracle/apps/hcm/wlf/grow/indexSearch/publicModel/`,
  `analysisReportList/handler/AnalysisReportListHandler.java` revision
  st_fusionapps_pt-v2mibhcmbronze/1 obtains WLF_RBA_BI_FOLDER (default
  /shared/Custom/Human Capital Management/Learn), strips that folder from names,
  sorts the catalog and uses an inclusive offset+limit end: up to limit+1 rows.
  `WlfGrowIndexSearchService.java`, revision /19, lines 486–551 binds the JSON POST.
- Under `fusionapps/hcm/components/hcmEngagement/learn/core/model/hcmEngmtLearnCoreModel/src/oracle/apps/hcm/engagement/learn/core/model/util/otbi/`,
  `AnalysisReportHandler.java`, revision /25, getOTBIFolderContentsForJerseyApi
  reads direct catalog children (no recursion or link resolution), retaining
  OBJECT items with the analysis signature. getSoapConnection binds the cached
  BI connection to the current security username. Connection/catalog exceptions
  can be logged and returned as an empty list: empty is not authoritative absence.
- `fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/events/assignments/profiles/persistence/DefaultAssignmentProfilePersistenceHelper.java`,
  revision /37: initAnalysisDestination, lines 632–666, derives the destination
  from reportName. Lines 783–789 and 853–869 require the name and check the exact
  configured folder/name. The child therefore carries ORA_DEST_ANALYSIS and
  reportName, without a caller destination ID, number or generated criterion ID.

These are source facts, not target privilege or deployment evidence. Fresh target
metadata and successful current reference reads remain mandatory. A public REST
schema's required type-ID declaration never permits fabricating that ID. If the
current registered loader cannot accept the name-only child and parent import-key
binding, stop with the metadata mismatch before preview; do not use direct REST.

## Declared catalog reference step

### Exact name or full catalog path input

`analysis_reports.resolve` accepts the exact name or an absolute catalog path
such as `/shared/Custom/Human Capital Management/Learn/Safety audience`.
The example folder is not a default to assume. Optional `identifier_kind` is
`Report name`, `Report path` or blank; blank infers a path from a leading slash.
An explicit kind must match the supplied shape. A numeric string can be a literal
report name; it never selects report-ID resolution.

`report_reference` validates the input locally and separates the final name from
its parent path. Preserve exact case, spaces, Unicode and percent characters.
Do not trim, URL-decode, normalize dot segments, interpret a browser URL, follow
links or recurse. Empty/dot path segments, duplicate separators, backslashes,
control characters and paths without a report name are rejected before calls.

Use the same declared Core catalog query with only the exact name in searchTerm.
For every response, compare the supplied parent with `analysisReportPath` from
that current response. It must match exactly; a prefix or a nested subfolder is
not sufficient. `ANALYSIS_REPORT_FOLDER_MISMATCH` stops the lookup without
retrying by name or querying another folder. Both positive reads remain required;
folder/report changes, denial and inconclusive empty responses retain their
existing blockers. No new endpoint, privilege or product default is introduced.

Keep the original name/path in the private workbook/business input and live
`AudienceDraft`. After resolution, pass the canonical observation through
`CapturedMixedAudience`; its native criteria carry only reportName. During
`AudienceDraft.bind_resolved`, the verified source's full reportPath must equal
the original path and both criteria/source names must equal its final component.
The existing current-reference and capture checks remain mandatory. The proposal
retains the original input and resolved folder/name; neither is permission to
load. Name and path references to the same report share one canonical identity
and are rejected as duplicates in a single profile. Input edits invalidate the
previous binding and proposal. Refresh using the original reference.

This extension completes path input handling only. It does not add arbitrary
report IDs, live definition retrieval, report execution or mandatory advance
learner counts. Current source contracts already establish configured-folder
name lookup and name-only creation. Live path-based create acceptance remains
unverified; the input/resolver/proposal/capture/readback chain is tested offline.

### Browse/search before choosing an exact name

During bounded intake discovery or the gated reference step,
`analysis_reports.browse` selects the existing
Core catalog POST for one page of candidates. Send `offset`, `limit: 25`, and
`searchTerm` (blank for browsing, or the user's search text). Show readable report
names with owner/modification context when needed. Keep the returned context,
folder, search term, `seen_names` and `next_offset` privately for **More**. Advance
by the actual response length, including limit+1; do not infer the last page from
a short nonempty response. Keep a search within 40 pages/60 seconds, allow an
explicit subsequent More interaction to start a new bounded window, and stop on
folder drift, duplicate names, failed reads or changed target/principal. Reset
pagination when the search changes. An empty page is inconclusive, never proof
of no reports or permission to use a different service.

Browsing returns selection candidates, not verified identities or catalog
completeness. Pass each selected literal name to `resolve` below, independently
verify it, and add it to the same retained audience list. Support several reports
and mixtures with other released audience types. Do not flatten reports into
people, infer learner counts from catalog rows, or treat a displayed page as a
complete inventory.

Candidate browsing binds origin, environment, verified principal and Evaluate As;
it need not wait for a learning-item identity or exact report name. It requires
the active project Run Book, ready Profiles task and reference-read access. This
limited selection step does not pass execution-scope validation. `resolve` below
still requires the full selected-learning context after completed scope checks.

### PersonID definition checks

The catalog response has no column definitions. `assess_definition` can inspect
supplied UTF-8 analysis XML locally, using provider-qualified exact
`(subject area, column expression)` bindings for PersonID. Captions, generic
numeric columns and Person Number do not establish equivalence. No binding for
the subject area means **Unable to verify**, not a guessed match. The parser
supports simple subject-area criteria only; unsupported/ambiguous shapes and
unreadable input stay unverified. Simple Logical SQL criteria are **Invalid**.

When a definition source is supplied for the request, pass it to connected
`review_for_proposal(report_definitions=...)`, keyed by audience reference. Each
entry contains `report_path` matching the selected observation, XML `content`
bytes and qualified `person_id_bindings`. Known missing PersonID or unsupported
SQL blocks the proposal. Unreadable/unknown definitions retain an explicit
warning and the released route's existing limitations; strict mode keeps its
own provider gate. Do not silently discard an invalid supplied definition.
Keep XML, mappings and assessments private, like the rest of the proposal.

A local **Valid** result describes the supplied definition only:
`live_verified=false`, with report execution still unverified. This package
does not have a qualified live Fusion OTBI definition reader. Current Oracle
Analytics [WebCatalogService documentation](https://docs.oracle.com/en/cloud/paas/analytics-cloud/acsdv/c_webcatalogservice_service.html)
documents XML object retrieval, but does not establish Fusion OTBI availability,
authentication or caller scope. Adding a live reader requires the Core owner to
qualify those contracts, exact projected PersonID mappings, report-version
binding and same-principal access first. Do not call BI SOAP or invent a new
REST endpoint as a fallback. Public Learning guidance remains the cumulative
current guide linked above; latest HCM release checked is 26D (11 November 2026).

At LAP.RESOLVE_REFERENCES, select resolve_assignment_analysis_report only after
normal ready-task, target, verified OAuth identity and reference-read privilege
checks. Call `analysis_reports.resolve(reference, context=..., identity=...,
core_query=...)`. Context binds HTTPS origin, environment, principal, effective
Evaluate As and learning item; identity comes from the same verified Core session,
not an input spreadsheet. Keep all observations and report names private.

The host callback uses **core.fusion-api.rest-api-client** / standard Fusion
REST with POST at the exact source-qualified path above, JSON body
`{"offset":0,"limit":25,"searchTerm":"<exact report name>"}` and Framework 9.
This specific POST is a read-only catalog query, not report execution or profile
creation. Use Core's configured-origin pinning, write-redirect rejection, bounded
timeout and normal single auth refresh policy; the helper never retries a failed
call. HTTP failures must raise, not return a pretend JSON success. Core retains
redacted HTTP/auth diagnostics. No alternate endpoint, direct BI call, broader
principal or browser fallback is selected.

The reader compares literal case/space-preserved names, advances by actual page
length (including limit+1), rejects duplicate names, malformed pages and folder
changes, and uses a shared 60-second default deadline and 40-page per-pass cap.
Once an exact direct-child name is found, it independently repeats the search and
requires identical folder/name/owner/lastModifiedDate. Wildcards in a name cannot
turn other matches into a selection. No match, empty response, denial, exhausted
budget or disappearing report blocks as unresolved; it does not prove absence,
create a report, select another analysis or infer zero learners. The positive
observation is complete for **exact identity**, not complete catalog enumeration.

## Preparation, approval and results

Use `CapturedMixedAudience` even for one report. Each selection is
`{reference, type: ORA_DEST_ANALYSIS, report: <resolved observation>}`. Retain its
private context and use `population()` through the existing Core source route.
All report selections must share the same configured folder/context. Native rows
contain reportName and the exact parent import key; reportPath stays in private
evidence. Duplicate exact names are blocked; batch planning separates collisions
across profiles without changing a mixed profile into multiple profiles.

Before proposal/capture, resolve again and supply fresh `reference_observations`
for every source (at most five minutes old). Review requires unchanged report
identity and catalog metadata, including for strict evaluation. A changed report
requires revised preparation. Show the exact report/folder and these limits:

- Catalog identity/access verified; report execution and PersonID eligibility
  are not independently verified by this lookup.
- On the ordinary released native route, Fusion expands the report during
  processing. Eligible counts and overlap are unknown in advance; requirements
  audience compliance is partial. Never flatten the report into Person/FILE rows.
- Explicit advance-count or strict requirements select fdd_strict and require a
  separately qualified secured, complete PersonID population provider. This
  package does not implement that BI executor. Failed, empty, incomplete or denied
  preview evidence cannot be discarded or downgraded to native expansion.

Core's current schema checks, business rules, immutable capture and single
contextual load approval remain authoritative. Call bind_capture on the entire
actual native population. The local scope check alone never proves privileges.

After attributable terminal processing, use receipt-bound complete profile,
criteria and assignment-record reads through the existing Core route. Include
reportName and generated destination/criterion IDs on saved criteria. Resolve
report identity again; pass report_observations, context and time to the mixed
reconciler. It checks the current report, exact saved name, generated positive
IDs, profile/item links, unique complete learner union and per-criterion bounds.
Do not add overlapping criterion counts. Failed/placeholder/partial results remain
visible. Zero is NO_WORK only after complete successful processing/readback;
loader success alone is insufficient. Matching records do not establish an
independent report population, future Continuous cycles, ingestion or search.

If a report criterion count differs from the unique learner union, preserve the
observed successful, duplicate/error and pending results alongside the count
discrepancy. The reconciler keeps the overall outcome UNVERIFIED/nonzero and
ingestion ineligible; it does not infer that the report is invalid, that rows
equal distinct people, or that learners are missing. The Learning integration
owner must establish count semantics and completeness before attributing the
problem to the report owner or changing the count rule. Never replay creation.
