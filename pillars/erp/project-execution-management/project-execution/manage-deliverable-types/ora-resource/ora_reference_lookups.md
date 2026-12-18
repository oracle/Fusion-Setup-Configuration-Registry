# Reference Lookups

Use core.fusion-api.rest-api-client's defined standard Fusion REST workflow for
deliverableTypesLOV reads and independent post-load verification. Invoke only
its documented CLI from the trusted selected checkout; never import framework
Python functions or implement HTTP, authentication or pagination helpers here.
Apply the Execution identity and Framework handoff gates to each actual REST
client process, including every subsequent page and readback.
Pass each query parameter using the owner's repeated --query option; never
concatenate user names into an endpoint or build a private transport wrapper.

Retain shared.setup-export.task-level-export for native task schema, metadata,
translation preservation evidence and EnterpriseId only. An export is not the
identity/current-value reader. Bind both evidence sets to the same selected
target; disagreement blocks preparation, never silently prefer one source.

The public Oracle 26D deliverableTypesLOV contract documents read-only fields
DeliverableTypeId, DeliverableTypeClass, Name, Description, DisabledFlag, FromDate
and ToDate. It does not expose EnterpriseId or translations and establishes no
create/update API. Source: https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-deliverabletypeslov-get.html
26D is the latest accessible public contract verified for this change; confirm
the selected target supports these fields rather than assuming release parity.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_deliverable_type_creation_date | Only after complete identity resolution proves a new absent create with From Date omitted; never for supplied dates or existing comparisons | Explicitly supplied local request-level execution_date_context: timestamp, target_timezone and provenance; selected target identity | Require an offset-bearing RFC 3339 timestamp representing an instant, a valid IANA application timezone in target_timezone, and provenance with nonblank source, literal boolean confirmed=true and target_environment exactly matching the selected target identity. The caller confirms this application timezone through that provenance. Convert the instant into target_timezone and take its calendar date once for the whole request. Reject unknown -00:00 offsets, naive or invalid timestamps, unknown timezones, unconfirmed or mismatched provenance and conflicting row-level contexts. Never use an implicit clock or another record's date | resolved_creation_date, creation_date_provenance containing supplied timestamp, application timezone, source and target binding; shared request-level date | BLOCKED with the missing or invalid context field; request corrected confirmed context or an explicit From Date; no guessed date or partial package |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_deliverable_type_task_schema | Before task preparation and when an import-format error is diagnosed | TaskCode PJE_MANAGE_DELIVERABLE_TYPES; selected target profile; native task export and selected import scope when supplied | GET /fscmRestApi/resources/11.13.18.05/setupTasks/PJE_MANAGE_DELIVERABLE_TYPES; acquire native package through shared.setup-export.task-level-export | TaskCode, TaskName, CSVExportImportSupportedFlag; ASM_SETUP_CSV_METADATA.xml ObjectType, ObjectShortName, CreatedByFlow and ProcessRelease; member inventory and both CSV headers | Require exact task identity and CSV eligibility Y; require one native process metadata row with ObjectType=TASK and ObjectShortName=PJE_MANAGE_DELIVERABLE_TYPES. Retain the native CreatedByFlow and ProcessRelease unchanged. Metadata, members and headers must match the selected target task export, not merely the Git branch release or ZIP filename. Report the package scope separately from the offering and functional-area navigation context | task_identity, csv_eligibility, schema_release, native_package_scope, native_object_short_name, native_created_by_flow, member_inventory, parent_header, translation_header | Missing or conflicting identity or scope, unsupported flag, failed export, invalid ZIP or schema drift blocks preparation; unknown UI selection remains unverified rather than an asserted cause |
| find_deliverable_type_by_identity | Create conflict check; existing comparison; independent post-load readback | Selected target identity; requested Name; original Name for update; approved prior DeliverableTypeId when already known | GET /fscmRestApi/resources/11.13.18.05/deliverableTypesLOV through core.fusion-api.rest-api-client standard workflow | DeliverableTypeId, DeliverableTypeClass, Name, Description, DisabledFlag, FromDate, ToDate; count, hasMore, limit, offset and links | Use the complete unfiltered collection, onlyData=true, limit=100 and offset=0 initially; exhaust offset pagination until hasMore=false using the actual returned range. Reject non-advancing or inconsistent paging, missing hasMore, or an empty page with hasMore=true; stop with BLOCKED rather than loop. Do not use findActiveDeliverableTypes, an active-only filter, or DOCUMENT-only filtering for identity/absence. Match exact Name in the selected target and require one unique positive DeliverableTypeId; preserve exact names and flag case-folded or surrounding-whitespace variants as possible conflicts. When a prior ID is known require the same ID and Name, not a replacement row. Map FromDate to StartDateActive, ToDate to EndDateActive and boolean DisabledFlag to the requested Yes/No comparison; compare dates as calendar dates without timezone shifts. EnterpriseId and translations are not returned | existing_type, existing_values, original_identity, deliverable_type_id, match_count, possible_conflicts, state_evidence | Zero exact and possible conflicts permits a candidate only after a successful complete read and established visibility sufficient for identity/absence. Multiple matches, missing fields, malformed booleans/dates, incomplete pagination, access-filtered or uncertain visibility, and read failure blocks; never choose the first row or infer absence from an active finder. Cross-source disagreement with retained native evidence blocks |
| resolve_deliverable_type_enterprise | Native create-package preparation only; not read-only comparison or verification | Complete same-target populated native export and selected target context | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/PJE_MANAGE_DELIVERABLE_TYPES/child/SetupTaskCSVExportProcess/{ProcessId}/child/SetupTaskCSVExportProcessResult/{ProcessId}/enclosure/FileContent through shared.setup-export.task-level-export | EnterpriseId from every parent row | Require one unique positive nonblank EnterpriseId across the complete snapshot. Preserve its exact identifier text and bind it to the same target; never hard-code a seed value or copy another environment's ID. deliverableTypesLOV has no EnterpriseId and cannot resolve this dependency | target_enterprise_id, enterprise_evidence | Empty export, missing/invalid ID or multiple enterprises blocks automatic resolution; request verified target context rather than selecting an arbitrary row |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Before a credential-bearing reference process | Pass PJE.DT.IDENTITY_GATE and apply Execution identity and Framework handoff in ora_error_handling.md. Use the selected standard REST or export workflow with the same authorized profile and managed authentication, including on subsequent pages and resumed reads |
| From Date is supplied | Validate and preserve the supplied calendar date; no date lookup or creation default applies |
| New absent create omits From Date | After the complete identity check, invoke resolve_deliverable_type_creation_date only for the affected records; resolve one request-level date for all of them. An existing conflicting or uncertain identity never becomes a defaultable new record |
| Creation-date context changes on resume | Reconfirm the request-level context and recompute affected defaults; preserve supplied dates. A changed timestamp, timezone, source or target binding requires renewed task validation and approval of the resulting artifact; never reuse an earlier approval as confirmation of new provenance |
| Existing exact type is found | Compare only fields actually requested before any creation default. If all match return ALREADY_MATCHES without a load; a differing create request is a conflict |
| Snapshot is reused | Require exact target/task binding, completeness and freshness for the native schema/enterprise evidence. It cannot replace current LOV identity reads or independent post-load readback |
| Import-format diagnosis has a retained native package | Inspect its retained metadata and compare the supplied import action with the resolved package scope. Reuse sufficient same-target export evidence; this diagnosis alone does not require a new login or export. If the actual selected action or uploaded artifact is unknown, keep that cause unverified |
| Export process has uncertain status | Let the owning workflow reconcile its process; do not invent absence from an empty status-result collection or repeat the export blindly |
| Translation changes are requested | Return UNSUPPORTED for the affected mutation; do not infer installed-language eligibility from incidental exported rows |
| Independent readback is unavailable | Do not report VERIFIED from load acceptance, terminal process status, a stale pre-load LOV response or schema validation; return verification_status unverified and the next safe readback action |

## Verification Contract

| Situation | What Happens |
|---|---|
| Authorized load reaches reconciliation or verification | Recheck the authorized target and profile, then invoke find_deliverable_type_by_identity again through the selected standard REST workflow after the owner reports the load outcome. Use a fresh complete LOV response from the same target with the owner's managed authentication |
| Saved candidate is found | Require one exact Name and DOCUMENT class with a stable unique DeliverableTypeId; compare Description, FromDate and ToDate against the immutable approved parent row, mapping native slash dates to calendar dates. Compare DisabledFlag only against an independently established expected saved value. A native create approval cannot establish a Disabled value. If no expected value is established, do not invent a default false value |
| Multiple creates are submitted or reconciled | Compare each requested row represented in the plan in its original position and retain a separate outcome for each row. Require distinct saved IDs for distinct approved new names. An unsubmitted row has no create outcome. A missing or conflicting row prevents whole-request verification even when another row matches |
| Readback mismatch or unknown state | Missing/duplicate type, changed known ID, missing fields, access filtering, incomplete pages or differing requested values prevents VERIFIED. Preserve expected versus observed facts and reconcile the same submission; no retry write |
| Verification result | VERIFIED covers only approved fields independently read and matched. Report Disabled/availability as unverified when no expected state is established, and translations and downstream selection as unverified unless separately evidenced; never claim full request success for a held requested field |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJE.DT.REFERENCES | decision | 20 | reference_lookup | resolved->PJE.DT.DEPENDENCIES;blocked->PJE.DT.RETURN_ISSUES | PJE.DT.IDENTITY_GATE | stop | After the Execution identity gate, read current identity and values through deliverableTypesLOV using the standard REST workflow; acquire native schema and enterprise evidence through task export only when preparing an absent create. Resolve confirmed local creation-date context only for absent creates omitting From Date. The same LOV resolver owns independently requested post-load reads under the verification contract |
