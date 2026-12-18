# Manage Classrooms Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Friendly spreadsheet is unreadable or has unknown, duplicate, missing required, or fractional Capacity values | Block only the affected intake and provide a business-field correction; do not expose raw loader metadata |
| Data Loader source is unavailable or invalid | Validate or regenerate the Excel or DAT source; do not offer direct REST creation |
| Title is missing | Block the affected row and request the Title |
| Required location value is missing | Preserve the classroom; ask for name, name fragment or code and offer new reusable-location creation through Manage Locations |
| No eligible location is returned | Report verified zero matches and offer refinement or separately approved creation through Manage Locations. Authentication errors and incomplete pages are not zero. Require fresh classroom readback after selection or creation |
| Optional owner is invalid | Offer correction or removal; never substitute another person |
| Ad hoc address is supplied | Preserve unsupported input; offer reusable-location creation only as a separately chosen and approved alternative |
| Description is missing | Ask first; default to exact Title only after explicit one-time acceptance |
| Optional contact is invalid | Offer correction or removal; never substitute another person |
| Supplier is invalid or inactive | Block until corrected or removed |
| Set is unresolved or ambiguous | Show code, name, and ID candidates and require one selection; never default COMMON |
| Optional loader identity is partially supplied or invalid | Complete one supported identity strategy or remove all optional identity fields |
| DFF context or segment is invalid | Report the exact context, segment, expected type or requiredness, and current live metadata source |
| Optional field is absent | Omit it without a question or explicit Skip; show the omission in the proposal. Supplied invalid or unsupported data requires correction or agreed removal/deferral. |
| Status has no documented accepted create value | Remove it from the artifact and disclose Fusion default behavior rather than guessing |
| Related material is supplied | Exclude it from the classroom load and retain it only for a separately supported post-create workflow |
| Lookup pagination is incomplete | Continue read-only paging before declaring no match |
| Unfiltered learningClassrooms GET returns HTTP 400 | Classify the request as an unsupported or incomplete lookup contract; do not retry with guessed query parameters and do not treat the response as zero matches |
| Optional title-collision inspection is unavailable | Continue with a proposal warning that the informational check was not completed; do not require allowReadinessOverride and do not claim title uniqueness |
| Stable-number finder returns an existing classroom | Block creation with that supplied number and show sanitized existing identity, location, and status evidence |
| Supplied ID and code or number resolve differently | Block as conflicting identity evidence |
| Core Data Loader artifact approval is absent or stale | Stop before upload or initiation and follow the authoritative core.data-loader approval workflow |
| Data Loader validation, upload, initiation, or processing fails | Follow the authoritative core.data-loader failure report and retry rules; do not substitute direct REST POST or browser creation |
| Data Loader outcome is uncertain | Stop without automatic replay; reconcile through the process report and supported read-only evidence before another load |

## Error Classifications

Location creation cancellation, failure or uncertainty preserves the classroom
and provider status; never automatically replay creation. If the location was
created but classroom readback fails, report the location as created and the
classroom as pending. Reconcile the existing location before retrying verification.

| Result Category | When Used | Next Action |
|---|---|---|
| source_validation | The Excel or DAT source is missing, unreadable, or inconsistent with live metadata | Correct or regenerate the source before mapping |
| input_validation | Required input, optional-field decision, supplied key pair, or field shape is invalid | Correct the affected row |
| selection_required | Location, person, supplier, or Set choice is ambiguous | Select one documented option |
| catalog_mismatch | Proposed field, key, Status, or DFF does not match current learningClassrooms metadata | Refresh metadata and correct or remove the affected field |
| lookup_contract_missing | A required supplier or stable-number lookup has no documented executable request | Remove the optional value or document the required lookup; do not replace it with an unfiltered collection scan |
| informational_lookup_unavailable | The optional title-collision lookup has no documented contract or returns HTTP 400 | Continue with a warning and no assertion that zero same-title classrooms exist |
| approval_blocker | Data Loader artifact approval is absent, stale, or for another artifact | Review and approve the exact immutable artifact through core.data-loader |
| transport_environment | Data Loader outcome is uncertain because of timeout, connection loss, or server failure | Reconcile with the process report and read-only evidence before any retry |
| execution_failure | Upload, initiation, processing, or verification fails | Preserve diagnostics and partial success, then request one safe next action |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Intake completion | Every required, conditional, optional, advanced, system-generated, and separate-workflow field with value, Skip, Not Applicable, or Blocked status |
| Proposal | Data Loader executor; Title, Description and provenance; identity handling; Location, Owner, Capacity, Contact, Supplier, Set, Status handling, DFF values, advanced references, related-material disposition, lookup evidence, warnings, validation, and exact loader columns |
| Data Loader approval | Use the authoritative core.data-loader approval report for the exact immutable Excel-or-DAT-derived artifact; do not add a second task approval |
| Post-create | Created, existing, blocked, failed, and unknown rows plus submitted keys, Fusion-generated ID or number, status, and any separate child-workflow result |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Any number of classrooms is requested | Do not ask whether the request is single or bulk and do not issue direct REST POST requests; use core.data-loader |
| Data Loader is selected by contract | Do not bypass core.data-loader by calling UCM upload or initiateDataLoad directly |
| Data Loader fails or is uncertain | Do not substitute direct REST POST, browser creation, or automatic replay |
| Name or location was not provided | Do not derive it from context |
| The Data Loader object does not exactly match the registered discriminator | Use the exact registered FSCR object `learningClassrooms` |
| Decimal capacity is supplied | Do not round or truncate it |
| Optional field was not answered | Do not interpret silence as Skip |
| Set or Status is absent | Do not assume COMMON or Active |
| Related material is supplied | Do not insert it into the learningClassrooms load artifact |
| An internal ID, GUID, or audit value is absent | Do not ask the user to invent it |
| Artifact changed after approval | Do not reuse the earlier Data Loader approval |
| Mutation outcome is uncertain | Do not automatically retry |
| A title-only finder is undocumented | Do not invent finder names, q expressions, required arguments, or an unfiltered learningClassrooms scan |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CL.READY | terminal | 6 | terminal | none | CL.ENFORCE_DESIGN | continue | The validated source and task context are ready for core.data-loader; its immutable-artifact approval remains authoritative |
| CL.BLOCKED | terminal | 7 | terminal | none | none | continue | Input, dependency, lookup, default, design, source, or approval blocks creation |
| CL.FAILED | terminal | 8 | terminal | none | none | continue | Validation or readiness evaluation fails unexpectedly |
