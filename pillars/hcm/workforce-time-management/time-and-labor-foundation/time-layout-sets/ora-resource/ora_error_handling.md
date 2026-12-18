# Time Layout Sets Error Handling

## Source Basis

- User-approved unsupported-release wording and manual application UI guidance, 3 November 2026; internal release threshold remains 27A.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Mandatory Restriction Gate blocks an update, field clear or deletion | Report blocked status, the exact source file and heading plus rule or field label, requested effect, and documented supported alternatives. Retain all requested changes and identify those not prepared or executed. For unresolved permission or evidence, report the specific gap. Do not report success or retry through another route; return to the gate only after a supported revised request or the required evidence is available. |
| Environment release is before 27A | Display the exact Unsupported release message from Disclosure Rules verbatim, then stop. |
| Feature availability is not_enabled, unavailable, or failed | Stop before capability metadata, layout search, reuse comparison, validation, preview, approval, or provider handoff. Show: “Time Layout Sets can’t continue because its administrator layout-set feature isn’t enabled or could not be verified. Ask your Time and Labor administrator to enable it for your user or verify its site-level value, then start a new session. This task doesn’t change profile options.” Keep the option code in internal evidence and use the provider-verified display label when available. The incomplete-reuse exception does not waive this prerequisite. |
| REST capability cannot be confirmed | Stop; do not select an FSM or direct REST alternative. |
| Validation, dependency, or lookup failure | Required new-layout validations and strict existing-record identity reads stop before preview or import. Only an existing-layout reuse comparison failure follows the nonblocking inconclusive path. |
| A criteria search, update, or delete has no candidate meeting every supplied condition | State that no matching Time Layout Set was found. |
| A criteria search, update, or delete has multiple candidates meeting every supplied condition | Show all matching candidates and ask the user to select one. |
| A create comparison finds one or more complete supplied-input matches | Show each candidate name and matched business criteria in the user-visible response before asking Use existing, Create separately, or Cancel. Require a selection among multiple matches. Resume an unchanged pending choice at TLS.CHOOSE_CREATE_OR_REUSE; creating separately still needs normal provider approval. |
| REST 401 or 403 | For a reuse-only read, disclose incomplete comparison and continue new-layout preparation; this does not waive authentication or privileges required by the new layout. Other required reads retain the auth/authz blocker. |
| Uncertain write outcome | Do not retry; reconcile by safe read before a new mutation. |
| Complete Summary is missing, progress-only, incomplete, stale, or cannot be formed solely from verified structured business values | Return to validation, lookup resolution, or defaulting; do not enter the provider-owned approval process and do not place a warning, diagnostic, or technical note in the summary. |
| A create comparison has only partial matches or no match | Show verified differences for partial matches and continue preparing the requested new layout. Do not ask for a reuse choice or claim equivalence. |
| An exact name exists with a different configuration | Show differences, continue separate-layout preparation, and resolve the known name conflict before preview; never overwrite or silently rename. |
| A reuse-only collection, page, canonical link, or child read is incomplete or unavailable | Mark comparison inconclusive, explain which supplied criteria could not be verified, and state that a matching layout may already exist. Continue preparing the new layout without a reuse-confirmation pause. Required new-layout validation remains mandatory. |
| User chooses Use existing or Cancel | Return the verified selected layout or cancellation respectively; do not modify an existing layout or initiate a load. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required data missing or invalid | Request correction. |
| Input validation | Complete Summary source is blank, unverified, unresolved, or metadata-only | Correct the source values before generating the summary. |
| Catalog mismatch | LOV has no exact result | Request supported value. |
| Auth/authz | REST returns 401 or 403 | Restore approved access then rerun only read. |
| Approval blocker | Preview or approval absent | Present target, operation, and artifact. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Unsupported release | Display verbatim: Time Layout Sets can't be configured through FSCR in the current Release. Configure Time Layout Sets in the application's user interface. |
| Before import | Target environment, operation, business object, and immutable import artifact or preview. |
| On failure | Failure class, stage, sanitized message, and safe next action. |
| Complete Summary is blocked | Missing or unverified business value, affected summary section, and one safe corrective action; do not disclose technical values. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Opaque key unavailable | Do not construct it from a business ID. |
| POST, PATCH, DELETE, batch, or import uncertain | Do not retry automatically. |
| A Complete Summary is presented | Do not expose identifiers, codes, keys, internal values, opaque links, request IDs, fingerprints, REST fields, API paths, methods, payload fields, DAT columns, directives, discriminators, database columns, resolver names, rule IDs, task-node names, internal statuses, technical file names, raw boolean values, diagnostics, or warnings. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TLS.PROVIDER_APPROVAL | step | 60 | execution_gate | ready->TLS.READY;blocked->TLS.HANDLE_ERROR;unsupported->TLS.HANDLE_ERROR | TLS.ENFORCE_DESIGN | stop | Verify task handoff readiness and delivery of the complete business summary, then pass configuration and summary to Data Loader; this node does not capture submission approval or execute the load |
| TLS.RETURN_UNSUPPORTED_RELEASE | terminal | 7 | terminal | none | TLS.CHECK_RELEASE_SUPPORT | stop | The environment release is before 27A; display the exact Unsupported release message from ora_error_handling.md Disclosure Rules |
| TLS.READY | terminal | 70 | terminal | none | TLS.PROVIDER_APPROVAL | stop | Task validation and visible-summary gates passed; return validated configuration and summary for the provider-owned approval process without claiming creation or submission |
| TLS.HANDLE_ERROR | terminal | 80 | terminal | none | none | stop | A declared failure occurs |
| TLS.SEARCH_SINGLE_RESULT | terminal | 81 | terminal | none | TLS.SEARCH_LAYOUT_SETS | stop | One criteria-search match was loaded completely and presented to the user |
| TLS.SEARCH_MULTIPLE_RESULTS | terminal | 82 | terminal | none | TLS.SEARCH_LAYOUT_SETS | stop | Multiple criteria-search matches were presented to the user for selection |
| TLS.SEARCH_NO_RESULTS | terminal | 83 | terminal | none | TLS.SEARCH_LAYOUT_SETS | stop | No candidate met every supplied search condition |
| TLS.AWAIT_DUPLICATE_CHOICE | terminal | 84 | terminal | none | TLS.CHOOSE_CREATE_OR_REUSE | stop | Await explicit choice for verified complete matches; resume unchanged pending choice at TLS.CHOOSE_CREATE_OR_REUSE |
| TLS.REUSE_SELECTED | terminal | 85 | terminal | none | TLS.CHOOSE_CREATE_OR_REUSE | stop | Return the verified selected existing layout without changes, upload, or import |
| TLS.CANCELLED | terminal | 86 | terminal | none | TLS.CHOOSE_CREATE_OR_REUSE | stop | User cancelled; end without side effects |
