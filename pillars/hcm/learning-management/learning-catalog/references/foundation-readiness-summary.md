# Learning Catalog foundation readiness summary

Use this summary before detailed intake for an available Catalog task. It is a
business-facing projection of the selected child's current preflight evidence,
not another validator or a blanket checklist.

## Display states

| Evidence result | Display state | Required behavior |
|---|---|---|
| Current attributable check passed | Satisfied | Usually suppress; show when it establishes an important prerequisite or the user requests the full inventory. |
| Current evidence proves a different value or missing required setup | Change needed | Explain the affected operation and route a separately owned proposal. |
| Denied, empty, ambiguous, incomplete, stale or unsupported read | Unverified | State the evidence gap. Do not call the setting missing or disabled. |
| Current evidence proves the trigger does not apply | Not applicable | Suppress unless the user requests the full inventory. |

## Applicable checks

Select only checks triggered by the requested task and operation:

- Application profile options and their configured versus signed-in effective
  values.
- Required deployed DFF contexts and value sets.
- Exact task registration, template and supported operation in Data Loader.
- Functional access plus object/CAP scope.
- Catalog Administration Profile identity, status, visibility and contributor
  or all-items evidence when the operation uses a CAP.
- Exact reference values such as language, questionnaire, HCM list, instructor,
  supplier or classroom when supplied by the request.
- Content processing and binary staging only when Self-Paced Learning content
  uses those paths.

Present dependency, state, impact and one next action. An empty
`profileValues` result for a confirmed definition is `Unverified`; use the
declared profile provider to establish the configured Site value and signed-in
effective value separately. Do not weaken the operation-specific gates or ask
the user for settings that the request does not use.
