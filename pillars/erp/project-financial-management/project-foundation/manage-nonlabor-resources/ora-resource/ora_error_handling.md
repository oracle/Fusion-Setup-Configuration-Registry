# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input/package | Identify row, field and correction |
| Parsed or prepared business text differs from the requested literal value | Hold before ZIP/approval, preserve the original request and mismatched interpretation, and correct the parsed value or clarify an ambiguous boundary. A baseline-derived zero-delta package does not satisfy a requested different description. |
| Native reference rejection | Use Data Loader result workflow and ProcessLog; correct names before fresh approval |
| Partial/unknown outcome | Preserve known successes and uncertainty; reconcile before retry; never blindly replay rows |
| Missing native XML | Acquire via declared template/export route; never fabricate metadata |
| Authentication/transport failure | Use owning FSCR client recovery; never automatically replay a mutation |
| Task-owned durable handoff fails | Follow the task SKILL.md Persistence failure and recovery procedure through the declared project-service workflows or Codex directives. Report artifact_persistence, completed local writes and the missing stage; stop the affected handoff before submission. A later bookkeeping failure does not undo committed Fusion changes or authorize replay. |
| Missing or conflicting DFF mapping | Report input-validation failure with resource, organization when applicable, scope, segment and missing or conflicting detail. Stop before import approval; do not silently submit only base fields |
| Fusion rejects DFF values | Use owning Data Loader status and ProcessLog; report scoped row and segment/column where identifiable. Request corrected configuration or values, rebuild preview and obtain fresh approval before retry |
| Mapping or DFF values change after preview | Invalidate the prior preview/approval; rebuild the immutable artifact and follow the owning Data Loader approval workflow |
| Update baseline unavailable or ambiguous | Identify exact target/key, incomplete baseline evidence and affected preserved fields; use the task's declared setup-data export workflow before candidate preparation |
| Unsupported identifier replacement or duplicate-create intent | Identify the existing business key; reject before ZIP rather than silently renaming, deleting or converting intent to update |
| Post-import preservation discrepancy | Retain original ZIP/hash, baseline, native status and independent saved export; report changed field/row and stop automatic replay. A new correction attempt requires new artifact and approval |
| Optional clear is ignored or reference update rejected | Report the specific requested field, prepared cell, native result and saved value; do not claim success from a completed job, restore the old value through a default, or bypass native FSM |
| Non-UI default authority unavailable | Request explicit Equipment Yes/No when its declared authority cannot establish the flag. For omitted new business dates, hold missing/invalid timezone context; never infer host-local calendar or copy a parent date |
| Assignment start unresolved or interval invalid | Identify the resource/organization and missing context, invalid supplied date or invalid resolved interval. Preserve existing dates on omission; never clamp a default to fit the parent or end date |
| Requested DFF configuration absent in complete target metadata | Report the exact missing scope/context/segment or incompatible value restriction and the inspected authority; distinguish target configuration absence from an unavailable discovery route. Do not create/deploy metadata, invent an Attribute mapping or silently choose a substitute |
| Optional deployment evidence | No receipt/no associated job leaves deployment unknown and does not alone block preparation. Reject malformed/conflicting evidence; retain known failures and active-job holds. Require native import and saved export for acceptance |
| Constraint evidence incomplete | Report constraints_unknown with the missing property and completed checks; acquire complete rule-specific evidence. Do not treat a blanket attestation as a checked constraint or classify unknown as invalid business input |
| Context transition blocked | Report the exact selector, ownership, affected-intent or constraint reason. Missing business set/clear intent needs clarification; missing authoritative configuration/evidence needs its declared read-only handoff. No partial ZIP, forced column mapping or alternative writer is allowed |
| Unrelated baseline drift | Retain the exact unrelated delta separately from requested-record assertions; never revert an unrelated record or claim whole-environment preservation from scoped checks |
| Native parent/assignment interval error despite consistent final rows | Inspect current saved parent and children and the parent-before-child execution order. Reconcile partial commits; prepare only the remaining approved date stages under design enforcement. Do not replay successful rows or alter metadata ordering |
| Native success with unchanged expenditure reference | Do not report the requested reference change successful. The verified native route does not update existing ExpenditureTypeName; disclose the field-specific limitation and block future differing requests before ZIP. Retain any other committed changes from the original test without replay or automatic rollback |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Target, names, equipment flag, dates, immutable artifact, native create-or-update semantics and references not prevalidated |
| Rule completion | Local checks passed; not approval, submission or live verification |
| Initiation | Core Data Loader's report; initiation alone does not prove creation |
| Results requested | Core Data Loader status/errors and ProcessLog; distinguish success, failure and uncertainty |
| Update preview | Requested non-key deltas, unchanged identities, explicitly preserved field/child scope and independently acquired baseline provenance; successful preservation requires post-import readback |
| Staged date preview | Final requested dates, every intermediate parent/child date, reason for stage ordering, each immutable package and per-stage verification/approval boundary; a temporary expansion requires explicit authorization |
| DFF preview | Show target, resource/assignment row keys, flexfield code, segment name, global or exact context, destination CSV/Attribute column and proposed value. Distinguish supplied configuration from independently acquired metadata, deployment and value-set evidence; disclose every unresolved live check rather than claiming verification from a supplied mapping |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| No reference adapter | Do not block base FSM flow or invent a REST endpoint |
| DFF supplied without mapping | Do not guess mapping or discard requested fields |
| DFF configuration discovery | Use only declared non-UI owning workflows and verified supplied configuration; do not create/deploy flexfields, invent an organization endpoint or claim seeded codes prove target segments |
| Missing artifact or approval | Do not upload or initiate |
| Framework workflow unavailable | Stop and report the missing documented workflow or Codex directive. Do not import framework modules, call internal Python functions or create a wrapper as a fallback for project persistence, reference acquisition or execution. |
| Unverified names | Do not claim target existence/eligibility |
| Fusion rejects a row | Do not suppress its errors or disable native validation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| NLR.EXECUTION_GATE | decision | 6 | execution_gate | ready->NLR.RETURN_READY;missing->NLR.RETURN_ISSUES | NLR.ENFORCE_DESIGN | stop | Local validation and disclosure complete; owning Data Loader enforces subsequent approval |
| NLR.RETURN_READY | terminal | 7 | terminal | none | NLR.EXECUTION_GATE | stop | Ready for owning Data Loader preflight; no mutation authorized by this terminal |
| NLR.RETURN_ISSUES | terminal | 8 | terminal | none | none | stop | Missing, invalid or unsupported input |
