# Service Types Reference Lookups

## Native FSM reference authority

For FSM use the selected project's fresh, terminal-successful exact-task data
export through shared.setup-export.task-level-export. Resolve the fixed parent
and exact codes from that complete original; compare Meaning uniqueness as
well as code before preparation. Never infer absence from a failed export.
Use the task-owned inspector/receipts to bind task, target, schema, run and
hashes; independently verify the actual export workflow and current state.
No external business references exist in this lookup contract. Fixed parent
joins are derived from task scope, never copied from manual comparison data.
Post-import verification requires another independent original native export.
REST resolver tables below apply only to the REST route.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_service_type_parent | Supported create/review after owning capability preflight | Fixed PJF_SERVICE_TYPE | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_SERVICE_TYPE | LookupType, Meaning, Description, CustomizationLevel, RestAccessSecured, links | Exact parent and extensible CustomizationLevel E; successful authenticated read; current identity has selected-operation privilege | Parent identity, access and canonical link | Missing, wrong type, auth failure or ambiguous response blocks changes; never create parent |
| find_service_type_codes | Create or code/list review; also pre-submit and verification | Resolved parent; exact requested LookupCode set if supplied | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_SERVICE_TYPE/child/lookupCodes; follow returned next-page links through the same trusted core client until complete | LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, links | Exact case-sensitive code match after complete pagination; complete collection for list review; reject duplicate exact identities | Per-code current row or confirmed absence; full-list completeness; canonical child links | Zero matches confirms absence only; REST mutation is retired; one permits comparison/review; multiple matches or incomplete/failed pagination blocks; never equate 401/403/404 collection failure with absence |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| PJFST.PARENT | Invoke resolve_service_type_parent only |
| PJFST.CODES | Invoke find_service_type_codes only; reuse one complete collection read for the request's codes |
| Pagination | Follow trusted same-origin next links; repeated links, hasMore without a usable continuation, failed pages or incomplete results select failure; never infer absence from first page |
| Specific review absent | Return a verified not-found result without proposing an implicit create |
| Exact identifiers | Preserve case and punctuation; URL-encode resource identifiers, never interpolate untrusted text into query syntax |
| Read failures | Stop; follow selected core bounded auth/transport handling, no alternate route |
| Verification | Independently read complete current collection and exact-match each submitted code; compare submitted fields, distinguish an unknown outcome from absence |
| Evidence | Keep sanitized identity, match count, completeness and values needed for comparison; never persist credentials or opaque links in customer-facing logs |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.PARENT | step | 40 | reference_lookup | matched->PJFST.CODES;failure->PJFST.FAILED | PJFST.DEFAULTS | stop | Supported create/review; resolve_service_type_parent |
| PJFST.CODES | step | 50 | reference_lookup | resolved->PJFST.DESIGN;failure->PJFST.FAILED | PJFST.PARENT | stop | Supported create/review; find_service_type_codes |
