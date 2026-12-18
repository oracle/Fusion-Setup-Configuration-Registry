# Design Enforcement

## Mandatory Restrictions

Source: user-directed enforcement of existing update, field-clearing and deletion restrictions, 5 November 2026.

Apply these Design Rules at the skill's Mandatory Restriction Gate, before preparing a payload, DAT, CSV, ZIP, approval preview or provider handoff, and again on resume or changed intent. This is a pre-execution policy check, not a new execution route or permission. Keep existing release-first lookup order and stage-specific evidence requirements. Resolve conditional restrictions only through their already declared lookups; missing evidence blocks the affected preparation, not an otherwise permitted evidence read.

Cite the exact underlying operation or field rule by file, heading and rule/field label; this general policy alone is not the source of a product prohibition. Use the Restriction Sources below and the selected task's declared provider contract. Preserve explicitly supported exceptions, user choices, usage-review approvals and valid field clears. Do not turn a permitted conditional action into a blanket prohibition.

## Restriction Sources

| Source | Restriction Authority |
|---|---|
| ../SKILL.md#supported-operations-and-data-contract | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ora_design_enforcement.md#design-rules | Existing task-specific field and operation rules; identify the applicable original row |
| ora_input_validation.md#required-groups | Existing required groups for the selected operation and field |
| ora_input_validation.md#field-validation | Existing field validation for the selected operation and field |
| ora_error_handling.md#refusal-rules | Existing refusal rules for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Reuse-or-Create Decision

After a successful search, show each candidate's saved business configuration, match reasons, material differences and unknowns. Ask **Reuse existing** (with a specific selection) or **Create new**; never select the first or an exact-name result automatically. If no candidates were found, explain the search scope and ask whether to create a new set or refine the search. Pending selection returns TAS_CHOICE_REQUIRED and does not prepare a package.

Keep a prior choice for the unchanged environment, requirements and selected identity. Explicit edits and unchanged approved import continuations bypass this choice, retaining the existing operation. Changed requirements or environment invalidate affected suitability decisions and evidence. Resuming after a focused answer continues from the saved search or selected-reuse context rather than restarting intake.

Selecting reuse requires TAS_VERIFY_REUSE. Return the saved Name and a business-only configuration summary only after suitability is verified, including confirmation for a name-only request. Clearly state that the set is reused without modification and that downstream association is separate. TAS_REUSE_READY is terminal: no create defaults, package, validated ZIP disclosure, Data Loader handoff or import approval belongs on this branch.

Selecting Create new enters the existing create/edit validation path. Confirmation to prepare a new set is not import approval; Core Data Loader retains its single approval gate. If a saved set has the proposed name, require a distinct confirmed new name before package preparation. Do not overwrite that set or switch the user's create choice to reuse or edit. A similar saved configuration can inform a proposal only through verified evidence, never as an undocumented default. Explicit edits resolve exactly one saved target independently of the proposed new settings; they do not need to match the target's old behavior.

## Display Level mapping gate

Apply the authored mappings `Day -> DAY`, `Detail -> DETAIL`, and
`Time Card -> TIMECARD` for explicit selections, case-insensitively after
whitespace normalization; also accept TimeCard. Absence of these codes in an
export is not a blocker. Require one supported choice per populated row.
Normal input, fresh package, reference, row-scope and Data Loader approval gates
still apply. Preserve unrelated saved rows and stop on an actual target
validation error rather than trying alternative codes.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Prove the route | A fresh same-task export must establish the FSM CSV route and package shape. |
| 2 | Check current profile usage | For Update verify complete current Time Profile usage of the selected saved set through check_time_attestation_set_profile_usage. |
| 3 | Constrain the change | For an update, include the selected parent and its complete desired child collection. Preserve existing child rows exactly as exported unless the approved change modifies or removes them, including sequence changes only for an explicitly requested insertion or reorder, and exclude other sets. |
| 4 | Validate the package | Validate the exact FSM ZIP against the fresh export and task-specific field rules. |
| 5 | Generate Complete Business Summary | Generate the Complete Business Summary and Defaults Applied only from verified structured business values after validation, lookup resolution, and defaulting. |
| 6 | Complete import preflight | Complete Core Data Loader validation, retain immutable validation in the live session, persist sanitized task-local ZIP validation evidence, and complete Task Hook validation for the exact ZIP. |
| 7 | Disclose the validated ZIP | Immediately beneath those tables, display one direct link to the exact validated ZIP. |
| 8 | Review update usage | After the summary, defaults and validated ZIP link, show all consuming Time Profiles, current and proposed changes and shared impact before the final provider question. |
| 9 | Gate provider approval | Request one approval immediately before upload and import, after every validation gate passes. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Before package preparation | Blocker |  | No fresh same-task export or FSM route evidence | Stop and obtain a validated fresh export | Yes |
| Before Core Data Loader handoff | Blocker | resolve_questionnaire_lov | The WTM-owned Questionnaire check lacks current-target provenance, complete eligible pages or one normalized exact match under resolve_questionnaire_lov; a selected version is missing or ambiguous | Complete the WTM read-only resolver; stop for missing, ambiguous or failed evidence. Revalidate an explicitly selected suggestion; never infer identity or eligibility | Yes |
| Before Core Data Loader handoff | Blocker | resolve_time_category_lov | A supplied Time Category does not resolve to exactly one returned TcatName from timeCategoriesLOV | Resolve the supplied value through the documented lookup; do not infer an ID or select a partial match | Yes |
| Before Core Data Loader handoff | Blocker |  | Name is blank; after skill computation a populated attestation row has a missing, nonnumeric or duplicate Processing Sequence, or sequences conflict with the intended row order; an Initiating Event is outside IN, OUT, Save, Submit, or Resubmit; or Display Level is blank or outside Day, Detail, or Time Card | Complete skill-owned sequence computation and correct the attestation data before handing the ZIP to Core Data Loader; missing user-supplied sequence numbers are not an intake blocker | Yes |
| Before Core Data Loader handoff | Blocker |  | Metadata XML casing, task-scoped CSV, keys, or row scope is invalid | Rebuild only from the validated export | Yes |
| Before Core Data Loader handoff | Blocker |  | An update ZIP contains a parent or child row for another Time Attestation Set, omits an existing child row without an approved removal, or changes an existing child row outside the approved change | Rebuild the ZIP with the selected parent and complete reconciled child collection | Yes |
| Before Core Data Loader handoff | Blocker |  | The Complete Business Summary is absent, contains an unverified, blank, null, unused, metadata-only, or technical value, or omits a supplied business value or applied default | Regenerate the summary from verified structured values using business labels and display values only | Yes |
| Before Core Data Loader handoff | Blocker |  | The exact validated ZIP link is not displayed immediately after the Complete Business Summary and Defaults Applied | Display the direct validated ZIP link after the two tables, then hand the same ZIP to Core Data Loader | Yes |
| A Questionnaire must be created or corrected | Blocker | resolve_questionnaire_lov | The task proposes Questionnaire work directly, treats an unverified local artifact as a resolved dependency, or reuses attestation approval for Questionnaire mutation | Return the dependency to the invoking workflow for the owning Questionnaire route and its approval gates; resume only after current-target verification | No automatic fix |
| Any operation | Blocker |  | Proposed direct REST mutation, HCM Data Loader conversion, or unrelated exported-value change | Use only the declared FSM ZIP flow | Yes |
| Before updating an existing set | Blocker | check_time_attestation_set_profile_usage | Current Time Profile usage is missing, incomplete, stale, identity-mismatched or not prepared for final disclosure | Complete the declared usage lookup and current-versus-proposed review before provider approval; do not infer unused from absent evidence | Yes |

## Existing Set Update Usage Review

| Situation | What Happens |
|---|---|
| Every Update | Display the selected saved attestation set name and every consuming Time Profile by verified business name, plus current and proposed business values. Explain that changes can affect all listed Time Profiles. Place this disclosure outside the business-only Complete Business Summary and Defaults Applied tables, after the existing validated ZIP link and before Core Data Loader's one final approval question. |
| Verified unused | State that the complete current-effective-date lookup found no current Time Profile usage. An unused result still requires final update approval. |
| Single provider confirmation | Core Data Loader's existing final approval confirms both the update and disclosed usage impact. Require a contextual affirmative after the complete review and exact provider preview. Initial intent, plan approval, silence, refusal or pending input is not import approval. Do not ask a separate usage confirmation and do not upload or import until provider approval is received. |
| Provider handoff | reviewed means disclosure is prepared for display with the final provider preview, not permission to submit. Preserve the FSM package, provider preview and approval ownership. The task summary, validated ZIP link and usage disclosure must remain visible before the provider's final question. |
| Review changes | Changed environment, saved set, current date, known usage, proposed changes or validated package invalidate confirmation; refresh the usage lookup, redisplay the review and obtain fresh provider approval. |
| Create and read-only reuse | Preserve existing create and reuse behavior; no update usage lookup, impact review or extra confirmation is required. |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_questionnaire_lov | A Questionnaire is supplied in an attestation row | WTM-owned verified current-target Questionnaire, eligibility, exact identity/version and complete source evidence | ora_reference_lookups.md |
| find_time_attestation_set_candidates | Before a new-set proposal | Saved configurations, criteria, reasons, differences, unknowns and export evidence | ora_reference_lookups.md |
| verify_selected_time_attestation_set | A specific candidate is selected for reuse | Unique saved identity and complete configuration with verified suitability | ora_reference_lookups.md |
| resolve_time_category_lov | A Time Category is supplied in an attestation row | Time Category allowed value | ora_reference_lookups.md |
| check_time_attestation_set_profile_usage | Every Update after uniquely resolving the saved target and before final approval | Complete current Time Profile usage, persisted set identity and name, current effective date and all consuming profile names | ora_reference_lookups.md |

## Required Complete Business Summary Format

Generate the following business-only disclosure only after validation, lookup resolution, and defaulting. Include every verified business value provided by the user and every default actually applied. Omit blank, null, unused, and metadata-only values. Show populated child records only when they have values, and use business labels and verified display values only. Never show identifiers, codes, keys, internal identifiers, opaque links, request IDs, fingerprints, technical fields, REST fields, API paths, methods, payload fields, DAT columns, directives, discriminators, database columns, resolver names, rule IDs, task-node names, internal statuses, raw Boolean values, warnings, diagnostics, or technical notes.

```md
## Complete Business Summary
| Business Setting | Selected Value |
|---|---|
| <business label> | <verified business display value> |

## Defaults Applied
| Business Setting | Default Applied |
|---|---|
| <business label> | <verified default display value> |
```

## Validated ZIP Disclosure

Immediately beneath those tables, show a direct link to the exact validated ZIP. Display identifiers as resolved business display names, codes as verified business meanings, Boolean values as Selected or Not selected, Enabled or Disabled, or Yes or No, and internal statuses as verified business-friendly values such as Draft or Submitted. Keep technical values internally for validation and provider execution. Then hand that same ZIP to Core Data Loader, which owns the immutable preview, the single approval, and submission.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAS_ENFORCE_FIELDS | step | 40 | design_enforcement | satisfied->TAS_CORE_DATA_LOADER_HANDOFF;update_ready->TAS_REVIEW_PROFILE_USAGE;blocked->RETURN_ISSUES | TAS_VALIDATE_LOVS | stop | Validation, lookup resolution, defaulting, task-specific package enforcement, Complete Business Summary, Defaults Applied, and validated ZIP disclosure have completed; for Update also require completed current profile usage and emit update_ready; emit satisfied for Create |
| TAS_CHOOSE_REUSE_OR_CREATE | decision | 2 | design_enforcement | reuse->TAS_VERIFY_REUSE;create_new->TAS_VALIDATE_FIELDS;awaiting_choice->TAS_CHOICE_REQUIRED;not_applicable->TAS_VALIDATE_FIELDS | TAS_SEARCH_CANDIDATES | stop | Search completed or an unchanged recorded choice, explicit edit or approved import continuation is available; preserve the operation and require a specific saved selection for reuse |
| TAS_REVIEW_PROFILE_USAGE | decision | 45 | design_enforcement | reviewed->TAS_CORE_DATA_LOADER_HANDOFF;blocked->TAS_USAGE_REVIEW_BLOCKED | TAS_ENFORCE_FIELDS | stop | Update only: current complete usage, all consuming Time Profile names, current and proposed values and shared impact are prepared for display with the final provider preview. reviewed authorizes approval handoff only, never upload or import. |
