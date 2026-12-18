# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Required input, operation intent, root key, or reusable-placement hierarchy is missing | Stop and identify only the missing or ambiguous business value. |
| OwnerPersonNumber is required by `PrivacyFlag=Y` or exact current operation metadata, but it is missing and no exact owner identity details were supplied | Stop before DAT rendering and request OwnerPersonNumber or an exact display name plus any known work email or assignment context for read-only discovery. Do not apply this blocker to a public template when current metadata marks owner optional and no owner was supplied. |
| Owner discovery returns no exact distinct person | Stop before template-service use or DAT rendering and request more exact identifying detail; do not invent or rank a person number. |
| Owner discovery returns more than one distinct PersonNumber | Display every distinct sanitized candidate with PersonNumber, DisplayName, and only returned differentiators needed for selection. Ask the user to choose one and stop until selection; do not select the first or nearest person. |
| A provisional or user-selected OwnerPersonNumber has not passed exact revalidation | Stop before DAT rendering. Requery the exact PersonNumber and require exactly one active accessible case-exact identity. That result is sufficient reference validation; do not demand an undeclared subscriber-specific permission proof. For a private template, disclose that the resolved owner becomes the editor. Fusion/Data Loader enforces runtime authorization. |
| Live Data Loader metadata is unavailable, incomplete, stale, or ambiguous | Stop DAT preparation and refresh the paginated collection and returned detail/template evidence. |
| An operation, component, attribute, key, or mandatory indicator differs from the target contract | Stop before preview and report the first exact difference; never hard-code UPDATE, assume DELETE, or rewrite the target schema. |
| `commonLookupsLOV` returns no rows for `HRC_YES_NO` or `YES_NO` | Do not classify this as a flag-validation failure and do not retry the generic LOV. That endpoint is not the domain authority for these names. Instead, require the exact selected current component/attribute/operation metadata and run `resolve_template_yes_no_domain`; proceed only for an allowlisted attribute whose metadata declares one of those exact names and whose supplied value is exact `Y` or `N`. |
| An allowlisted Yes/No attribute lacks exact selected metadata or declares another value source | Stop that field before DAT rendering. Do not infer a Boolean domain from the attribute name, `Flag` suffix, sample DAT, another component, or another operation. Resolve the actual declared catalog when a task resolver supports it; otherwise report the metadata/value-source gap. |
| A create root already exists, an update target is absent, or submitted hierarchy keys collide | Stop and report operation intent, complete key, and match count; never convert intent implicitly. |
| A template resolves in the LOV but not as one authoritative full-resource template | Stop before DAT rendering. Report the identity-contract mismatch and do not treat LOV IDs or a backing QuestionnaireId as a full-template update key. |
| An update target exists but mutability or current values are incomplete | Stop before DAT rendering and report whether root permission, in-use/seeded/locked state, per-field/per-component editability, changed-field selection, current emitted values, or affected-child identity failed. Do not fall back to sparse guessed values. |
| An update changes a root or child user key, or omits a child with destructive intent | Reject the update. Preserve omitted children; handle rename, move, resequence, replacement, or removal only through a separately supported lifecycle contract. |
| A referenced question, owner, format, scoring value, or hierarchy parent is missing, ambiguous, or cross-subscriber | Stop the affected template hierarchy and report its portable business key. |
| RandomQstns or RandomAnswers has a null root LookupName | Do not stop solely for that omission. Only for the exact applicable root fields `QuestionnaireTemplate.RandomQstns` and `QuestionnaireTemplate.RandomAnswers`, run the closed same-registration Section corroboration in `resolve_live_template_randomization_order`; proceed only when both Section.QuestionOrder and Section.ResponseOrder declare `HRQ_QUESTION_ORDER`, the complete current catalog resolves, and the supplied value is one exact V or R code. Otherwise stop and report the first failed corroboration. |
| RandomQstns or RandomAnswers lacks a complete current `HRQ_QUESTION_ORDER` catalog or exact code match | Stop before DAT rendering. Report the affected field, direct-or-corroborated source route, and catalog evidence gap; do not substitute Y/N, a display meaning, or a value copied from a sample. A non-null conflicting root LookupName must not use the null-root fallback. |
| A suggestion-capable reference has zero exact matches | Preserve the raw value, retrieve only its declared restricted target catalog, show at most three exact candidates, and stop DAT rendering for explicit approval. Incomplete candidate retrieval or no eligible candidate remains MISSING or FAILED. |
| A reference-value suggestion is approved | Bind approval under the parent suggestion contract, rerun the original exact resolver and compatibility checks, and create a new immutable preview. Invalidate approval when the target, request, parent key, catalog, candidate set, or selected value changes. |
| A missing reusable question is encountered | Stop the placement and create or correct the question through Question Library first; do not generate an embedded/direct question in the template hierarchy. |
| A DAT child is orphaned | Stop the affected hierarchy and report the template key, section sequence, and component. |
| Questionnaire Template translation data is supplied | Classify it as UNSUPPORTED and stop before any language lookup, DAT rendering, packaging, or submission, regardless of target registration. |
| Embedded/direct question data, an Answer row, or attachment component/content is supplied | Classify it as UNSUPPORTED and stop before DAT rendering. Remove the unsupported data; do not treat a scalar AttachmentAllowed field as permission to package content. |
| A release-specific behavior such as DateResponse update parity is unverified | Mark the behavior UNSUPPORTED for automatic handling and require current implementation-owner or runtime evidence. |
| The approved DAT or ZIP changes after preview | Invalidate approval, create a new immutable fingerprinted preview, and request approval again. |
| HDL import/load fails, partially succeeds, or is uncertain | Stop dependent questionnaires, preserve sanitized attempt evidence, and reconcile exact target keys before any retry. |
| Load succeeds but readback differs in header, controls, or supported reusable-placement hierarchy | Classify verification as FAILED or PARTIAL and report exact mismatches; do not declare completion. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, reference, current state, live metadata, hierarchy, or approval is absent | Supply or refresh the missing evidence and rerun validation. |
| UNSUPPORTED | A requested embedded/direct-question definition, Answer row, Questionnaire Template translation, attachment component/content mutation, other component, attribute, operation, subscriber behavior, or implementation-gap workaround is outside the safe scope or lacks current proof | Exclude it and obtain implementation-owner confirmation. |
| FAILED | Schema validation, dependency resolution, import, load, or verification fails | Stop, preserve sanitized evidence, correct the source, and generate a new preview. |
| PARTIAL | Some approved rows loaded but the full template hierarchy did not | Stop dependent work, reconcile successful keys, and prepare a separately approved corrective attempt. |
| HDL contract violation | DAT identity, operation, component, attribute, key, supported hierarchy, packaging, or cardinality is invalid | Correct against current live metadata and regenerate the artifact. |
| FSM evidence contract violation | The immutable two-part graph, metadata, file, header, or parent-key contract is invalid | Restore the source export before deriving HDL or reconciling results. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Task code and name, target and either verified release or bound current-target unavailable-release evidence, operation intent, live metadata timestamp, DAT and ZIP identity, fingerprint, hierarchy counts, root and child keys, supplied and preserved values, dependencies, exclusions, warnings, and HDL route. |
| Reference suggestion | Original value, value family, at most three exact restricted target candidates, ranking reasons, any uniquely probable candidate, target and parent key, catalog timestamp, fingerprints, and exact approval required. |
| Owner selection | Supplied identity details, complete distinct candidate count, every sanitized candidate's PersonNumber and DisplayName plus only needed returned differentiators, target, lookup timestamp, and the exact user selection required. This is identity selection, not similarity suggestion or Data Loader approval. |
| Failure | Affected template key, attempt stage, sanitized loader message, verified side effects, unresolved outcome, and one safe next action. |
| Verification | Exact root and child readback keys, expected and observed counts, control or behavior differences, and ALL_GOOD, PARTIAL, or FAILED outcome. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing or ambiguous identity or reference | Do not select the first result, copy a source ID, or generate a substitute code. |
| Owner identity details are supplied without OwnerPersonNumber | Do not emit the name or another hint, use an unfiltered worker collection, stop after a partial page, choose among distinct people automatically, or treat discovery-only evidence as exact identity. After exact revalidation, do not add a second permission gate that has no declared resolver. |
| A suggestion-capable value is non-exact | Do not select the first, nearest, or probable value automatically. Do not suggest from an incomplete, cross-subscriber, inactive, unauthorized, or capability-incompatible candidate set. |
| Missing or inconsistent live HDL metadata | Do not generate from a stale sample, invent a component, operation, required field, or endpoint, or claim readiness. |
| Missing reusable question | Do not silently create it inside the template hierarchy. |
| Embedded/direct question definition, Answer row, or attachment component/content | Do not emit it even when target metadata exposes a component. A registered scalar AttachmentAllowed field does not authorize attachment content. |
| Questionnaire Template translation | Do not resolve, generate, package, or submit it. Target registration, `TemplateFlag=Y`, and parent/language evidence do not extend the current procedure. |
| Unregistered lookup or write behavior | Do not invent a REST request, direct Fusion write, or alternate execution route. |
| Failed, partial, or uncertain import | Do not automatically replay, reuse stale approval, continue dependent questionnaires, or delete compensation data automatically. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| QTPL.HANDLE-ISSUE | step | 50 | error_handler | handled->QTPL.RETURN-ISSUES | none | stop | Any validation, lookup, dependency, defaulting, or design check fails, requires explicit reference-value approval, or requires user selection among distinct owner candidates before continuation |
| QTPL.READY | terminal | 60 | terminal | none | QTPL.ENFORCE-DESIGN | stop | The Questionnaire Templates request is ready for immutable HDL preview, not authorized import |
| QTPL.RETURN-ISSUES | terminal | 70 | terminal | none | QTPL.HANDLE-ISSUE | stop | An issue has been classified and disclosed |
