# Error Handling

Sources: Oracle, [Set Up Potential Assessment](https://docs.oracle.com/en/cloud/saas/talent-management/fatrr/set-up-potential-assessment.html#3-Set-Up-Potential-Assessment-1); HCM Tool Questionnaires task contract; `governance/error-handling-guidelines.md`.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Target preflight cannot confirm the configured environment, authenticated identity, explicit create or update intent, or required privileges for a read-only lookup | Stop before target lookup or handoff. Identify the failed preflight check and the safe next action. |
| Downstream Questionnaires requires an application release label that is unavailable | Continue under ../references/release-label-policy.md with release null and the policy-bound exception for this requirement only. Do not ask the user to choose a release or reconfirm skipping it; preserve the original finding as overridden. A missing live schema, reference, lifecycle or mutability check still blocks independently. |
| Required header business details are absent | Stop and identify the exact missing portable value; do not request a subscriber. Sections, questions, and comments behavior are not required for a header-only creation. |
| Talent Review subscriber code TR has zero or multiple target matches | Stop and report a sanitized lookup result; do not substitute a source subscriber name. |
| Potential Rating Questionnaire Template has zero or multiple exact target name matches | Stop and report a sanitized lookup result; do not infer a template code. |
| Exact active seeded TR template identity is resolved but response-format capability fields are omitted | Apply the scoped product default and carry its provenance into the Questionnaires handoff. Do not request manual radio-button evidence solely for the omitted flag. This does not waive another missing reference or lookup. |
| Seeded-template scope is unverified, explicit target capability evidence conflicts, or downstream rejects the supplied product-default context | Stop and report the precise limitation. Do not relabel a default as a live capability readback, invent TemplateFormats mappings, or silently waive downstream validation. |
| Current seeded V2 template identity normalizes successfully while an older questionnaireTemplates lookup returned zero | Keep the older zero-match diagnostic unchanged, and supply the independently resolved current V2 identity to Questionnaires through its existing current-readback input. No lookup or approval waiver is implied. |
| Seeded V2 standard collection route is unavailable/rejected, collection self link is missing/invalid, or the normalizer rejects identity/pagination | Use the declared standard resource path in ../references/seeded-template-identity.md before reporting a missing route. Preserve the actual status, safe endpoint and stage; classify API, auth, transport or catalog failure from the evidence. Stop before handoff and request maintainer correction of the supported route or current evidence. Do not request a URL property from QA, switch to a runtime-revision route, or default template identity. |
| A new assessment owner cannot resolve from the authenticated username | Stop and request one explicit target OwnerPersonNumber; never use the OAuth client identity, source/export owner, PersonId, or username alone. |
| A resolved owner is missing or different in the handoff, normalized root/direct Question rows, or returned DAT | Stop before immutable Data Loader handoff. Preserve lookup evidence and regenerate through Questionnaires with the same validated OwnerPersonNumber. Do not treat non-private status or optional metadata as permission to omit it; never patch a hashed DAT or retry a failed load automatically. |
| Direct answer codes collide, violate current length/portability, or are dropped/changed in the returned DAT | Stop before Data Loader handoff and apply ../references/answer-code-handoff.md. Preserve explicit codes and business content; regenerate caller-generated identities from the approved specification through the unchanged Questionnaires serializer. Do not patch an artifact or claim the target uniqueness scope is proven. |
| A failed load reports an existing answer value | Reconcile current target root and new-question identities, then any existing hierarchy via declared returned links before another approved attempt. A failed request is not proof of rollback; do not silently update, delete or automatically retry. |
| Required Potential or Potential Assessment rating-model prerequisites cannot be verified | Stop and report which prerequisite is unresolved; do not prepare the handoff. |
| Review-point coverage is insufficient, unverified, or unavailable | Report an advisory and continue creation or handoff with the supplied content. Do not require corrected content or confirmation, or claim verified scoring coverage. |
| Questionnaire is inactive | Stop and resolve status through the downstream Questionnaires workflow. |
| A read-only lookup fails due to authentication, authorization, transport, or a Fusion API error | Classify the failure, preserve its safe status and endpoint-path summary and ECID/request identifier when available, and stop. Only the selected read-only workflow may retry a known transient read failure within its bounded policy. |
| Questionnaire handoff is incomplete or the downstream Questionnaires skill blocks validation | Stop before DAT generation and return its validation result with sensitive values redacted. Do not prepare an alternative artifact or switch execution routes. |
| A downstream import is pending, times out, or fails | Preserve the Data Loader process/request identifier and last safe status. Let `core.data-loader` own monitoring, failure diagnostics, retry approval, and verification; do not resubmit the mutation from this task. |
| A local handoff or diagnostic artifact cannot be written safely | Stop, report an artifact-persistence failure and the intended safe destination, and do not claim the handoff is ready. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required request values are missing or malformed | Show the exact missing or invalid field and ask only for that correction. |
| Catalog or dependency mismatch | Subscriber, template, rating-model prerequisite, or owner lookup is missing, ambiguous, or unsupported | Stop and report the sanitized match result; never guess or substitute an identity. |
| Authentication or authorization | A selected read-only lookup lacks a valid session or required privilege | Stop; follow the selected authentication or role-diagnostic workflow. Do not disclose credentials or tokens. |
| Transport or environment | A read-only request encounters a transient network or environment failure | Stop or allow only the bounded read-only retry policy of the selected workflow. |
| Fusion API error | Fusion returns an unsuccessful response for a read-only lookup | Preserve the status, safe endpoint path, response summary, and ECID when available; follow the selected API workflow. |
| Process timeout or process failure | A downstream Data Loader operation is pending beyond its limit or reaches a failed terminal state | Return the recorded process/request identifier and last status; let `core.data-loader` retrieve diagnostics and decide the approved next step. |
| Artifact persistence | The approved local handoff or diagnostic cannot be stored at its safe destination | Stop and report the destination and recovery action without exposing protected payloads. |
| Approval blocker | Import, retry, overwrite, or another mutation lacks the owning workflow's required approval | Stop before the mutation and route to the owning approval gate. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Any blocked preflight, lookup, validation, handoff, or artifact write | Task code and name, failed stage, concise failure class, exact missing or ambiguous business value where safe, sanitized evidence, and one safe next action. |
| Read-only Fusion API failure | HTTP status, endpoint path without credentials or sensitive query values, response-body summary, and ECID/request identifier when available. |
| Downstream Questionnaires or Data Loader failure | The downstream status and validation or process diagnostic needed to explain the blocker, with credentials, tokens, authorization material, and sensitive questionnaire/worker data removed. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A required identity or dependency is missing, ambiguous, or unverified | Do not guess, select a close match, use source/export identity, or proceed with a partial handoff. |
| A credential, token, authorization header, cookie, or token-cache value appears in input or diagnostics | Do not repeat or persist it; redact it and follow the approved credential-handling workflow. |
| The downstream Questionnaires or Data Loader workflow blocks or returns an uncertain mutation state | Do not create a parallel DAT/FSM package, use a direct REST/browser fallback, or replay the mutation outside its owning workflow. |
| An FSM ZIP, a template/meeting association, or a DAT embedded in an FSM ZIP is requested | Explain that this workflow creates only the questionnaire through the Questionnaires HDL route. |

Do not create an FSM ZIP for questionnaire creation, embed a DAT file in another artifact, infer the canonical SubscriberName, or create an association with a Talent Review template or meeting. The downstream Questionnaires skill owns DAT metadata validation, serialization, immutable handoff, Data Loader import, and verification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| POTENTIAL_ASSESSMENT.PREPARE_QUESTIONNAIRE_HANDOFF | decision | 7 | execution_gate | handoff_ready->POTENTIAL_ASSESSMENT.ROUTE_READY;handoff_invalid->POTENTIAL_ASSESSMENT.BLOCKED | POTENTIAL_ASSESSMENT.VERIFY_QUESTIONNAIRE_PREREQUISITES | stop | The target preflight and required checks passed, and the resolved SubscriberName, resolved template code, populated validated OwnerPersonNumber preserved in the create business specification, and validated Potential Assessment specification are ready; the returned DAT requires a separate owner-parity check before Data Loader handoff for the HCM Tool Questionnaires workflow. |
| POTENTIAL_ASSESSMENT.ROUTE_READY | terminal | 8 | terminal | none | POTENTIAL_ASSESSMENT.PREPARE_QUESTIONNAIRE_HANDOFF | continue | The validated Potential Assessment questionnaire handoff is ready; any DAT creation or import remains owned by the downstream Questionnaires workflow. |
| POTENTIAL_ASSESSMENT.BLOCKED | terminal | 9 | terminal | none | none | continue | A validation, dependency, lookup, downstream, or artifact blocker is reached; return a sanitized diagnostic and safe next action without exposing protected values. |
