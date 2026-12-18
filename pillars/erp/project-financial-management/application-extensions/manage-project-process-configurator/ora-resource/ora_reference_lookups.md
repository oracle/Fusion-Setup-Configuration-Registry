# Reference Lookups

Delegate live reads through core.fusion-api.rest-api-client using the selected target and its authentication workflow. Preserve returned links; finish all pages before deciding uniqueness/absence. Reuse completed reads only within the same validation run, target, identity, process and language.

Resolve sources locally first from the process-specific JSON in this directory:
[PJB_BILLING](PJB_BILLING.json), [PJB_REVENUE](PJB_REVENUE.json),
[PJC_BURDEN_GROUPING](PJC_BURDEN_GROUPING.json), and
[PJC_CAP_LINE_GROUPING](PJC_CAP_LINE_GROUPING.json).
Read only the selected process. A unique matching source supplies its canonical
Name, code, datatype and filter inventory without a live source LOV request.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_process_business_code | Each parent | Supplied code or exact meaning, target, language, effective date | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ORA_PJB_PROC_CFG_BUSINESS_PROC/child/lookupCodes; alternatively returned BusinessProcessVA LOV link | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | One exact code/meaning pair; supplied code and meaning must agree; enabled and effective | BusinessProcessCode and canonical BusinessProcess | PPC_REFERENCE_NO_MATCH or PPC_REFERENCE_AMBIGUOUS only after complete successful read; failed/denied/incomplete lookup is PPC_REFERENCE_UNAVAILABLE |
| find_process_configurator | Existing identity, create absence, validation/readback | OriginalName or ExistingConfiguratorId for Update; proposed Name for Create; process | GET /fscmRestApi/resources/11.13.18.05/projectProcessConfigurators; follow item and SourceAsgnmts child links | ConfiguratorId, Name, BusinessProcessCode, BusinessProcess, ActiveFlag, UserConfiguration; SourceAssignmentId, Alias, SourceName, UserFilter; returned concurrency metadata | Update: one existing ID or exact OriginalName, supplied locators must agree, process immutable. Create: exact global proposed Name. Never use RequestedName as the Update baseline. Child belongs to parent; complete all pages | Existing parent/child baseline and preservation mappings | Create may have zero matches; update requires exactly one. Conflicting ID/process is PPC_IDENTITY_CONFLICT; no upsert inference |
| check_process_configurator_proposed_name | Create or explicit rename | Proposed Create Name or RequestedName, selected existing ID on rename | GET /fscmRestApi/resources/11.13.18.05/projectProcessConfigurators | ConfiguratorId, Name | Exact global proposed Name across processes; complete all pages; exclude only selected existing ID | Name availability distinct from baseline identity | Zero other matches is available; any other match is PPC_IDENTITY_CONFLICT; incomplete read is PPC_REFERENCE_UNAVAILABLE |
| resolve_process_sources_live | Only when the local source resolver needs an unlisted source, concrete target-conflict reconciliation, or an environment-specific identity required by the selected operation | Validated process, source code or Name, existing contextual link | Follow returned ConfiguratorSourcesVA LOV under /projectProcessConfigurators/{ConfiguratorId}/child/SourceAsgnmts/{SourceAssignmentId}/lov/ConfiguratorSourcesVA | BusinessProcessCode, Name, ProcCfgSourceCode, ProcCfgSourceId, ProcCfgSourceType | One exact source within parent process; preserve canonical Name and whitespace; exhaust pages | Canonical SourceName, source code, required target ID and classification | Hold only the dependent unresolved reference if this required lookup is unavailable. Do not create dummy setup. An optional failed lookup is not evidence that a unique seed match is missing or ineligible |
| find_active_grouping_peers | Grouping activation or active edit | Exact grouping code, current ConfiguratorId | GET /fscmRestApi/resources/11.13.18.05/projectProcessConfigurators; q=BusinessProcessCode='{code}';ActiveFlag=true using supported query encoding | ConfiguratorId, BusinessProcessCode, ActiveFlag | Separate Burden/Asset scopes, exclude current identity, complete pages | Other active peers | Different active peer is PPC_ACTIVE_CONFLICT; incomplete/security-trimmed visibility cannot prove absence |
| resolve_create_languages | Create when qualifying translation generation or when the established native field mapping requires a language code | Selected target, optional source language | GET /fscmRestApi/resources/11.13.18.05/languagesLOV through core.fusion-api.rest-api-client; onlyData=true; fields=LanguageCode,Description,InstalledFlag,ActivationStatus; paginate through hasMore=false | LanguageCode, Description, InstalledFlag, ActivationStatus | Follow Create Language Evidence below | Target catalog and applicable source code | Denied/incomplete reads, duplicate codes or unresolved required language block only the dependent preparation or verification |

## Create Language Evidence

Use the configured target with REST-Framework-Version 9. Complete all pages
and require a nonblank unique Fusion `LanguageCode` for every row. Record the
target, lookup time, base and installed language codes, and selection
provenance. `InstalledFlag=B` identifies the base language and `I` an
additional installed language. Match an explicit choice to one base or
installed language by exact Fusion code or exact returned description. When a
source code is needed and no choice was supplied, use the single base language.
If that default is unavailable, ask for an explicit installed language. Hold a
denied, partial or conflicting catalog read as unresolved. Preserve the
returned activation status; use the Fusion code rather than an ISO code,
browser locale, hard-coded `US` or a value copied from an existing configurator.

Use the catalog to choose a code and identify the language scope for independent
readback. It does not prove which CSV cells require a code, whether a
header-only translation member generates records, or whether generated rows
contain localized text. Establish those behaviors from task-specific native
evidence and exercise them independently for each supported process and
language configuration. When permitted readback does not expose the language
rows, retain that verification gap instead of assuming the importer generated
them.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_process_sources | Every source selection, before considering a live source LOV | {BusinessProcessCode}.json in this ora-resource directory; validated process and supplied source code or exact Name | File and source BusinessProcessCode must equal this parent. Require one exact ProcCfgSourceCode or Name match; supplied code and Name must agree. Preserve canonical Name and whitespace; retain seed release | Canonical SourceName, source code, source classification, DataType and scoped filter inventory | Multiple matches are PPC_REFERENCE_AMBIGUOUS; never choose another process's row. For a missing/unreadable reference, unlisted source or concrete target conflict, use resolve_process_sources_live only when a supported context exists; otherwise report the unresolved reference. No live check is required for a unique seeded match without a concrete conflict |
| resolve_process_filter_catalogue | Source datatype or supplied filter eligibility checks | Product seed authority: {BusinessProcessCode}.json, relative to this resource folder; validated process and canonical source code | Require file BusinessProcessCode and source BusinessProcessCode to equal this parent; exact ProcCfgSourceCode match, then source-specific filter code or exact Name. Read DataType from the matching source/filter definition. Retain seed release; reconcile an observed target conflict | Source DataType, permitted filter field/code, filter DataType and process/source ownership | Missing/unreadable/wrong-process seed file or unresolved source is PPC_REFERENCE_UNAVAILABLE; multiple definitions are PPC_REFERENCE_AMBIGUOUS. A filter absent from the complete matching source definition is ineligible. Do not demand a REST filter endpoint or invent a datatype |
| verify_native_preservation_baseline | Preservation-dependent Update | native_preservation_baseline populated export acquired or supplied under the Native Preservation Evidence contract; current target/task/identity and REST baseline | Require verified provenance, digest, freshness, matching original identity and complete native parent/source/translation rows under that contract; a template or REST-only baseline cannot match | Verified native preservation rows and provenance for preparation and after-state comparison | Missing/stale/incomplete artifact is PPC_REFERENCE_UNAVAILABLE; absent or ambiguous original identity is PPC_IDENTITY_CONFLICT; hold the dependent Update |

## Native Preservation Evidence

This is artifact acquisition through the declared shared workflow, not a new
Fusion REST lookup or authority inferred from user-entered values. For a
preservation-dependent Update, require a supplied current populated task export
with provenance, or acquire it through shared.setup-export.task-level-export
using its documented data-export mode under the selected project, target and
task. Apply Export artifact safety in ora_error_handling.md before acquisition;
this handoff does not redefine storage rules. A template-only export is
insufficient. Inspect native ZIP contents without extracting files or replacing
the source artifact. Verify the native metadata, release, timestamp, completed
export identity, artifact SHA-256 and original identity against the current REST
baseline; reconcile stale or inconsistent evidence before preparation.

Require complete selected-parent/source/translation rows, including all installed
languages, Description and SourceLang. Retain them in task context as
native_preservation_baseline. Missing evidence is PPC_REFERENCE_UNAVAILABLE;
no-match/ambiguous native identity is PPC_IDENTITY_CONFLICT. Acquire or verify a
separately supplied populated after-export for the same identities when preserved
fields are not exposed by REST. If after-state evidence is unavailable, report
confirmed effects and verification pending; do not replay the import or claim
unverified preservation. Do not invent a translation endpoint or waive a required
preservation check.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Process codes | PJB_BILLING = Project Invoice; PJB_REVENUE = Project Revenue; PJC_BURDEN_GROUPING = Burden Cost Grouping; PJC_CAP_LINE_GROUPING = Asset Line Grouping. Resolve current eligibility; do not manufacture lookup values |
| Seed references | Use the selected process's ora-resource JSON first for source Name/code, datatype and source/filter relationships. It records a 26D product baseline, not a current environment export. A unique seeded match resolves source validation without a mandatory REST source lookup or lookup-failure waiver. Reconcile concrete target rejection or code/name conflicts; do not represent seed evidence as a successful live read |
| Missing context | Existing assignments and exports can corroborate a selection, not establish the full allowed inventory. A missing live context does not block a unique seeded source. Hold only references that remain unresolved after the local lookup; never create a record merely to obtain a LOV |
| Filter exposure | The task advertises no normalized FilterAsgnmts/filter catalogue child and source DataType is absent from the public LOV. Do not synthesize endpoints or filter IDs |
| Pagination | Use returned next links or documented offset/count/hasMore; detect empty/repeated pages. Expanded children or model range ten do not prove completeness |
| Failure distinctions | Separate no match, ambiguity, ineligibility, unknown eligibility and unavailable/incomplete lookup. Preserve inputs and mark dependent checks Not assessed |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPC.REFERENCES | step | 20 | reference_lookup | resolved->PPC.DEFAULTS;unavailable->PPC.ISSUES;invalid->PPC.ISSUES | PPC.INPUT | stop | Resolve process-scoped source/type/filter references locally first; perform live process, identity and other conditional lookups only as applicable; skip filter-field checks when no filter is supplied |
