# Approval-Bound Reference Value Suggestions

Read this reference when a user-supplied Questionnaire reference value does not resolve exactly and the selected task declares that value suggestion-capable.

## Safety boundary

Suggestions help the user select an exact value already present in the current target. They never create a value, weaken an exact identity check, or authorize DAT generation or a live import.

Use this sequence:

1. Run the task's existing exact resolver first.
2. Enter suggestion handling only when that resolver returns zero exact matches. Multiple exact matches remain ambiguous and are not ranked away.
3. Retrieve the complete documented candidate catalog through `core.fusion-api.rest-api-client`. Apply subscriber, parent, active-state, capability, effective-date, and authorization restrictions before ranking.
4. Rank at most three exact returned candidates. For ranking only, trim outer whitespace, collapse repeated whitespace, compare case-insensitively, and treat spaces, hyphens, and underscores as token separators. Typographic similarity may order candidates but cannot validate one.
5. Mark one candidate as probable only when it is uniquely best supported by the supplied value and business context. Otherwise present the shortlist without selecting a value.
6. Require explicit approval of the complete exact target value or compatible value set. Never modify the business specification or DAT while approval is pending.
7. Bind approval to the target environment, task, portable parent business key, original input, selected exact value, catalog timestamp, source-request fingerprint, and exact ordered candidate-set fingerprint.
8. Immediately before a new immutable DAT preview, rerun the original exact resolver and every compatibility check for the approved value. Changed input, target, parent key, candidate set, catalog, or failed exact recheck invalidates approval.

Candidate retrieval failure, incomplete pagination, an empty authorized catalog, or no eligible candidates is `MISSING` or `FAILED`; do not invent a fallback.

## Suggestion-capable values

| Value family | Required candidate restriction |
|---|---|
| Subscriber name | Exact values returned by `questionnaireSubscribersLOV` |
| Question category | Same subscriber and `ContainQuestions='Y'` |
| Questionnaire category | Same subscriber and `ContainQuestionnaires='Y'` |
| Question type and response type | Exact compatible pair; permitted question type; template capability when applicable |
| Status | Exact target lookup code and meaning for the applicable object |
| Calculation rule | Exact target calculation-rule code and meaning |
| Rating model and level | Exact model; levels restricted to that approved model |
| Installed language | Fully installed target languages only |
| Reusable question | Same-subscriber active exact QuestionCode and version combinations |
| Questionnaire template | Same-subscriber exact template codes from the LOV, followed by authoritative full-template verification |
| Questionnaire | Same-subscriber exact questionnaire code and version combinations for user selection only |
| Controlling question and answer | Same-subscriber active question/version, then answers beneath that exact parent |
| Placement response override | Compatible with the referenced question and permitted by template capabilities |
| Recruiting organization, location, job family, or job function | Authorized, active/effective candidates with the complete business key; display name alone is insufficient when the target exposes additional key context |

Use a suggestion family only when the task's `ora_reference_lookups.md` declares both the exact resolver and a documented way to retrieve its bounded candidate set. An exact-only endpoint does not become a fuzzy-search endpoint.

## Owner identity discovery

Owner identity discovery is a separate canonicalization flow, not lexical suggestion of an `OwnerPersonNumber`. Use it only when an owner is required or supplied, `OwnerPersonNumber` is blank, and the user provides at least one supported worker detail.

Supported discovery details are `DisplayName`, `WorkEmail`, `AssignmentName`, `DepartmentName`, `JobName`, `LocationName`, `LocationCountry`, `LocationTownOrCity`, and `PositionName`. A task may expose user-friendly aliases such as `OwnerPersonName` for `DisplayName` and `OwnerWorkEmail` for `WorkEmail`; those aliases are discovery inputs only and must never be emitted in a DAT.

1. Require at least one nonblank supported detail. Never enumerate `publicWorkers` without a finder criterion and never treat an environment-wide worker list as an owner catalog.
2. Call the task-declared `publicWorkers` `findByWorkerAttr` resolver through `core.fusion-api.rest-api-client` with `REST-Framework-Version: 9`, `onlyData=true`, `fields=PersonNumber,DisplayName`, and only the supplied finder variables. Add only the supplied supported discriminator fields needed to verify or distinguish candidates, such as `WorkEmail`, to the field projection. Do not request or display `PersonId` or other generated IDs.
3. Follow `limit` and `offset` until `hasMore=false`. Deduplicate only identical rows with the same `PersonNumber`; never discard a distinct person-number candidate. A failed or incomplete page blocks discovery.
4. If no candidates remain, report the supplied criteria as unresolved and request corrected or additional details. Do not fall back to an unfiltered query.
5. If exactly one candidate remains, disclose its `DisplayName` and `PersonNumber`, use the number as a provisional canonical value, and immediately run the task's original exact owner resolver. Do not render a DAT unless that exact resolver passes.
6. If two or more candidates remain, display every candidate as `DisplayName` plus `PersonNumber` in deterministic `DisplayName`, `PersonNumber` order and stop. Ask the user to choose one person number or provide additional supported details. Do not rank, truncate, mark one probable, or silently select a row.
7. After the user chooses, rerun the original exact owner resolver with the selected `PersonNumber`. Because `findByWorkerAttr` may return contains-like results, fully paginate, filter client-side for case-sensitive `PersonNumber` equality, and require exactly one distinct exact worker. The user choice is not a substitute for this revalidation.
8. Treat the selected number as `OwnerPersonNumber` only. Never emit an owner name, email, `PersonId`, or assignment identifier into the DAT. One exact active accessible worker match is sufficient reference evidence for the person number. Do not infer or demand a second subscriber-specific permission proof when the task declares no concrete resolver for it. Fusion and Data Loader still enforce the authenticated operator's execution authorization.

Keep the directory payload ephemeral. Persist only the sanitized criteria fingerprint, candidate count and candidate-set fingerprint, selected `OwnerPersonNumber` when applicable, exact revalidation result, target, and timestamp. Do not persist names, email addresses, generated person IDs, or the full worker-directory response in reusable skill content or project diagnostics.

## Exact-only evidence

Never use similarity to resolve Data Loader registrations, generated IDs, owner person numbers, create/update identity and duplicate checks, AnswerCode uniqueness, version or sequence keys, current lifecycle or in-use state, downstream usage, hierarchy child identity, or returned item/child links. Owner discovery may canonicalize user-supplied worker details only through the flow above; the final `OwnerPersonNumber` remains an exact evidence gate and is never similarity-ranked or guessed. All other listed values remain exact evidence gates.

Suggestion approval is distinct from Data Loader approval. It permits only replacement of the named raw input with the approved canonical target value for a new validation and immutable preview.
