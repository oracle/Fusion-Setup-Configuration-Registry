# Error handling

These rules follow repository error-handling policy and the native FSM/Data Loader boundary. Validation success means applicable task checks passed; it does not mean import submission, approval or processing has happened.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/duplicate key, invalid datatype, conflicting ID/name or unmapped business field label | Return row-specific issues before upload; do not silently trim, coerce, merge or choose values. |
| Complete empty parent GET | Report missing parent within the proven predicate and access scope; do not demand a watermark or force a data export |
| Financial-task full-data export, financial readback export or Fusion UI requested as a fallback | Do not select that route. The separate qualified parent-owner dependency export is allowed only under its declared contract; otherwise return the precise issue |
| Header-only template | Use it as schema evidence only; it does not prove target data absence |
| Invalid context or native segment value | Stop affected rows when applicable mapping, format or configured reference checks fail. If native import rejects the value, retain the actual diagnostic and identify the affected field and entity. |
| Unresolved lookup-backed classification | Block the affected row before upload. Report the supplied value, field, context, lookup type and whether the exact-match result was empty, ambiguous, incomplete or unavailable. |
| Native classification rejection | Say an invalid value was provided only when the actual final diagnostic supports that diagnosis; retain the submitted value, affected attribute, message and counts. Do not blame classification input for Country, authentication, transport or unrelated failures; no automatic correction or replay |
| Incomplete reference or required input evidence | Block affected validation; do not substitute historical files, a full-data export, Fusion UI or an undocumented endpoint |
| Country validation or missing country-name input | Stop before submission if the existing-country receipt or TerritoryShortName is missing/invalid. GeographyCode, TerritoryCode and LeInformationContext do not substitute for the country-name input. After a native Country failure, inspect that mapping first, retain the actual diagnostics and revalidate before a separately approved correction. If a valid country name is already supplied, investigate the actual contract instead of replaying or assuming the same cause. Neither a Country error nor this mapping makes the two code columns mandatory. |
| Owner parent-country read is forbidden or lacks the needed attribute | Retain the read/access limitation; do not convert HTTP 403 or an unexposed attribute to absence. Select the qualified exact-parent owner-export handoff when supported and permitted. If that cannot supply the dependency, ask for explicit existing legal country and validate its country reference, marking the parent association user-confirmed; otherwise return the precise blocker. |
| Qualified owner export fails, has ambiguous scope or lacks required fields | Preserve process/status/log and scope evidence; do not use a failed/partial result, substitute the financial-task data export or copy another entity. A successful complete zero-parent export establishes absence only within its proven scope; it is not an export error or permission to create a parent. A template-only owner package is schema, not existing-country evidence. |
| Unknown custom/context prompt | Run the declared field-contract discovery/owner handoff. Only an actual missing, inaccessible, forbidden or ambiguous definition remains a blocker; do not require the user to find the native column manually. |
| Complete empty TABLE child/values, lookup view or preferred-currency result | Preserve exact result scope. TABLE child/values does not enumerate its application table, and preference/access-scoped lists do not establish global invalidity. Do not demand replication watermarks or financial full-data exports. |
| Missing specialized reference contract | Return the exact configured stored key, predicates and owning workflow. Do not guess CalendarId, supplier-site ID or an API path, and do not impose that optional dependency on unrelated fields. |
| Metadata default cannot be evaluated | Distinguish literal, typed, column-reference and expression defaults. Return a required-input issue when necessary; do not serialize a token or expression as a business default. |
| Optional template cells are blank | Continue the ordinary submitted-row workflow when key, mapped values and applicable required inputs pass. Do not invent a preservation-proof blocker; do not promise attribute readback or ignore a known native conflict. |
| Country or other parent-context native validation failure | Classify as actual native row failure. Retain the exact message, entity/attribute and final counts. A Country failure does not by itself prove the precise missing/invalid CSV field; resolve authoritative existing context and native mapping through the owning workflow before a corrected package. Do not guess a country, reuse prior state, change parent setup, or automatically replay. |
| Native warning, failure or partial processing | Preserve final status, submitted/processed/failed counts and available final import logs. Do not claim all-row success or retry the load automatically |
| Native completion | Terminal success with every submitted row processed and none failed is sufficient process acceptance, including a single-row import. Do not leave an accepted import blocked pending unrelated field-preservation evidence. Do not initiate export readback or instruct Fusion UI verification; field readback is not silently inferred from counts |
| Timeout or uncertain submission | Retain environment, task, external request/process identifier, elapsed wait, last status and next-check path in the ignored project; stop before retry/resubmission |
| Authentication/authorization | Core-managed authentication may perform its one permitted refresh for a rejected read; a repeated failure stops. Do not infer a missing role from a status code alone |
| Artifact persistence or metadata mismatch | Retain confirmed external outcomes, classify the failure and repair the evidence/path before more execution; never submit a replacement to repair local logging |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing, malformed, conflicting or duplicate input | Correct the exact rows; rerun preflight |
| catalog_or_metadata_mismatch | Wrong task/package/target or incompatible schema | Obtain the exact compatible contract; do not force a route |
| auth_expired_or_invalid | Managed read token rejected | Use the core authentication policy |
| authorization_or_privilege | Access remains unavailable | Ask the owning administrator to diagnose the observed operation |
| transport_or_environment | Connectivity or service failure | Record safe diagnostics; bounded read recovery only |
| fusion_api_error | Non-success API response | Preserve safe server diagnostics and resolve the failed stage |
| process_timeout | Process exceeds its wait budget | Report last status and request a status continuation before polling again |
| process_failed | Failed or partial native import | Inspect available final logs; correct only failed supplied intent and revalidate through the same template/import workflow |
| artifact_persistence | Required evidence cannot be retained | Repair evidence without replaying the live action |
| approval_blocker | Required authorization unavailable or changed artifact | Prepare the exact reviewable result and obtain the applicable approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation | Separate offline/assisted checks, fresh reference reads and live native outcomes |
| Execution | Exact operation, target and immutable package through the owning Run Book/Data Loader approval contract |
| Result | Actual terminal processing and counts; separate unverified readback or unsupported operations |
| Security | Redact credentials, tokens and private cache/configuration. Keep runtime identities and diagnostics in the ignored project, never reusable resources |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LEFI.VALIDATED | terminal | 60 | terminal | none | LEFI.DESIGN | stop | All applicable task checks passed; return to caller for preview and approval |
| LEFI.EMPTY | terminal | 70 | terminal | none | LEFI.INPUT | stop | Zero submitted data rows; return no-op without upload |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | A declared failure transition is reached; return issues without upload |
