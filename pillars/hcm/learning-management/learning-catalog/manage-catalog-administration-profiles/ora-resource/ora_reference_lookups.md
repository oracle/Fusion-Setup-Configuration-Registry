# CAP root read contract

Only the declared standard shared GET client performs HTTP. No root PATCH item URL or Data Loader prerequisite is needed for collection retrieval. Use the current authorized metadata, not historical APEX display values. Product-specific unknowns remain unavailable in references/runtime-contract.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAP-NATIVE-OBSERVE | step | 770 | reference_lookup | passed->CAP-NATIVE-DESIGN | CAP-NATIVE-INPUT | stop | cap_native_file_workflow inspects selected canonical people and exact parent/criteria, embedded attachment metadata, fixed Common tracker/upload describe; shared GET only; declared exact criterion/attachment and enclosure readback |
| CAP-LQ-OBSERVE | step | 720 | reference_lookup | passed->CAP-LQ-DESIGN | CAP-LQ-INPUT | stop | Reuse declared lifecycle inspection GETs and refresh before freezing: complete canonical baseline, writable status, positive current native hints and zero usage for delete; retain source-attributed loader mapping evidence; no GET-to-write promotion |
| CAP-LIFE-OBSERVE | step | 620 | reference_lookup | passed->CAP-LIFE-DESIGN | CAP-LIFE-INPUT | stop | inspect_cap_lifecycle reads current root metadata, complete exact-number and returned canonical item, optional exact destination; active deactivation or nondeleted deletion also reads the advertised exact-parent userActionHints contract and rechecks baseline; hints never establish grants, provider absence or atomic protection; qualified owner evidence is assessed separately |
| CAP-LIFEV-CHECK | step | 690 | reference_lookup | passed->CAP-LIFEV-DONE | CAP-LIFEV-INPUT | stop | inspect_cap_lifecycle performs independent current source readback; positive deletion and processing/migration reports must bind original attempt; absence is not deletion and old root success is not correlation |
| CAP-ORG-READ | step | 510 | reference_lookup | observed->CAP-ORG-DONE | CAP-ORG-INPUT | stop | Shared GET only: documented /hcmRestApi/resources/11.13.18.05/hcmCountriesLov, departmentsLov, hcmBusinessUnitsLOV, legalEmployersLov; provider schema checked on returned fields; bounded100/page20pages2000rows120seconds, unique IDs; partial/unknown not complete; references/organization-discovery.md owns mappings and selection semantics |
| CAP-PDV-READ | step | 480 | reference_lookup | observed->CAP-PDV-DONE | CAP-PDV-INPUT | stop | cap_contributor_verification reuses shared direct-person inspection then canonical contributorPersonList describe/GET through shared client; personId and status string metadata; onlyData=false retains opaque @context.key row identity, never decoded or used as a person ID; hidden learnRelationRecordId is not requested; complete bounded pages and unique context keys required; root processingStatus separately read; no job/role/access inference |
| CAP-PDL-OBSERVE | step | 440 | reference_lookup | passed->CAP-PDL-DESIGN | CAP-PDL-INPUT | stop | Reuse direct-person shared inspection for fresh selection and complete parent/criteria baseline; shared load_business_object_schema without fallback must qualify contributor PARENT/LOCAL mapping and number-only canonical key |
| CAP-PERSON-OBSERVE | step | 400 | reference_lookup | passed->CAP-PERSON-DESIGN | CAP-PERSON-INPUT | stop | Add uses shared workersLov PublicPerson lookup; removal uses exact criteria_id/person_id equality from complete contributorCriteria without requiring current worker eligibility. Both require current parent canonical key and child metadata; removal requires item DELETE advertisement. Metadata-only inspect_lookup_contract stops before write design; see references/direct-person-contributors.md |
| CAP-BATCH-OBSERVE | step | 360 | reference_lookup | passed->CAP-BATCH-DESIGN | CAP-BATCH-INPUT | stop | Shared GET root metadata, complete exact-number baseline and fresh canonical item; writable requested attributes; rename duplicate checks; visibility inline enum or source-bound commonLookupsLOV LookupTypeFinder ORA_WLF_CAP_ADMIN_VISIBILITY complete bounded shared GET required |
| CAP-I-READ | step | 280 | reference_lookup | observed->CAP-I-DONE | CAP-I-PREREQ | stop | Bounded canonical root/child metadata and counts; unavailable children remain explicit |
| CAP-R-METADATA | step | 120 | reference_lookup | passed->CAP-R-GET | CAP-R-PREREQ | stop | GET root describe within60 seconds including auth; validate before collection |
| CAP-R-GET | step | 130 | reference_lookup | complete->CAP-R-DONE;partial->CAP-R-PARTIAL | CAP-R-METADATA | stop | Fetch exact matches or every accessible list page within bounded execution |
| CAP-CHECK-ROOT | step | 180 | reference_lookup | passed->CAP-CHECK-LOADER | CAP-CHECK-PREREQ | stop | Read root describe facts for write-contract assessment, never infer privilege/default semantics |
| CAP-CHECK-LOADER | step | 190 | reference_lookup | observed->CAP-CHECK-DONE | CAP-CHECK-ROOT | stop | Read advertised loader metadata and unique CAP registration; no template download, validation, upload or job |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| inspect_cap_lifecycle | Declared lifecycle inspection/preparation or verification branch | Exact source/replacement numbers and configured target | Shared GET root describe, bounded exact-number collection, then actual canonical item from returned key/self link; active deactivation or nondeleted deletion on preparation branch additionally reads advertised canonical-parent /child/userActionHints/describe and /child/userActionHints; re-read canonical source after observed hints; deletion preparation also reads advertised metrics describe and canonical root expanded metrics, requires unchanged root and complete singleton nonnegative whereUsedCount; verification and other operations retain root reads | Current root status, number/name/description/visibility/system-default; lossless optional ID; writable status/destination metadata; hint canManageLearningItem with onlyData=false for context identity and links | Complete unique number and canonical baseline equality; 120 seconds overall; child string/nonupdatable field and collection GET required; limit2 offset0, count exactly1, hasMore=false and matching same-origin canonical child key/parent; exact comma-delimited CAN_DEACTIVATE or CAN_DELETE token for the selected operation; no first-row or partial-page acceptance | Private baseline/key and digests; sanitized action_hints observed/unavailable, complete, can_deactivate and can_delete; no grants/provider-absence/atomic qualification; owner evidence remains required | Missing/denied/malformed/partial or conflicting hints block the selected deactivation/deletion preparation; missing child advertisement makes no child call; null/empty valid hint is observed denial; zero accessible source matches never prove unused; native unused-delete verification may confirm removal only after correlated HTTP204 acknowledgement |
| describe_cap_root | After read preflight | Confirmed configured origin and environment | GET /hcmRestApi/resources/11.13.18.05/learningCatalogProfiles/describe via core/fusion-api/rest-api-client/scripts/fusion_rest_client.py | Named Resources.learningCatalogProfiles attributes, collection GET and exact selector/finder metadata | cap_read.resource_description; stable text profile number, text display fields, GET advertised; exact selector queryable; number finder has explicit number argument | Only metadata-supported projection plus exact selector; optional expected ID validated independently | Missing or inconsistent metadata stops before business GET |
| read_cap_collection | After metadata | mode exact or list, optional exact text name or number, same headers/target | GET /hcmRestApi/resources/11.13.18.05/learningCatalogProfiles through the same shared client | learningCatalogProfileNumber,name,description,status,visibility,isSystemDefault,processingStatus where declared; identity required; optional learningCatalogProfileId only for expected-ID check | List uses onlyData,fields,limit,offset; exact name uses q name equality and client exact comparison; number uses findByLearningCatalogProfileNumber;learningCatalogProfileNumber=value plus independent number q equality scan, requiring equal identities | Exact matched/ambiguous/no_accessible_match; list items,count,pagination_completed,errors and retrieval_only/write_eligible=false | Exhaust pages before uniqueness/absence assessment; incomplete exact query fails. Listing preserves only verified complete pages and reports partial/failed; 401/403 is not zero matches |

## Contract Inspection

Contract inspection uses the existing describe_cap_root resolver for CAP-CHECK-ROOT.
CAP-CHECK-LOADER uses inspect_cap_registration below; it does not select a write.
The collection query includes ProductAreaCode is not null, as in the shared
find_business_objects root filter; exact discriminator equality narrows this to
CAP. BusinessObjectId is the lossless row identity for duplicate/loop detection.
Require the advertised findDataLoaderBos finder with no required arguments.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| inspect_profile_children | After exact-number inspection input and configured preflight | Confirmed target and unique current number; returned context key | cap_profile_inspection via shared GET root describe and exact number q; only advertised contributorCriteria, contributorPersonList, contentDefaults, certificates under canonical parent /child/name/describe and /child/name | Root public fields; reconcilePriority string and reconcileStartDate, reconcileEndDate, reconcileLastRunProcessDate datetime; child identities transient for counts only | Exhaust exact parent query; validate returned ISO date-plus-number or identical safe number-only key, never synthesize a date; require child GET and typed identity under inspection identity contract v2 below; reject duplicate/conflicting metadata and invalid values; bounded20pages2000rows and180seconds overall | Sanitized root fields with null distinct from missing; effective date when returned, otherwise server-current; per-child counts/partial/unavailable; never raw person/key/links, grants or completion inference | Missing canonical key forbids child calls; absent or conflicting identity schema prevents collection GET; unavailable children keep overall partial, no fallback |
| inspect_cap_registration | Read-only contract inspection after CAP root describe | Confirmed configured target; fixed learningCatalogProfiles discriminator | Shared fusion_rest_client.py GET /hcmRestApi/resources/latest/dataLoaderBusinessObjects/describe; public shared resolve_business_object with allow_aliases false and explicit shared-GET adapter for standard findDataLoaderBos query; then matched positive decimal BusinessObjectId detail | Named root describe; BusObjTopDiscriminator, BusinessObjectId ephemeral; detail ObjectType, ProductAreaCode, ServiceVersion, ValidOperations, EffectiveDated, TemplateFileName, UcmContentId presence only | Require collection GET/queryable string discriminator; bounded100/page20pages2000rawrows120seconds; shared exact discriminator and ID deduplication, distinct IDs ambiguous; typed page envelope and advancing offsets; no free-form URL; detail ID/discriminator match | Sanitized cap_write_contract.assess facts and per-operation blockers only; IDs and template reference never output; GET is not write privilege or template validation | Fail closed on absent, ambiguous, malformed, nonadvancing or incomplete registration; repeated same-ID finder rows at advancing offsets are allowed; no alternate client or guessed registration |

## Lookup Execution Rules

Profile inspection also projects sanitized root/child metadata facts (field names,
types, writable/required/key flags and advertised methods/actions). It reuses only
the same declared describe requests, adds no endpoint or write, and does not return
default values, URLs or grants. See cap_metadata_summary.py. These facts guide
operation qualification; they never satisfy write readiness by themselves.

The `inspect-update-contract` read-only specialization of CAP-I validates exact
number input through the same compiled read prerequisites. It reads root describe,
exhausts the number equality query and observes only declared root baseline fields.
It then GETs the returned canonical ISO-date/number item and the percent-encoded
number-only item through the same shared client, within 120 seconds total.
These two explicitly selected diagnostic paths are comparisons, not write routes.
A failed shared call stops comparison (no fallback), and sanitized failures do not
claim a particular HTTP status. Item GET success never establishes loader PATCH
mapping, omission semantics or write authorization. No child or arbitrary URL is
accepted. `cap_update_inspection.py` returns only projected metadata/baseline and
match summaries, not opaque context URLs, ETags or credentials.

| Situation | What Happens |
|---|---|
| Identity | Preserve text numbers; expected ID may be exact decimal integer read losslessly by Python or text, never float. Require exact expected ID when supplied; do not expose opaque item URLs. |
| Pagination | cap_read enforces count/offset/limit/hasMore, repeated identity and empty-more checks. A short page alone never establishes completion. Bound each shared-client subprocess including authentication/refresh by remaining time. |
| Access limits | Report caller-visible records only; server-current effective date, requested language or server default, non-snapshot pagination. Neither a complete list nor zero accessible matches proves tenant-global absence. |
| Baseline review | cap_proposal.baseline_candidates compares known root values and marks ownership/membership unverified. Seeded default is recognized only by isSystemDefault=Y, not its label. Inactive candidate can suggest activation, never execute it. |
| Inspection identity contract v2 | Redwood catalog-administration-profile-details-page.js constructDeletePayload and constructUpdatePayload use returned row.criteriaId in contributorCriteria item URLs. Fusion LearningContentDefaultRulesVO_Annotations.xml PrimaryKey names contentDefaultId; CapDefaultCertificatesVO_Annotations.xml PrimaryKey names certificateId. Current child describe must contain exactly one applicable identity of type string; an explicit contradictory key marker or different advertised keys is a conflict. No inference from mandatory, inCreate, field suffix or sourceId. Generic contributorPersonList counting has no identity fallback; its separate effective-membership reader uses the qualified opaque context key, never personId uniqueness. |
| Inspection value and result contract | Preserve server date strings including timezone and present null, without normalization or completion inference. Unsupported metadata is unavailable; wrong JSON value types fail. Only a complete child scan yields total_count; criterion rows are not effective people or access counts. Complete observed, no_accessible_match and ambiguous are successful read outcomes; partial/failed remain nonzero CLI outcomes. All envelopes retain task, target, terminal and limitations; never write eligibility. |

Organization boundary intake uses `cap_organization_discovery.plan_intake` to
select the existing organization read branch, without authentication or I/O.
Named groups are business labels. Unnamed country/department/business-unit/legal-
employer requests require candidate discovery and explicit selection under
references/organization-discovery.md; unknown boundaries require clarification.

## Security evidence boundary

The security branches consume sanitized attributed evidence, not live lookup
results produced by a CAP security client. Account resolution and effective-role
metadata must come from an already selected, qualified security workflow or
administrator evidence. Bind target, exact identity digest, source and timestamp;
complete inherited access is required before concluding absence. No guessed
user/role endpoint, OAuth shortcut or browser fallback is enabled. Common may
perform its own declared exact role/person identifier resolution after handoff.

CAP-PERSON-OBSERVE also supports the explicitly selected native-file read-only
specialization in `references/native-file-contributors.md`: canonical person IDs
only, metadata-gated WorkEmailAddress projection through the existing PublicPerson
finder, and the current exact-parent contributorCriteria describe's embedded
personListAttachment metadata. No email query, new service, guessed criterion
identity or mutation is selected by this specialization.
