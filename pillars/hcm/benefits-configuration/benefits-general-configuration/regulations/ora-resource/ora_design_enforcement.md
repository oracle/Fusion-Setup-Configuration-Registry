# Benefit Regulations Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every request | Blocking |  | The request names an object other than `benefitRegulations` or a substitute route | Use the mapped HDL object and `core.data-loader` | Yes |
| DELETE_CHANGES | Blocking | | This operation is unsupported, even if the current sample exposes it | Request a supported operation; do not prepare or execute an artifact for DELETE_CHANGES | No |
| Any mutation | Blocking |  | Current sample validation is absent or the artifact differs from that sample | Rebuild from the current sample | Yes |
| Every included translations child row | Blocking | | Prepared source or final DAT has RestAction other than PATCH, or effectiveOf other than exactly RangeMode=CORRECTION, including added range dates or inherited parent directives | Apply Translation Child Defaults in ora_defaulting_rules.md before validation and rebuild the artifact | Yes |
| Any parent date-effective row | Blocking |  | `effectiveOf` is caller-authored, missing, malformed, contains a date component other than valid `YYYY-MM-DD`, or does not match the selected operation | Derive it with the operation mapping and inspect the final DAT | Yes |
| A date-effective Create, Update, or Correction row exposes EffectiveEndDate | Blocking | | A Create row did not receive end of time, an omitted Update or Correction end date was not emitted as 4712-12-31, a supplied Update or Correction value was overwritten, or the final DAT date is not valid ISO | Apply ora_defaulting_rules.md: ignore supplied Create end dates, notify, and proceed without blocking on the supplied value; preserve valid supplied Update or Correction dates | Yes |
| End date or ZAP | Blocking |  | The 4712-12-31 EffectiveEndDate default was applied; or an End date operation lacks an explicit end date | Remove the inapplicable default and require the requested end date for End date | Yes |
| Any included section | Blocking |  | Its effectiveOf availability is unconfirmed, or effectiveOf appears on a section that does not expose it | Confirm the current per-section contract before derivation and omit effectiveOf from unsupported sections | Yes |
| Changed parent regulation rows on Update, Correction, End date, Delete (ZAP) | Blocking |  | Mandatory identity resolution under ora_reference_lookups.md is unresolved, parent current-record user-key validation fails under ora_input_validation.md, supplied or defaulted EffectiveStartDate is unresolved, or operation support is missing or ambiguous | Validate whether the current record satisfies the user key, resolve EffectiveStartDate under ora_defaulting_rules.md, and confirm operation support; require a single verified identity from resolve_regulation_identity as of that start date before artifact preparation | Yes |
| End date or ZAP | Blocking |  | Deletion/end-date scope or destructive intent is not explicit | Obtain explicit scope and current approval | Yes |
| Before approval | Blocking |  | The final immutable DAT member was not inspected for each date-effective row | Inspect and re-preflight the exact archive | Yes |
| Every request | Blocking |  | CSV export/import is proposed | Use HDL only | Yes |
| Create, or edit explicitly changes Name | Advisory warning | find_regulations_by_name | Only a pending decision or unacknowledged final warning pauses handoff; failed uniqueness checks do not block load after an explicit decision and warning acceptance | Suggest a unique name from user-supplied alternatives or an explicitly supplied naming convention; do not invent naming patterns or business values | Apply only exact displayed selected values and recheck them; Keep as configured and Skip retain submitted values |

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Mandatory checks | Complete existing input, sample, user-key validation, date-effective, dependency, and design checks. |
| 2 | Name checks and recommendation | Check applicable names within user input and in the application using find_regulations_by_name as of the resolved start date; present the recommendation and record the decision. |
| 3 | Revalidation and final warning | Revalidate exact changes selected by Apply; repeat both uniqueness checks on final values and accept any warning whose final evidence has not already been acknowledged. |
| 4 | Loader handoff | Send final values and decision evidence to core.data-loader for final immutable artifact preflight, preview, and its separate approval. |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
| --- | --- | --- | --- |
| find_regulations_by_name | Create or edit explicitly changes Name; repeat after Apply and refresh stale evidence on resume | Application name conflict result as of the resolved start date, completeness, and sanitized evidence | ora_reference_lookups.md |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
| --- | --- |
| Affected configuration | Identify Regulations, operation, affected logical regulation and submitted row references, and Name. |
| Current state | Show submitted Name and proposed resulting Name, conflicting input rows and application matches; for edits show the verified current name or disclose that current state is unavailable. |
| Why the recommendation is shown | Explain that Name should be unique; show input conflicts, application conflicts, or why uniqueness could not be established. Never present an incomplete or failed lookup as proof of uniqueness. |
| Resolved context | Show target environment, resolved start date, operation, validated user-key context when applicable, input comparison scope, application lookup result and completeness, and safe evidence references. |
| Exact recommended changes | Show original and exact proposed Name for each affected regulation and all required same-record key/reference changes supported by current metadata. Use only user-supplied alternatives or an explicitly supplied naming convention. Check each candidate in input and application at the same start date before claiming uniqueness. If no supported candidate exists, request one before executable Apply; Keep as configured and Skip remain available. |
| No change has been made | State exactly: No change has been made. Show this before the initial decision; after Apply disclose staged input changes and that application changes still require loader approval. |
| Decision choices | Present Apply, Keep as configured, and Skip. Apply stages only exact proposed values shown and selected, then rechecks them. Keep as configured and Skip retain submitted values and allow explicit acceptance of the displayed warning before loader preview. |

## Evaluation and Resume Rules

| Situation | What Happens |
| --- | --- |
| Applicability | Create, or Update/Correction explicitly changing Name. Skip unchanged-name edits, End date, ZAP, and read/verify requests. Do not infer a rename from an unavailable current name. |
| Input uniqueness | Compare exact resulting Name values across all submitted logical regulations, including unchanged rows that can conflict with an applicable create or rename. Multiple sections for the same logical regulation are one name, not duplicate records. Do not trim, case-fold, or silently rename. |
| Application uniqueness | Use find_regulations_by_name. Exclude an edited record only when current evidence verifies that it satisfies the original user key; never exclude every record sharing its name. If self-exclusion cannot be verified, retain the match as advisory unverified/conflict evidence while retaining the mandatory identity-resolution gate. Any other exact match is conflict evidence, not a target selection. |
| Persisted decision | Record the displayed recommendation, exact proposal, original and resulting values, rule, affected rows, operation, environment, start date, comparison scope, sanitized lookup/conflict evidence, selected decision, and explicit warning acknowledgement in the invoking project's decision/run record, respecting redaction. |
| Apply | Stage only exact displayed selected changes. Revalidate changed values against current sample metadata, required fields, lengths, delimiters, keys, parent current-record user-key validation, date context, and source integrity; repeat input and application uniqueness checks. Rebuild and re-preflight any changed immutable artifact through core.data-loader. A different proposal requires a new decision; never auto-adjust further. |
| Keep as configured or Skip | Retain submitted values and record the decision. Permit explicit acceptance of the displayed warning before loader preview. A decision counts as acknowledgement only when that exact warning was displayed and acceptance was explicit. |
| Final evidence and resume | Refresh stale or changed application evidence and compare rule, affected records/rows, environment, operation, resolved start date, validated user-key context, final resulting names across the input, comparison scope, lookup completeness, and conflict/error evidence with the acknowledgement. Reuse matching acknowledgement; show a fresh warning only if its final evidence has not already been acknowledged. |
| Still failing after Apply | Duplicate names or an inability to establish uniqueness remain advisory. Allow an explicit decision and acceptance of the final warning to continue. Another Apply starts a new persisted review, lookup, and validation pass. |
| Loader boundary | Complete recommendation presentation, decision, revalidation, and final warning acknowledgement before Core Data Loader handoff and preview. Best-practice failure alone does not block the load after an explicit decision. Mandatory schema, user-key validation, dependency, artifact, and approval checks still apply. Recommendation decisions do not authorize a load or replace core.data-loader's separate approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BEN_REG.ENFORCE_DESIGN | decision | 40 | design_enforcement | compliant->BEN_REG.LOOKUP_NAME;blocked->BEN_REG.HANDLE_ISSUE | BEN_REG.LOOKUP_TRANSLATION_LANGUAGES | stop | Enforce mandatory object, sample, date-effective, artifact, and destructive-operation controls, applying the regulatoryBodies/translations Child Row Identity Exemption in ora_input_validation.md and preserving supplied child values, including exact translations child RestAction=PATCH and effectiveOf=RangeMode=CORRECTION only; uniqueness remains advisory |
| BEN_REG.REVIEW_NAME | decision | 42 | design_enforcement | clear->BEN_REG.RECHECK_DECISION;apply->BEN_REG.RECHECK_DECISION;keep->BEN_REG.RECHECK_DECISION;skip->BEN_REG.RECHECK_DECISION;pending->BEN_REG.HANDLE_ISSUE | BEN_REG.LOOKUP_NAME | stop | Check input uniqueness and application evidence; display Recommendation Presentation Contract and persist exact proposal and decision; clear only when not applicable or no recommendation fails |
| BEN_REG.FINAL_WARNINGS | decision | 47 | design_enforcement | clear->BEN_REG.GATE_EXECUTION;acknowledged->BEN_REG.GATE_EXECUTION;pending->BEN_REG.HANDLE_ISSUE | BEN_REG.RECHECK_NAME | stop | Evaluate final input and application evidence after revalidation; accept only warnings not already acknowledged; advisory failure can proceed after explicit decision and acknowledgement |
