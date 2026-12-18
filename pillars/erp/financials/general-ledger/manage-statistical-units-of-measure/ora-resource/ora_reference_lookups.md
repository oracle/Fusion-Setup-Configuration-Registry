# Statistical units of measure reference lookups

Sources: [source boundaries](../SKILL.md#sources-and-evidence-boundaries) and
[native profile](ora_input_validation.md#native-fsm-profile). Prefer the BOSS
assignment point lookup. A successful, complete BOSS check is sufficient
for assignment presence or absence. Full task-data export is permitted only
after that BOSS check fails. Public ADF GETs still resolve chart/account references.
Use core.fusion-api.rest-api-client with the selected profile and
REST-Framework-Version: 9. BOSS uses boss_scope and its separate managed cache;
standard ADF uses the standard service. Follow the core REST client's endpoint
routing: BOSS requests use its scripts/boss-rest_client.py; ADF requests use its
scripts/fusion_rest_client.py. The generic fusion-rest node classification does
not change that service/scope routing. This resource performs no export POST.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_statistical_uom_chart | Every assignment with explicit chart selection | Explicit chart name/code or typed identifier | /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV | StructureInstanceId,StructureInstanceNumber,StructureInstanceCode,Name,EnabledFlag | Use exact q on supplied Name or StructureInstanceCode, doubling embedded quotes and letting core encode once. Request onlyData=true, limit=100, offset=0; follow hasMore to completion. Compare every supplied identity field exactly. An ID must identify whether it is the instance ID or chart number | Verified chart identities, name/code and enabled state | Block absent, ambiguous, conflicting or failed lookup; never choose the first row or a displayed initial chart |
| resolve_statistical_uom_account | Every assignment after chart resolution | Verified chart instance/code and literal account value | /fscmRestApi/resources/11.13.18.05/keyFlexfields; its described structureInstances and structures children; /fscmRestApi/resources/11.13.18.05/valueSets and returned value child URI | KFF ApplicationId,KeyFlexfieldCode; structure instance identities,StructureCode,EnabledFlag,segmentInstances.SegmentCode,ValueSetCode; structure segments.SegmentCode,EnabledFlag,labels.SegmentLabelCode; value-set datatype/MaximumLength and exact Value,Description,EnabledFlag,SummaryFlag,StartDateActive,EndDateActive,DetailPostingAllowed | Resolve exact GL# KFF; exact selected structure instance with segmentInstances; exact returned StructureCode with segments.labels; exactly one GL_ACCOUNT label and its matching instance-level SegmentCode/ValueSetCode; then the exact value in that value set. Follow all parent/expanded-child pages until hasMore false. Treat keys as opaque; match every chart identity and SegmentCode. Reject disabled or ineffective instances/segments and apply account eligibility through the owning dependency/design rules | Natural-account segment, authoritative value-set metadata and exact value eligibility evidence | Block missing/ambiguous chart, label, segment, value set or value; a failed or partial read is not absence; do not infer a segment by name or position |
| find_statistical_uom_assignment | Create duplicate check and update baseline after chart/account resolution | Verified StructureInstanceNumber as the BOSS chartOfAccountsId, literal account value and selected target/principal | /api/boss/data/objects/ora/erpCore/generalLedgerSetup/v1/statisticalUnitsOfMeasureView | accountSegmentValue,chartOfAccountsId,unitOfMeasure,description; timeUpdated is optional provenance | Use boss-rest_client.py and an exact composite-key $filter. The verified mapping uses StructureInstanceNumber, neither StructureInstanceId nor KFF ApplicationId. Quote the account as a string, double embedded quotes and let core encode once. Start $limit=5 and $offset=0; follow hasMore to completion using actual returned count. Verify every returned item matches both requested keys; preserve account text exactly and treat chart ID as its declared integer identity. A current successful response with valid required fields and complete paging is sufficient; no replication watermark, timestamp or separate freshness proof is required | Exact-key cardinality, unit/description and read provenance; source timestamp when present | Complete zero is absence; one exact match supplies the baseline. Missing watermark or timeUpdated and unmeasured replica latency do not trigger export. Only a failed BOSS check uses find_statistical_uom_assignment_export. More than one exact key blocks as ambiguous; no export or first-row selection |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_statistical_uom_assignment_export | Only after a recorded BOSS request, response-contract or pagination failure | Failed-BOSS diagnostic plus explicitly nominated original completed same-task/same-target full-data export, metadata/status/checksum/scope receipt, verified chart's native GL / GL# / StructureInstanceCode reference, and literal AccountSegmentValue | Require the BOSS failure and explicit export nomination, exact task/environment, native completed status, original unedited bytes/checksum, complete intended scope and current access context, and no known intervening change; parse GL_STAT_ACCOUNT_UOM.csv as text and match all four native reference/key fields exactly. Require every relevant business member and complete intended scope. A qualified complete full-data export with zero data rows or no matching key establishes absence; empty data alone is not an export error. Never use template-only, stale, edited, incomplete or unrelated-task evidence. Unit text is an attribute, not the assignment key | Baseline UnitOfMeasure/Description with provenance or qualified absence | Block unavailable or unqualified export authority and multiple exact keys. A successful complete BOSS result never enters this fallback, including a zero result without a watermark |
| resolve_statistical_uom_unit | Only when the caller explicitly selects an existing assignment baseline as the source of a unit description | Accepted result of find_statistical_uom_assignment, or its failed-BOSS export fallback, and exact requested UnitOfMeasure text | Use the explicitly selected accepted baseline and match unit text exactly. If distinct descriptions exist, require explicit selection before defaulting; an explicitly supplied intended Description is an override. Do not infer an SCM unit/class/code dependency or request an export just to build a unit catalogue | Existing unit text and explicitly selected/defaulted description with provenance | Without a selected matching baseline require an explicit Description or the normal description default. Never export after successful BOSS merely to look up a unit label; do not choose among duplicate labels silently |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Live reference failure | Chart/account reference failures block dependency resolution. Assignment BOSS failures enter only the declared export fallback after core recovery; classify the failure and never interpret it as absence |
| ADF paging | Advance using returned paging metadata and actual row count, including expanded children; block missing envelopes, repeats or hasMore true with an empty page |
| Template selection | The native FSM import still requires its compatible task template and unchanged metadata. A required template-only export is independent of BOSS success and is not a full-data fallback |
| Export selection | Only a failed BOSS check permits the full-data fallback. shared.setup-export.task-level-export owns its approval, creation and download. Consume only the nominated completed artifact and authority receipt; never bundle a full-data export with a needed template export by default |
| BOSS access and contract | Require HTTP success, an items array and boolean hasMore; validate returned keys and required baseline fields. Core owns its one eligible authentication renewal. A denied/failed BOSS read is not zero matches; preserve diagnostics and use the declared export fallback rather than repeating denied requests per row |
| BOSS successful zero | Successful current exact-key read, valid collection and complete paging with zero items establishes assignment absence. Accept it without a replication watermark, timeUpdated or a separate freshness qualification; do not request full-data export |
| BOSS successful one | One exact match from a successful complete check supplies the update baseline and causes create-existing to block. Preserve its unit/description as required; no full-data export is needed |
| BOSS successful many | More than one exact composite-key match is an ambiguous business result. Block and report the conflicting keys; a successful ambiguous response is not a failed BOSS call and does not authorize full-data export |
| BOSS failed check | After core's permitted recovery, unavailable endpoint, HTTP/auth/transport failure, invalid required response fields, filter mismatch, or incomplete/broken pagination is a BOSS check failure. Preserve the actual diagnostic, never convert it into absence, and route to the approved full-data fallback |
| BOSS freshness | This workflow accepts a current successful complete BOSS check as sufficient. Missing replication watermark or source timestamp, unknown replica latency, and a request for fresh live lookups are not failures and never trigger full-data export. Record target, query and observation time. This is the selected workflow policy, not an Oracle synchronization guarantee; known conflicting evidence blocks reconciliation instead of silently requesting an export |
| Opaque keys | Preserve returned key/URI spelling in described child paths, including encoded characters; validate same-origin destinations through core, and never substitute a database ID or display option value |
| Explicitly accepted receipt-derived state | For consecutive approved loads with receipt-based state explicitly selected, retain the accepted BOSS baseline or failed-BOSS export plus each exact-key immutable payload, terminal receipt and chronological changes. Advance only keys whose submitted rows all processed successfully with none failed; reconcile known intervening changes. Receipt-derived state is accepted expected state, not independently read current fields. Otherwise, including when fresh live references are requested, obtain a current BOSS read; full-data export remains permitted only after BOSS failure |
| Scope and timing | A setup snapshot proves only its task, target, time, scope and access context. Reconcile concurrent changes through the owning workflow before approval |

## ADF navigation and identity handling

Resolve the exact GL# key flexfield and preserve its returned item key and child
URIs. Resolve the selected chart's structureInstances item with segmentInstances,
then its returned StructureCode under structures with segments.labels. Match the
unique GL_ACCOUNT segment by SegmentCode to its instance-specific ValueSetCode;
a structure's default value set or displayed segment position is insufficient.
Resolve that exact valueSets definition, then its returned child/values resource
with the literal account filter. Check value-set datatype/MaximumLength and the
account's enabled, summary, effective-date and detail-posting attributes. Complete
all expanded children as well as parent pages before declaring uniqueness.

Use returned opaque keys unchanged, including percent encoding; let core encode
query parameters once. If metadata is needed to resolve a documented child,
use the core ADF GET route and its declared describe contract. A root
describe?metadataMode=list supplies resource URLs; a specific resource describe
supplies its attributes and children. Neither metadata nor a combination/LOV
row establishes that a statistical assignment exists.

The BOSS assignment view is read-only and read-optimized. Its numeric chart
identity may be serialized as a string; compare integer identity while preserving
literal account text. The mapping is StructureInstanceNumber, not the structure
instance ID or KFF ApplicationId. No replication-latency or atomic create-only
guarantee is implied by accepting a complete lookup. A template header provides
schema only; export mode and complete authority determine whether an empty
full-data package can establish absence.

## BOSS query shape

For a synthetic chart/account example, pass these query parameters through core:

```text
$filter=chartOfAccountsId=12345 and accountSegmentValue='009100'
$limit=5
$offset=0
```

The numeric example is a chart number, not a structure-instance ID. Keep the
account string and its leading zeroes. The BOSS unitOfMeasure and description fields are output
attributes, not parts of the duplicate key. No export or UI action is hidden in
this read node; the shared task-export workflow owns any needed fallback export.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SUOM.LOOKUPS | step | 20 | reference_lookup | pass->SUOM.DEPENDENCIES;fail->SUOM.RETURN_ISSUES | SUOM.INPUT | stop | Resolve ADF chart/account references; accept successful complete BOSS assignment cardinality without a watermark or freshness gate; use approved full-data fallback only after BOSS failure; apply optional existing-unit defaults only when requested |
