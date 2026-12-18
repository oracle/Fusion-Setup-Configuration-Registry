# Job Mapping Reference Lookups

Apply the offering's [REST version and query compatibility preflight](../../../references/rest-query-compatibility.md)
through the selected owning workflow before any REST lookup request.

## HCM framework discovery

`MJM.HCM_FRAMEWORK` is the declared capability-discovery step for this task's
standard HCM REST lookup workflow. After input and environment/profile checks,
invoke the public standard Fusion REST CLI for the query-free HCM version
catalog on the configured `restBaseUrl`. This discovery GET deliberately uses
the server default and has no framework header. It needs no previously selected
framework version. Follow the core client's authentication workflow when needed.

Use the selected properties file and a new evidence path in the active project's
artifacts directory. Resolve these command variables from that workflow context.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/ --method GET \
  --properties "${FUSION_PROPERTIES:?selected properties file}" \
  --output "${HCM_VERSION_METADATA:?new project evidence path}"
```

Evaluate the saved response with Codex directives. Require a successful complete
catalog with an `items` array and exactly one entry whose `version` equals
`11.13.18.05`. In that entry, require `adf:extension.defaultFrameworkVersion`
and a nonempty `adf:extension.allowedFrameworkVersions` array. Accept positive
JSON integers or decimal integer strings, excluding booleans, fractional,
blank and nonpositive values. Normalize them to integers and require the default
to belong to the allowed versions. Select that advertised default as
`workflow_rest_framework_version`. The declared jobs lookup is unfiltered and
uses no `q` expression, so it requires no expanded-query minimum or independent
numeric version. Check the existing required job fields and effective context
after the read under the selected representation.

Retain the environment, configured HTTPS origin, selected profile identity
without secrets, HCM context root, resource release, acquisition time, catalog
artifact/hash, normalized default/allowed values and selected version in the
workflow's redacted preflight evidence. The header source is this resolver's
catalog selection. Every jobs page must use that selection explicitly through
the public client's `--header` option. For the first page use the following
command and advance `offset` through the complete collection.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/11.13.18.05/jobsLov --method GET \
  --properties "${FUSION_PROPERTIES:?selected properties file}" \
  --header "REST-Framework-Version=${workflow_rest_framework_version:?verified HCM catalog default}" \
  --query onlyData=true --query limit=100 --query offset=0 \
  --output "${JOBS_PAGE_OUTPUT:?new project evidence path}"
```

Start discovery for each new reference-acquisition phase, including a fresh
rerun. A resumed phase may reuse only its own verified saved catalog binding for
the unchanged target/profile. A target/profile change invalidates that binding
before another jobs request. A failed catalog read is `MJM.LOOKUP_UNAVAILABLE`.
Missing, partial, malformed, ambiguous or inconsistent catalog/version evidence
is `MJM.LOOKUP_INCOMPLETE`. Stop before jobs transport, retain the cause and mark
dependent reference/mapping checks Not assessed. Keep any explicitly governing
fixed owner policy authoritative. If it conflicts with this selected workflow,
hold for owner resolution before transport. A Data Loader header policy applies
to its delegated operations and supplies no version for this preparatory lookup.

The public [Oracle HCM framework version contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/Setting_the_REST_Framework_Version.html)
documents discovery at the context root and the explicit request header.

## FSCM export framework qualification

MJM.FSCM_FRAMEWORK qualifies the version policy for this task's delegated
shared.setup-export.task-level-export workflow before its first request.
After input and selected environment/profile checks, acquire the query-free
FSCM catalog through the public standard Fusion REST CLI. This bootstrap GET
deliberately omits the framework header and needs no prior version evidence.
Use the same selected properties file as the subsequent export owner.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/ --method GET \
  --properties "${FUSION_PROPERTIES:?selected properties file}" \
  --output "${FSCM_VERSION_METADATA:?new project evidence path}"
```

Evaluate the saved response with Codex directives. Require a successful complete
catalog and exactly one items entry for version 11.13.18.05. Require its
adf:extension.defaultFrameworkVersion and nonempty allowedFrameworkVersions.
Accept positive JSON integers or decimal integer strings, excluding booleans,
fractions, blank and nonpositive values. Normalize to integers and require the
default to belong to the allowed list. Evidence from HCM, a different release,
another target/profile or an earlier acquisition phase cannot qualify this read.

The selected export workflow's intentional policy is server_default: it sends
no REST-Framework-Version header. Record the advertised FSCM default as
fsm_effective_framework_version and actual_header as absent; do not pass the HCM
version, inject a header or change its transport. The export owner expects an
array for its newly created process child. Qualify only the legacy array
representation (advertised framework default 1 or 2). A default using the
version-3-or-later nested collection representation is MJM.EXECUTION_UNSUPPORTED
before export creation. This is a compatibility check on the discovered default,
not a version override or a request to retry with another allowed version.

Use the public exact-task export workflow with task code PJF_MANAGE_JOB_MAPPINGS,
the selected properties/project and the requested template or complete data mode.
Its task-code lookup uses a single TaskCode equality; its status/result reads
use onlyData and limit. No expanded q, child expansion or name-search fallback
is selected here. The qualified policy covers setupTasks, both native export
process/result collections and their FileContent/ProcessLog enclosures. Export
creation keeps that same owner policy and all normal approval/privilege gates.
Data Loader retains its own fixed header policy on its operations.

Before delegating, retain the environment, configured HTTPS origin, non-secret
profile identity, FSCM context root, exact release, acquisition phase/time,
catalog path/hash, normalized default/allowed values, effective version,
server_default selection and actual_header absent in the project's preflight
evidence. Record the public owner workflow and its verified header/query and
response-shape contract. Bind subsequent export ProcessIds and downloaded
artifacts to this evidence. Compare the selected origin/profile and actual
adapter policy with that binding before every delegated request, including
status, results and enclosure downloads. An unexpected explicit header or owner
contract change holds MJM.EXECUTION_UNSUPPORTED for owner resolution.

Acquire fresh FSCM evidence for each new export-acquisition phase, including
the independent after-export used for acceptance and a new recovery phase.
Within a resumed phase reuse only its verified binding for the unchanged
target/profile and original process/mode. A changed context invalidates it.
When verification resumes an existing process, qualify the read and continue
that process through the public result workflow; do not create another export
or replay an import. A catalog failure is MJM.LOOKUP_UNAVAILABLE. Missing,
partial, ambiguous or contradictory catalog/binding evidence is
MJM.LOOKUP_INCOMPLETE. Stop before export transport, preserve the cause and mark
dependent baseline, absence, preparation and saved-state checks Not assessed.

The [Oracle Common Features 26D framework contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Setting_the_REST_Framework_Version.html)
documents context-root default/allowed discovery, deliberate server-default
behavior and the nested-child representation change. The owning export workflow
remains responsible for all export transport and persistence.

## Live Lookups

| Rule ID | Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|---|
| MJM.FSCM_FRAMEWORK | resolve_job_mapping_fscm_framework | After valid input and before any delegated task export request; again for each later export-acquisition phase | Selected trusted environment, configured restBaseUrl, authorized profile, exact task and new project evidence path | GET /fscmRestApi/resources/ through core.fusion-api.rest-api-client standard Fusion REST workflow; query-free bootstrap with server default and no framework header | items[].version; matching entry's adf:extension.defaultFrameworkVersion and adf:extension.allowedFrameworkVersions | Apply FSCM export framework qualification above. Require one exact release, valid default/allowed values and membership; the discovered default must preserve the export owner's legacy process-child array representation. Verify same target/profile/phase and the owner's absent-header policy before delegation | fsm_effective_framework_version, server_default policy, actual_header absent and target/profile/phase-bound catalog and owner-contract evidence for exports and later readback | Failed read: MJM.LOOKUP_UNAVAILABLE. Missing, malformed, conflicting or incorrectly bound evidence: MJM.LOOKUP_INCOMPLETE. Incompatible default representation or changed adapter policy: MJM.EXECUTION_UNSUPPORTED. No export, dependent baseline or preparation proceeds |
| MJM.HCM_FRAMEWORK | resolve_job_mapping_hcm_framework | After valid input, before the first jobs lookup in each reference-acquisition phase | Selected trusted environment, configured restBaseUrl, authorized OAuth profile and new project evidence path | GET /hcmRestApi/resources/ through core.fusion-api.rest-api-client standard Fusion REST workflow; query-free capability discovery with the server default and no framework header | items[].version; matching entry's adf:extension.defaultFrameworkVersion and adf:extension.allowedFrameworkVersions | Apply HCM framework discovery above. Require one exact release entry, valid positive integer versions and membership of the default in allowed versions. Select the advertised default for the unfiltered jobsLov read and bind it to this phase, origin and profile | workflow_rest_framework_version and redacted catalog acquisition, release, default/allowed and header-source evidence | Failed read: MJM.LOOKUP_UNAVAILABLE. Missing, partial, malformed, conflicting or ambiguous evidence: MJM.LOOKUP_INCOMPLETE. No jobs request or dependent matching/preparation proceeds |
| MJM.JOBS | resolve_job_mapping_jobs | Before defaults and mapping decisions | Selected trusted environment and identity, desired and expected-current business choices per record; current target effective context; owning workflow's resolved framework-version policy and preflight evidence | GET /hcmRestApi/resources/11.13.18.05/jobsLov through core.fusion-api.rest-api-client standard Fusion REST workflow; apply the workflow-resolved REST-Framework-Version consistently on every page; onlyData=true; limit=100; offset=0 | JobId, JobCode, JobName, SetId, SetCode, SetName, ActiveStatus, EffectiveStartDate, EffectiveEndDate; count, hasMore and pagination | Complete the version preflight in Lookup Execution Rules before transport. Read every page in the required current scope, advancing offset until hasMore=false. An unfiltered complete collection supports exact-name resolution when codes are unknown. Resolve set code or exact set name and then exact job code, otherwise exact job name. Preserve code case. Match within that set; distinguish job identity from repeated dated versions. Establish exactly one current version/identity, ActiveStatus A and applicability in the verified target context. Conflicting duplicates are incomplete evidence; never choose the first row or infer current eligibility from CSV dates | For every record and role: exact job/set identities, portable codes, business names, active status and current source-version dates; retained version/header/query evidence | No complete exact combined job/set match: MJM.REFERENCE_NOT_FOUND in the verified scope, not proof that the set itself does not exist. Several distinct identities: MJM.REFERENCE_AMBIGUOUS. Confirmed inactive or outside verified dates: MJM.REFERENCE_INELIGIBLE. Missing eligibility evidence: MJM.VERIFICATION_UNAVAILABLE. Failed read: MJM.LOOKUP_UNAVAILABLE. Partial/contradictory read or unresolved version preflight: MJM.LOOKUP_INCOMPLETE |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_job_mapping_baseline | Before no-match, existing-key, shared-target or cross-set destination decisions | Complete current exact-task data export, including verified zero rows acquired through shared.setup-export.task-level-export; original acquisition context and hash | Parse every native row and retain all 16 fields. Match From Job plus all three mapping sets; compare all six references. Require job-owning sets to equal their mapping sets. Retain all original rows, not only a filtered UI view. Index every requested key against the same baseline and the complete resolved request to detect duplicate keys, shared-target conflicts and different destinations across Intermediate Job Sets. Same Intermediate Job within a triple must agree on To Job. Update saved-peer checks exclude only this same key; other requested update rows remain saved peers. For the same From Job identity and To Job Set, compare To Job codes across Intermediate Job Sets | Complete mapping collection, exact match count, shared targets, cross-set destinations and protected original rows | A verified absent key permits further create checks. An exact existing match is read-only. Create holds changed existing values. Update requires exactly one existing key and resolved expected-current Intermediate/To codes equal to its saved values; absence is MJM.UPDATE_TARGET_NOT_FOUND and mismatch is MJM.STALE_UPDATE. Contradictions, duplicate keys or incomplete scope hold the request; missing exports never establish absence |
| resolve_job_mapping_native_context | Before preparing a create or update package | Original current exact-task template and complete data baseline, including verified zero rows from the export owner, plus independently verified job references | Bind original hashes, target, completed exact-task metadata and identical nonblank release. Require exactly PJF_JOB_MAPPING.csv and ASM_SETUP_CSV_METADATA.xml; the reviewed physical 16-column header and metadata string/date types. Use SysEffectiveDate from populated baseline rows. For a verified zero-row baseline acquired through completed setupTaskCSVExports data mode, use the calendar date of ProcessDate in its single MigrationProcessCSVMetadataVORow and require ProcessType EXPORT in that record. Retain the owner acquisition receipt and validate original hashes, exact task, target, release, schema and complete unfiltered scope first. Reject missing, duplicate, malformed or conflicting date evidence. Preserve the server calendar date without timezone conversion. The template timestamp and workstation clock supply no fallback. Native preparation independently derives and verifies this context. The task helper verifies snapshot/native baseline equality and copies metadata unchanged | Original template/baseline bindings, native row shape, date context and current job-version dates | Unavailable, contradictory, stale or differently scoped context, or zero rows without qualified owner ProcessDate evidence holds preparation with MJM.NATIVE_CONTEXT_UNVERIFIED or the applicable read failure. Do not invent a date, change metadata or use another target's package |
| resolve_job_mapping_saved_state | Later authorized verification | Original complete baseline, prepared proposal, original request status/diagnostics and a fresh independent complete after-export from the export owner | Invoke the task CLI with --reconcile, --baseline, --after and --environment. It checks proposal/original hashes, exact task/target/release, every original key and all six references/source job-date fields, ignoring only the export system-date representation. Create requires exactly the proposed new keys. Update verifies selected original preimages against the bound baseline and exactly the selected complete-row replacements; require identical key set and row count and preservation of every unselected original row. Require exact expected values, no duplicates and no unexpected additions. Exact matches remain protected baseline rows. Report per-key comparisons and missing/unexpected keys, including partial saved outcomes. Use VERIFIED reconciliation plus terminal native results as acceptance for single, bulk and first creation. Retain result with owner request identifiers | VERIFIED or MISMATCH, requested-key comparison and original-row preservation | Failed or incomplete readback is MJM.VERIFICATION_UNAVAILABLE, not absence. Missing/mismatching state remains unverified. Reconcile original outcomes before any corrected request |

## Lookup Execution Rules

For change-only-one-job business intake, use resolve_job_mapping_baseline to
establish the selected saved pair and resolve both portable references through
resolve_job_mapping_jobs. Return the known current pair and retained desired
choice to defaulting. An explicit expected-current value remains a comparison
input, not a value to replace from the read. This adds no endpoint or write route.

| Situation | What Happens |
|---|---|
| Framework version authority | The selected standard HCM lookup workflow obtains its version through resolve_job_mapping_hcm_framework before constructing a jobsLov request. The standard Fusion REST CLI passes this value through its documented --header option. The resource release segment 11.13.18.05 is not a framework version. A governing fixed owner policy remains authoritative; conflicting policy holds for owner resolution |
| Declared HCM discovery and server default | MJM.HCM_FRAMEWORK explicitly selects the query-free HCM catalog GET above with the server default, including the core client's normal authentication when needed. This is the first HCM acquisition step and requires no prior HCM default/allowed evidence. Subsequent jobs reads require its verified target/profile-bound result and an explicit framework header. An FSCM catalog or another target/profile cannot supply it |
| HCM version and query evidence | Retain the HCM catalog acquisition binding, selected version, header source and unchanged unfiltered query form. Compare the actual outgoing header with that evidence before every jobs page. Among HCM reads, only the query-free discovery GET omits the header. Do not omit it on a jobs lookup |
| Unresolved version preflight | Failed discovery follows MJM.LOOKUP_UNAVAILABLE. Missing, contradictory, wrong-family or differently scoped version evidence follows MJM.LOOKUP_INCOMPLETE before jobs transport. Mark dependent reference, matching and preparation checks Not assessed. Do not guess a version, report a missing job, add q filters or retry with another version |
| Delegated export and result reads | Before task discovery, template/data export, polling, results or download, require resolve_job_mapping_fscm_framework for the selected export phase. Use its qualified intentional server_default policy and absent header, including fresh qualification for the independent after-export. Keep HCM discovery and Data Loader's fixed policy separate. A governing required-header policy or incompatible adapter holds MJM.EXECUTION_UNSUPPORTED; do not change clients or inject a pillar transport |
| Authority and freshness | Owner-acquired current target reads establish facts. A caller-supplied JSON file, complete flag, historical export or synthetic unit fixture cannot authenticate present state. Bind acquisition target, task, context, time and hashes before local planning |
| Pagination | Follow all trusted configured-origin pages; reject missing progress, loops, missing fields, truncation and contradictory identities. Apply exact scope after collection. An unsuccessful or partial read cannot establish zero matches |
| Current effective context | Use the verified current job context, not a requester-supplied historical/future CSV date. Unknown date context is unassessed eligibility. A succeeding version is not an expired definition |
| Native field ownership | Migration reference columns identify the three job versions. They are not mapping lifecycle dates or writable HCM definition attributes |
| Task Hook and approval timing | Complete references, original exports and task checks before immutable preview. After approval, use Data Loader's bound-artifact continuation; do not refresh or rebuild the approved input |
| Consolidated causes | Retain business choices. Report unavailable, incomplete, zero-match, ambiguity, proven ineligibility and missing eligibility evidence distinctly. Group a shared established cause once and mark its dependent checks Not assessed |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJM.FSCM_FRAMEWORK | step | 12 | reference_lookup | resolved->MJM.HCM_FRAMEWORK;issues->MJM.ERROR | MJM.INPUT | stop | Invoke resolve_job_mapping_fscm_framework before every delegated export-acquisition phase; retain verified target/profile-bound exact-release catalog evidence and the compatible intentional server-default owner policy before any export request |
| MJM.HCM_FRAMEWORK | step | 15 | reference_lookup | resolved->MJM.JOBS;issues->MJM.ERROR | MJM.FSCM_FRAMEWORK | stop | Invoke resolve_job_mapping_hcm_framework through the public core REST CLI to acquire the query-free HCM catalog, select its verified exact-release default and retain target/profile-bound evidence before any jobs lookup |
| MJM.JOBS | step | 20 | reference_lookup | resolved->MJM.DEPENDENCIES;issues->MJM.ERROR | MJM.HCM_FRAMEWORK | stop | Require the successful HCM framework discovery binding and pass its selected version explicitly on every jobs page through the public core REST CLI; retain the complete current collection for all desired roles and expected-current edit roles before dependent checks |
