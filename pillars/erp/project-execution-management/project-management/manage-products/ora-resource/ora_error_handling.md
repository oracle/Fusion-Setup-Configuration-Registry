# Manage Products Errors and Handoff

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPR.IDENTITY | decision | 15 | execution_gate | ready->MPR.REFERENCE_POLICY;not_applicable->MPR.REFERENCE_POLICY;blocked->MPR.ISSUES | MPR.INPUT | stop | Before any credential-bearing owning process; pure offline preparation records not_applicable without authenticating |
| MPR.GATE | step | 60 | execution_gate | prepared->MPR.PREPARED;pending->MPR.PREPARED;issues->MPR.ISSUES | MPR.DESIGN | stop | Source completeness and supported handoff; recheck execution identity/context for each new process |
| MPR.PREPARED | terminal | 80 | terminal | none | MPR.GATE | stop | Return prepared or prepared_with_pending_verification; never configuration success from preparation |
| MPR.ISSUES | terminal | 90 | terminal | none | none | stop | Return actual input, mapping, identity, source or native execution findings |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Malformed or missing input | Identify row, field and established required/type/length rule |
| Missing native representation | Retain selector and MPR.MAPPING_REQUIRED; do not infer invalid reference |
| Reference business validation | Record deferred_to_native_business_layer, not a passed check or readiness override |
| Missing process-bound account assurance | Stop at MPR.IDENTITY or the handoff recheck with MPR.IDENTITY_UNCONFIRMED; use the controlled sign-in handoff below |
| Native metadata/header mismatch | Retain actual task/member/header/prefix difference |
| Actual native reference or duplicate error | Retain actual row diagnostics only; do not synthesize native messages |
| Owning execution returns HTTP 401/403 | Preserve actual failing stage, HTTP status, sanitized diagnostic, endpoint and returned identifiers when available. Classify auth/authz, not invalid family or native row rejection. A fresh token does not establish effective privileges or prove the intended account |
| Partial or uncertain execution | Preserve confirmed uploads and process IDs; an absent receipt leaves the relevant outcome unverified. Reconcile before another explicitly authorized attempt |

## Task Error Catalog

These are task classifications, not Oracle localized message quotations.

| Code | Failure Class | Message | Fields / Checks | Owner and Next Action | User Action |
|---|---|---|---|---|---|
| MPR.INPUT_MISSING | MISSING_BUSINESS_INPUT | Required product business choice is missing. | Code, name, family choice or requested language | Name the genuinely absent choice | Supply that choice, not a generated ID |
| MPR.INPUT_INVALID | input_validation | Supplied field violates established type or length. | Named row/field | Show the proven constraint; no silent truncation | Correct the named value |
| MPR.CLEAR_SCOPE_REQUIRED | MISSING_BUSINESS_INPUT | Description preserve or clear intent, affected language scope or preservation context is incomplete. | ProductDesc and selected translations | Apply Description Presence Policy; collect the missing intent or scope without inventing a target value | Identify which descriptions to clear |
| MPR.CLEAR_NOT_APPLIED | native_business_validation | The selected description remains nonempty after the native operation. | Actual saved ProductDesc compared with the approved clear intent | Retain the observed result and diagnostics; establish a supported representation before another approved attempt | Review the actual outcome; no automatic retry |
| MPR.CLEAR_PRESERVATION_FAILED | VERIFICATION_UNAVAILABLE | A description-clear operation changed an unrequested value. | Complete product and translation before/after comparison | Report the actual partial outcome and delegate recovery to its owning workflow; do not assume rollback | Review the affected values and recovery proposal |
| MPR.MAPPING_REQUIRED | representation_mapping | Business selector lacks native representation. | Name-only family/language | Use its existing documented owning mapping workflow; do not invent authority | Supply a known code if available |
| MPR.IDENTITY_UNCONFIRMED | auth_authz | Intended execution account is not confirmed for the owning process. | Process, target and approved profile | Apply controlled sign-in below; do not infer account from cache or token | Confirm intended account/target and complete the owning sign-in handoff |
| MPR.EXECUTION_FORBIDDEN | auth_authz | Owning workflow returned an authorization failure. | Actual 401/403 stage and diagnostics | Environment/service owner identifies denied operation/policy and reconciles any upload; no automatic replay | Complete sign-in only when selected by owner; permission correction requires administrator diagnosis |
| MPR.VERIFICATION_UNAVAILABLE | VERIFICATION_UNAVAILABLE | Saved-state or preservation evidence is unavailable. | Affected comparison | Obtain exact evidence through owning workflow; no success/no-op inferred | None unless business decision needed |
| MPR.EXECUTION_UNSUPPORTED | EXECUTION_UNSUPPORTED | Requested operation or native binding is not established. | Operation/member/field | Complete the permitted contract | Do not supply an API as a business answer |
| MPR.DUPLICATE_CODE | native_business_validation | Native result reports a code conflict. | Actual row/result | Retain actual diagnostic and matching outcome | Correct business choice if needed |
| MPR.DUPLICATE_NAME | native_business_validation | Native result reports a name conflict. | Actual row/result | Retain actual name diagnostic separately | Correct name if needed |
| MPR.APPROVAL_REQUIRED | approval_blocker | Exact artifact and target are not approved. | Artifact/task/target | Use core Data Loader's approval workflow | Approve its concrete preview when requested |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Preparation pending | Mapping or safe source representation absent | Retain input and identify affected gap |
| Input/source issue | Proven required/type/length or native shape failure | Correct demonstrated issue |
| Authentication/authorization | Process identity unconfirmed or actual access failure | Use owning authentication/diagnosis workflow; no assumed missing privilege |
| Native failure/partial/unknown | Actual import or diagnostic result | Preserve evidence and reconcile without automatic replay |
| Process timeout | Owning wait boundary reached | Report target, operation, actual process ID, last status, elapsed wait and supported next check |
| Artifact persistence | Immutable source or evidence cannot be retained | Stop further external operation and preserve known outcomes |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Findings | Actual cause, affected fields, owner/next action and dependent Not assessed checks |
| Execution identity | Before each credential-bearing process, confirm intended account, selected target and an isolated authorization session with no existing identity-provider sign-in. Use the owning workflow's documented --force-login and --no-open-browser controls in that actual process; a separate login followed by a cache-reusing consumer is insufficient. Keep the same exact approved absolute --properties path and managed --token-cache auto context. Recheck for export, preflight, approved submission, status, readback and resume. For offline preparation record not_applicable without making a protected request |
| Controlled sign-in | Before launch obtain explicit confirmation of intended account/target and isolated authorization session. Start only the selected owning workflow with its supported fresh-login controls. Privately hand the process's authorization URL to the user without storing it. The user selects and confirms the intended account before completing authorization because the owning process may proceed immediately after callback. Do not enter credentials, inspect tokens, infer principal from a cache filename, or accept automatic SSO as account confirmation. Missing controls/confirmation returns blocked before launch. If handoff cannot complete, cancel the waiting process. An unexpected callback requires reconciliation of possible side effects, not a zero-write claim. Timeout requires a new explicitly requested process and new URL. Never launch a second login inside an active owning process |
| Trusted context | Resolve the selected task's trusted checkout independently of FDOS_ROOT. Require helper/skill paths canonically inside that checkout and FDOS_ROOT absent or canonically equal to it; reject escaping or ambiguous paths. Delegate only through its documented workflows/CLIs with the same approved absolute properties and active Run Book context. Changed account, checkout, target or profile invalidates affected evidence/approval. Do not import or call framework Python functions, including public functions |
| Assurance limit | Human account confirmation is not machine principal attestation. If stronger policy applies, report the external capability gap; do not invent identity APIs or token parsing |
| Runtime approval | Bind exact task, target, operation, supplied native values, translations, preservation intent and immutable source through the owning workflow |
| Deferred checks | Reference validity remains deferred_to_native_business_layer; source readiness does not establish native acceptance |
| Observed result | Distinguish prepared, accepted/pending, failed, partial, unknown and independently verified completion |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Initial validation | No family, language, current-product or target-uniqueness lookup |
| Missing mapping | No guessed code, display name in code column, numeric source identity transfer or invented endpoint |
| Identity/context gate absent or stale | No credential-bearing launch, cached-principal assumption, token inspection, direct authentication function or changed-profile continuation |
| Execution | No direct framework-function call, business service invocation or alternate importer in place of owning workflows |
| Unknown attempt | No automatic repeat or assumed whole-package rollback; retain any returned identifiers and reconcile |
| Sensitive material | No credentials, authorization URLs, codes, token contents or private keys in evidence or reusable files |
