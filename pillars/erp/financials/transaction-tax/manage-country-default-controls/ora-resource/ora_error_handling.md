# Errors and reconciliation

Catalog resolution follows the later SRC-USER-CATALOG-NATIVE-FSM-VALIDATION (2026-11-23): canonical CatalogCode is prepared locally and validated during the approved native FSM import, then verified by fresh exact-task export. This field-specific rule supersedes read-only API prevalidation requirements for catalog resolution only. Name-to-code mapping still needs one exact verified identity when a name is supplied. Other references retain their existing checks.

## Missing source reference mappings

Authority: SRC-USER-EBS-REFERENCE-MAPPINGS (2026-11-05). The user supplies the target name and/or code for every required EBS source reference ID within the requested scope. Accept a source-provided name/code or an explicit user-provided crosswalk, retain source-ID-to-target linkage, and validate the target name/code with the scoped resolver before packaging. For a required category-set ID, obtain the target category-set/catalog name or CatalogCode; never copy the EBS ID as CatalogCode or infer a target match from numerical similarity. If a required mapping is absent or ambiguous, ask the user which target name/code corresponds to each listed source ID and stop the affected row before candidate generation. Bundle missing mappings into one question when practical. Do not silently drop the requested setting, select the first lookup match, invent names/codes, create prerequisite master data or import to test a mapping. Technical record IDs and audit values excluded by the CSV contract require no business crosswalk and are not imported. Other independently valid rows may continue through the normal governed workflow; identify every paused row and never include unresolved rows in a candidate.

## Create-only execution policy

Authority: SRC-USER-CREATE-ONLY-POLICY, explicit user instruction. This task accepts create requests only; underlying source update declarations are evidence, not permission to update.

1. Validate the supplied CountryCode before lookup or candidate generation. If it exceeds two characters, reject the request with `Invalid CountryCode '{CountryCode}': country codes must not exceed 2 characters. Request rejected.` Never truncate or silently repair it. Missing or invalid territory codes remain input errors.
2. Resolve canonical country identity, then check a current task-matched baseline through the selected read-only workflow. If a record exists for that CountryCode, return `SKIPPED_EXISTING` and `Country Default Controls already exist for country '{CountryCode}'. Request skipped; no changes made.` Skip regardless of whether the requested values match or differ. Do not request update intent or offer an update override.
3. Do not update, merge, upsert, clear or overwrite any existing record. Reject explicit update requests with `Updates to existing Country Default Controls are not permitted. Request rejected; no changes made.` Do not generate an update or reverse-update artifact.
4. Exclude skipped existing records from every import candidate. If every requested country is skipped, produce the outcome report only and do not invoke Data Loader. In a bulk request, report each rejected/skipped country separately; only independently valid new countries may proceed through the ordinary preview/approval workflow.
5. If current existence cannot be established, block creation rather than assuming absence. Recheck absence before submission through the active workflow; a changed baseline invalidates the candidate and its approval. No server-side atomic create-if-absent guarantee has been demonstrated, so do not claim that a generic FSM merge route enforces this policy.


## Fixed record type validation

RecordTypeCode is assigned internally as USER_DEFINED for every new country; it is not user intake. No REST/LOV lookup or external reference evidence is required, and an unavailable ZX_RECORD_TYPE lookup must not block preparation. Reject other prepared values locally; do not change existing rows. Authority: SRC-USER-FIXED-RECORD-TYPE.

## API-only reference failures

Authority: SRC-USER-COUNTRY-API-ONLY-VALIDATION (2026-11-18). Apply [the API-only reference contract](ora_reference_lookups.md#api-only-reference-validation) to supplied in-scope references other than the native catalog path. Retain request-bound API diagnostics and block the affected new row when the supported API is unavailable, incomplete, ambiguous or cannot prove task/context eligibility. Do not switch to a browser/page LOV, private endpoint or alternate principal. Browser use is limited to authentication and declared FSM controls. REST resources named LOV remain API routes; internal UI VO/binding evidence explains product context only. Country existence and persistence remain exclusively verified through fresh exact-task FSM CSV exports.

## Error Situations

| Situation | Classification | Response | User Guidance |
| --- | --- | --- | --- |
| CountryCode longer than 2 characters | Input validation | Reject request before lookup; never truncate | Invalid CountryCode '{CountryCode}': country codes must not exceed 2 characters. Request rejected. |
| Missing/invalid country | Input validation | Reject row | Supply valid canonical country |
| Existing CountryCode | Informational skip | SKIPPED_EXISTING; exclude country from candidate; no changes | Country Default Controls already exist for country '{CountryCode}'. Request skipped; no changes made. |
| Explicit update/merge/overwrite/clearing | Input validation | Reject; create-only policy has no update override | Updates to existing Country Default Controls are not permitted. Request rejected; no changes made. |
| Invalid checkbox flag or inferred flag default | Input validation | Reject values outside canonical Y/N/actual null/blank/omission after existing Yes/No/true/false alias normalization; no default or external lookup | Supply explicit Y/N when intended; leave absent values blank |
| Missing regime/tax dependency | Input validation | Block Y regime flags without TaxRegimeCode, Y tax flags without Tax, or any supplied Tax without TaxRegimeCode | Supply and API-validate required parent references |
| Intended-use owner or branch evidence unresolved | Reference dependency | Block before package preparation; unknown owner is not the otherwise branch, and unavailable API is not invalid input | Provide target INTENDED_USE owner evidence and complete API population/country applicability for the selected ZX or EGP branch; no page fallback |
| Catalog not found during native FSM import | Reference dependency / row warning | Importer can remove the country row and still count it as processed; inspect diagnostics and saved state; never auto-resubmit | Report actual skipped/failed/unverified result; fresh export must contain exact requested CatalogCode before acceptance is verified |
| Authority zero/many profiles or unproven requested role | Reference dependency | Block the affected new row; general profile identity does not certify collecting/issuing/reporting eligibility | Supply one exact profile with supported API evidence of the requested role |
| REST unavailable or incomplete | Reference validation unavailable | Block the affected new row and retain API diagnostics; no browser/page LOV fallback | No invalid-code inference, principal switching or private endpoint fallback |
| Definitive invalid REST result | Input validation | Reject value in the verified scope; no browser/page LOV override | Correct supplied code or context |
| API context unavailable, ambiguous or missing code mapping | Reference validation unavailable or ambiguity | Block the affected new row; retain actual API query/context evidence | Resolve uniquely without application-page persistence |
| Partial resolver reached | Conditional reference or field-contract gap | Apply the API-only evidence policy to reference gaps; block unsupported create/mapping contracts | A route definition or nonempty evidence label is not a validated result |
| Unresolved classification tuple | Authoring contract gap | Do not guess IDs; importer first-match/no-match semantics are insufficient | Resolve exact branch/type/parent contract |
| Import fails or partly completes | Process failed | Record warnings/errors and persisted/skipped countries separately | Re-export and reconcile every requirement |
| Auth/transport/persistence failure | Auth/authz or transport/environment or artifact persistence | Follow active workflow diagnostics; no direct mutation fallback | Correct selected route |
| Absent candidate approval | Approval blocker | Stop before import | Use immutable Data Loader approval |

## Disclosure Rules

| Applies When | Disclosure |
| --- | --- |
| Static generation | Graph readiness proves complete authored branching; conditional resolver and field gaps remain candidate-specific |
| Preview handoff | READY_STATIC means preparation handoff to Run Book/Data Loader, never import authority |
| Process complete | Reconcile fresh exported country state; warnings may reflect skipped rows |
| Live evidence unavailable | No persisted-state or runtime acceptance claim |

## Refusal Rules

| Applies When | Refuse |
| --- | --- |
| Unknown fields/codes or unsupported header | Reject candidate without silently dropping input |
| Unproven delete/end-date/clearing | Reject that operation |
| Live mutation without candidate approval | Stop before submission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXCOUNTRY.READY_STATIC | terminal | 7 | terminal | none | TAXCOUNTRY.ENFORCE_IMPORT_BOUNDARY | stop | Validated preparation handoff to active shared preview workflow |
| TAXCOUNTRY.BLOCKED | terminal | 8 | terminal | none | none | stop | A reached condition or contract blocks the affected row |
| TAXCOUNTRY.SKIPPED_EXISTING | terminal | 9 | terminal | none | TAXCOUNTRY.CHECK_DEPENDENCIES | stop | Existing CountryCode found; report skip without candidate or changes |

## FSM route failures

Follow [the FSM-only route](../SKILL.md#required-execution-route-fsm-csv-exportimport-only). Classify and report the failed export, template, validation, approval, import or reconciliation stage using the active workflow's diagnostics. Include available process IDs and artifact references, preserve partial successes, and give the next recovery step. Stop rather than switching to application-page Create/Edit/Save, a different loader mode, direct business-object REST mutation or database DML. A UI-created record must not be reported as evidence of FSM import success; on resume, a fresh FSM baseline must treat any existing country as `SKIPPED_EXISTING`. An initiated or completed import remains unverified until fresh CSV export reconciliation passes.
