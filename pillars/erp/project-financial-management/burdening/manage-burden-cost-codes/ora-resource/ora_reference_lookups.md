# Burden Cost Code Reference Lookups

CSV is the setup channel. The GETs below are read-only reference checks,
not burden-code CRUD. Execute only at the selected workflow's read step.
Codex evaluates the owning match/mapping rules against results obtained through
documented public framework workflows. Do not call internal framework Python
functions or the offline task helper. No reference selects task UI, screenshots,
unsaved rows or a browser fallback, including when REST/export evidence fails.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_burden_cost_code_by_exact_code | Create, compare or unchanged-code update | Requested code; selected task, target, release; fresh complete populated PJF_IND_COST_CODE.csv and task-owned ASM metadata | Accept only successful, unfiltered task export with six-column header, package integrity and capture time; compare code exactly; separately detect trim/casefold collisions; require all six keys even for empty cells | All six exported values, count, capture time and safe evidence reference | Zero permits create only; update returns TARGET_NOT_FOUND; one permits compare/update, but explicit create returns ALREADY_EXISTS; multiple or normalized collisions block; invalid or incomplete evidence is unknown |
| verify_burden_expenditure_type | Nonempty effective name after operation/presence overlay | Complete target-bound result from find_burden_expenditure_type_by_exact_name | One distinct exact-name ExpenditureTypeId and at least one SystemLinkageFunction BTC row; group classification rows by identity | Exact name, identity, dates and BTC classification; native CSV keeps the name | Missing, ambiguous, non-BTC or incomplete reference blocks; no arbitrary substitute |
| resolve_burden_code_start | Create start omitted only; never an invalid supplied date or omitted update | Confirmed workflow business IANA timezone and one shared aware captured_at instant, explicitly authoritative local task context under the business-date policy | Codex converts the captured instant to the confirmed business timezone and takes its calendar date; one capture per prepared batch before source freeze; apply the default owner's policy without external acquisition | business_date, native_date, provenance, business_timezone and captured_at | Missing/invalid timezone or capture returns BCC.DEFAULT_DATE_UNAVAILABLE; request context or explicit date; no host-timezone, copied UI date or new external clock source |
| inspect_burden_code_dff_transport | Business DFF extension requested | Current task-owned native template, ASM metadata and complete header acquired by shared.setup-export.task-level-export; exact selected task/target/release; retained business extension | Verify task/package integrity and compare actual native header and ASM attribute/accessor definitions with requested context/segment value needs; do not infer columns from UI, entity attributes or another task | Actual native fields, requested extension, evidence reference and distinct transport_available, transport_unavailable or unknown observation for the design gate | Missing/incomplete authority is unknown; verified six-base-field-only contract is transport_unavailable, not a missing segment or invalid customer value. Return the observation; do not invent a mapping |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_burden_expenditure_type_by_exact_name | Candidate read or nonempty supplied type | Selected target and exact requested name | GET /fscmRestApi/resources/11.13.18.05/expenditureTypes | ExpenditureTypeId, ExpenditureTypeName, ExpenditureTypeStartActiveDate, ExpenditureTypeEndActiveDate, SystemLinkageFunction, SystemLinkageFunctionName | Complete pagination; exact name without normalization; distinct identity, not row count, determines ambiguity | Returned identities, names, dates and classification rows | Zero distinct identities is not found only after a complete read; multiple identities block; malformed/error/incomplete response is unknown |
| verify_grants_offering_enabled | Effective ReportDirectFlag Y after baseline overlay | Selected target and current run; fixed FeatureCode ORA_GMS_GRANTS_MANAGEMENT | GET /fscmRestApi/resources/11.13.18.05/features with q=FeatureCode=ORA_GMS_GRANTS_MANAGEMENT | FeatureCode, FeatureName, FeatureType, EnabledFlag | Complete successful current-target read; require exactly one returned item with exact FeatureCode and FeatureType OFFERING; exact EnabledFlag Y satisfies, N is not_enabled; any other value or invalid identity/shape is unknown | Exact feature code, offering name, EnabledFlag, satisfied/not_enabled/unknown outcome and sanitized read provenance; native CSV retains Y | Zero or multiple items, incomplete/error/malformed reads or wrong/stale context are unknown and block preparation; not_enabled also blocks; no Y-to-N change or row removal |

## Execution and evidence

Use the public core.fusion-api.rest-api-client workflow with the standard configured
service, no body, limit=100, offset=0, onlyData=true and the fields declared for
the selected resolver. Advance offset
by returned count until hasMore=false; reject repeated pages, invalid count or
empty pages with more data. Prefer unfiltered enumeration with local exact
matching; any q expression requires the shared client's encoding and literal
escaping. Do not interpolate names into shell commands.
Require items to be a list, count to equal that page's item count, hasMore to be
a Boolean and offset/count to be nonnegative integers, not Booleans. A missing
page or malformed collection envelope is unknown, even if one enabled item was
observed. The fixed Grants query must yield exactly one item across the complete
read; do not discard duplicate or unexpected returned items to make it match.

Do not add project-unit or reference-set restrictions: the source BTC view joins
type, classification and category and requires BTC, without those predicates.
Returned date values are evidence, not invented date-coverage restrictions.
A blank type needs no reference read. N needs no Grants read.

For update, derive effective type and reporting from the complete saved row plus
the input owner's preserve/replace/clear intent before evaluating conditional checks. A
requested type clear has an effective blank name: do not resolve the previous
type, treat the blank as an unresolved reference, or add a surrogate ID column.
This determines lookup applicability only; the design owner still gates native clearing. The
defaulting node later materializes those same values; it cannot skip a required
reference check merely because the input field was omitted.

When an exact supplied type is missing or ineligible, retain the requested name
and classify not-found, ambiguous, non-BTC or unknown separately. From an already
complete current target read, Codex may present eligible business names as choices,
never as substitutions or defaults. If none are available, hand the missing
prerequisite to the router/owning setup workflow; do not create it here. A user
selection is changed business input and requires renewed resolution/preparation.
Group classification rows by identity before declaring ambiguity. Never replace
the literal requested name with a fixture, an exported answer or an internal ID.

Current-code state uses shared.setup-export.task-level-export in explicitly
selected populated-data mode. Template-only export is insufficient. Verify its
task/target/release/scope/time and terminal process evidence before accepting
absence. State comparison never establishes an update contract or importer case
semantics. After a terminal import use a different successful export process,
captured after completion, and compare all six fields. Keep exports in project
exports; never put actual target data in noship fixtures.

## Grants REST verification

At BCC.REFERENCES, execute verify_grants_offering_enabled through the public
REST client workflow when any effective desired row reports Y. This includes
an update that preserves a saved Y while omitting the reporting input. One
complete lookup can serve the same target and run's prepared batch. Effective
N, including the omitted create default, requires no Grants lookup.
Map not_enabled or unknown to BCC.REFERENCES' missing transition to BCC.ISSUES;
take satisfied only when every applicable reference succeeds. An inapplicable
Grants lookup does not block the other required reference checks.

Pass the fixed q expression from the Live Lookups row as a query parameter
through the client's encoding; do not construct shell-interpolated URLs.
Codex evaluates the returned collection and the declared match rule. Do not
call framework Python functions, Java offering APIs or a task helper to acquire
or evaluate runtime evidence. There is no browser acquisition or screenshot
requirement for this Grants check and no UI fallback if REST is unavailable.

Bind the actual client result to the selected HTTPS origin, exact task and current
run, with response time including UTC offset, successful read/completeness and
a sanitized evidence reference. Require a read after target selection and no
later than evaluation; reacquire when fresh validation is required after target/run changes or invalidated approval state. A process restart alone does not replace the installed Loader's persisted-artifact verification.

Insufficient caller-supplied evidence is not itself a completed lookup result.
When valid current-run authority is unavailable, obtain it through the declared
public REST-client workflow. Evaluate that result using the existing match rules.
An unsuccessful or unknown lookup follows the documented stop/recovery workflow;
do not retry automatically, change Y to N, or use task UI.

Caller-supplied fresh/target_matches Booleans, pasted responses, historical test
results and saved burden-code Y values do not replace the runtime read. Keep
reference evidence in the selected project's private artifacts; do not add
lookup fields to task-context.json, the six-column CSV or a loader envelope.

This developer-selected prerequisite is offering enablement, not a raw
implementation-status query. EnabledFlag does not return IMPLEMENTED or
IN_PROGRESS_FEATURE; do not synthesize either status. SelectedChoices and its
environment-specific choice IDs are not the decision criterion. A satisfied
lookup permits remaining preparation gates, not a claim of native acceptance
or saved Y; those still require terminal import and independent readback.

## Development research and runtime authority

The following source-to-contract mapping was reviewed on 2026-11-12. Source
series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 is development evidence, not proof of
the deployed target. Runtime obtains fresh evidence through the named owners.

| Reference or value | UI/model source behavior | Runtime contract |
|---|---|---|
| Exact code and saved six-field state | BurdenCostCode.jsff binds BurdenCostCodePageDef.xml to BurdenCostCodeAM and the protected UI VO; native service resolves the code alternate key | Use the shared task-level export workflow in populated-data mode and Codex exact-code comparison; do not invent a burden-code REST endpoint |
| Expenditure type | BurdenCostCodeVO LOV derives ExpenditureTypeId from the displayed name through BurdenCostCodeEO.BtcExpTypeVVO; that view joins type/classification/category and filters SystemLinkageFunction BTC | Use the documented expenditureTypes GET through the public REST-client workflow, complete pagination and Codex exact-name/distinct-identity/BTC evaluation; preserve the business name in CSV |
| Reporting Y prerequisite | BurdenCostCode.jsff renders reporting for IMPLEMENTED; native BurdenCostCodeServiceAMImpl.isGrantsImplemented checks getGrantsOffering against IMPLEMENTED | Retain the developer-selected Features EnabledFlag prerequisite below; it is not equivalent to native implementation status and never replaces row-error and saved-value checks |
| Omitted create start | BurdenCostCodeEO.StartDateActive uses transaction/database current time, converted to java.sql.Date | Use the explicitly local confirmed-business-timezone FSCR policy via resolve_burden_code_start; this default is not evidence of equivalence to the UI database date or importer behavior |
| DFF extension | UI exposes DFF accessors, while the researched migration VO/export excludes IDs and provides only the six base values with no DFF value accessor | Inspect current native template/ASM through the shared export workflow; retain the extension and return the native transport gap without task-UI or speculative Foundation discovery |

The [26D Project Management endpoint catalog](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/rest-endpoints.html)
did not establish a direct burden-code state/default acquisition endpoint for
this task. This is a bounded documentation finding, not a claim that no such
API can exist. The local FSCR business-date default does not acquire or claim that
native default. A future target-equivalent automatic default still needs a
documented source and date/time interpretation before it can be enabled.
The [26D Features endpoint index](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-features.html)
confirms the Features GET route; the detailed 26D GET page remained unavailable
during this check, so the detailed contract below retains the stated 26B source.

## Oracle references

### DFF capability and acquisition boundary

Evaluate inspect_burden_code_dff_transport through this task's Codex reference
step only when a DFF extension is requested. The current six-column native
contract returns transport_unavailable; carry this fact to the design gate and
retain the whole request. A different header is a changed native contract that
requires re-authoring, not permission to accept arbitrary new columns at runtime.
Do not perform Foundation/value-set discovery to imply an executable value
mapping when the native value transport is absent.

Manage Expenditure Categories separates field metadata acquisition, business
prompt/context matching, value-set validation and native value mapping. That
pattern is reusable only after the owning task has native value fields. Its
AttributeCategory and Attribute1 through Attribute15 contract and its
PJF_EXP_CATEGORIES_DESC_FLEX identity are category-specific; do not copy its
resolver/helper or fabricate a burden-code flexfield identity. Do not inspect
task UI for configured segments; the current native transport gap stops the
request before any speculative segment discovery.
If future task transport is extended, author the exact Foundation metadata
handoff, parent/context/segment joins, enabled/writable checks and value-set
constraints from that task's verified contract before enabling value mapping.
Use the public owning workflows and Codex evaluation. This release does not
claim DFF value-write support.

The current public [26D expenditure-type GET contract](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-expendituretypes-get.html)
defines the fields and pagination above. The [26D task CSV export contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-fscmrestapi-resources-11.13.18.05-setuptaskcsvexports-post.html)
documents the transport used by the shared exporter. These references were checked
on 2026-10-28; discover the target's quarterly release separately. The path version
11.13.18.05 does not identify its quarterly release. Neither reference supplies a
direct burden-code object-write route.

The [26B Features GET contract](https://docs.oracle.com/en/cloud/saas/applications-common/26b/farca/op-fscmrestapi-resources-11.13.18.05-features-get.html)
documents feature identity, type, EnabledFlag and collection queries. The 26D
page was unavailable during the 2026-11-12 check, so this lookup cites 26B.
The developer supplied a successful exact-feature response and authorized
EnabledFlag as this task's lookup criterion. That response is authoring evidence,
not reusable target evidence or proof of an implementation-status equivalence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BCC.REFERENCES | step | 20 | reference_lookup | satisfied->BCC.DEPENDENCIES;missing->BCC.ISSUES | BCC.INPUTS | stop | Exact code state, local omitted-create business date, effective type/Grants references and requested DFF transport observation |
