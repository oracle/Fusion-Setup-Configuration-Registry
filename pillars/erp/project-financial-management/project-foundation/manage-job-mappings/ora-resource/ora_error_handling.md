# Job Mapping Errors and Recovery

MJM codes are task-authored classifications. Preserve actual native messages
separately; these codes are not Oracle error numbers.

## Error Situations

| Situation | What Should Happen |
|---|---|
| One established lookup cause affects several fields/checks | Report the cause once, list every affected record index and role/check and mark dependent checks Not assessed. Preserve the business choices |
| Independent failures are established | Return one consolidated blocker report with Problem, Affected record indices and fields/checks, Owner, Next action and User action |
| HCM framework discovery or version preflight fails | Preserve a failed catalog read as MJM.LOOKUP_UNAVAILABLE and incomplete or contradictory version evidence as MJM.LOOKUP_INCOMPLETE. Report the cause once and mark dependent checks Not assessed. Stop before jobs transport or alternate-version retry; do not report a business reference as absent |
| FSCM export framework qualification fails | Preserve catalog/access failure as MJM.LOOKUP_UNAVAILABLE and missing, contradictory or incorrectly bound catalog evidence as MJM.LOOKUP_INCOMPLETE. An incompatible discovered default or changed owner header/representation policy is MJM.EXECUTION_UNSUPPORTED. Stop before delegated exports or readback; mark baseline, absence, preparation and saved-state checks Not assessed. Requalify a later read phase and resume original process identifiers; do not replay exports or imports |
| Missing or changed local output | Stop at the known preparation/persistence stage. Do not replace an existing file or pretend the archive was submitted |
| Native conflict | Retain the actual To Job or Intermediate Job invalid-attribute message and reconcile saved state before a corrected request |
| Native mixed failure or uncertain result | Do not infer rollback from failure status or classify all rows from a diagnostic identifier string. Require complete per-key saved-state reconciliation |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MJM.MISSING_BUSINESS_INPUT | A required job or set choice is genuinely missing | Requester supplies only the named business choice; dependent checks are Not assessed |
| MJM.LOOKUP_UNAVAILABLE | Reference read or complete export failed or has no supported route | Implementation owner restores the declared read route/access. User action: none |
| MJM.LOOKUP_INCOMPLETE | Unresolved REST version preflight, partial pagination, missing collection/fields, contradictory versions, duplicate mapping keys, inconsistent native snapshot or unverified scope | Implementation owner resolves the preflight or completes the collection and exact scope. User action: none |
| MJM.REFERENCE_NOT_FOUND | Successful complete correctly scoped read found no exact combined job/set identity | Implementation owner verifies spelling, exact keys and effective scope. Ask for a choice only if a business discriminator remains missing |
| MJM.REFERENCE_AMBIGUOUS | More than one distinct current job identity matches | Implementation owner resolves full keys/history, then asks for a genuine missing business discriminator if needed |
| MJM.REFERENCE_INELIGIBLE | Exact job exists but proven inactive or outside the verified current date context | Functional owner explains the failed condition and an eligible business alternative |
| MJM.VERIFICATION_UNAVAILABLE | Identity exists but eligibility/date context or authoritative saved state is unverified | Implementation owner obtains the missing authoritative evidence. User action: none |
| MJM.CONTEXT_MISMATCH | Request, task, environment or original export release/context conflicts | Implementation owner binds the correct current artifacts. User action: none unless target choice is genuinely missing |
| MJM.DISTINCT_SETS | Resolved set identities repeat | Requester selects three distinct sets |
| MJM.EXISTING_KEY_HELD | Create finds an existing key with different Intermediate or To Job | Preserve the mapping; intentional edits require update and expected_current |
| MJM.UPDATE_TARGET_NOT_FOUND | Update has no existing immutable key | Refresh identity and baseline; never create or upsert |
| MJM.STALE_UPDATE | Expected-current job pair differs from saved state | Refresh and review before a new proposal |
| MJM.UPDATE_VERSION_HELD | Candidate changes immutable fields or unchanged job-version dates | Preserve identity and requalify references |
| MJM.SHARED_TARGET_CONFLICT | Create or update requests a To Job different from the Intermediate relationship in the same triple | Functional owner resolves the target conflict before another request |
| MJM.CROSS_TRIPLE_HELD | The same From Job and To Job Set have different To Jobs across Intermediate Job Sets in the baseline or request | Review the conflicting destinations and use a consistent To Job before revalidating |
| MJM.NATIVE_CONTEXT_UNVERIFIED | Current originals, native date context or original hash bindings are missing or inconsistent | Implementation owner establishes that native context. For verified zero-row data exports, require the owning FSM baseline ProcessDate; missing, ambiguous, invalid or conflicting date evidence holds preparation |
| MJM.NATIVE_SHAPE | ZIP members, metadata attributes/types, CSV header or row width differ from the reviewed native shape | Implementation owner reviews the changed target contract before preparation |
| MJM.SCOPE_HELD | Additional fields, changed operations, empty or malformed record lists, or incomplete native row shape | Hold the whole request; accept complete create or explicit update records and retain per-record outcomes |
| MJM.DUPLICATE_REQUEST_KEY | Two requested records resolve to the same From Job and three-set key, including name/code aliases | Hold the whole request with every affected index; never silently deduplicate or manufacture an update |
| MJM.EXECUTION_UNSUPPORTED | Business intent requires an operation or original-identity binding absent from the declared owner route, including From Job replacement, or the owning workflow cannot serve the selected operation/release | Report the precise owner capability gap before preparation; do not manufacture a new-row substitute or request different customer data as a workaround |
| MJM.INPUT_FORMAT | Local input or output cannot be processed | Implementation owner corrects local format/path/persistence, then reconciles the known stage before preparation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task validation | Six business references and create/update/already-matches/held outcome per record, package row count, omitted exact matches, established blockers, owner and next action |
| Import workflow | The owning Data Loader report and its actual approval/initiation state; no claim of saved-state success from accepted initiation |
| Later verification | Original request status, actual business diagnostics, per-key expected/observed comparison and original-row preservation |
| Sensitive data | Exclude credentials, tokens, private keys and unnecessary private configuration; retain only the evidence needed for the selected business request |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Failed or partial read | Do not report no match, invalid business input or successful validation for dependent checks |
| Broader native capability | Do not silently expand the reviewed task scope, derive clearing from a blank, or change an immutable mapping identity |
| Missing owner route or uncertain write | Do not substitute an undeclared execution route or automatically resubmit |
| Native failure status | Do not promise atomic rollback or erase verified successful state |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJM.READY | terminal | 70 | terminal | none | MJM.DESIGN | stop | Applicable task checks passed for every record with one or more new or updated mappings; delegate any requested native preparation and exact import to their enclosing workflows |
| MJM.ALREADY_MATCHES | terminal | 80 | terminal | none | MJM.MATCH | stop | Complete current evidence proves every requested mapping has one exact six-reference saved match; no archive or load is produced |
| MJM.ERROR | step | 90 | error_handler | blocked->MJM.BLOCKED | none | stop | Consolidate established independent causes with affected fields/checks, owner, next action and dependent Not assessed results |
| MJM.BLOCKED | terminal | 100 | terminal | none | MJM.ERROR | stop | The selected request is held with its actual task diagnostics and no submission |
