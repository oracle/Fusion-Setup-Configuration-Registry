# Terms and Conditions Issues and Handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| MTC.CONTEXT_UNAVAILABLE or MTC.DESTINATION_UNVERIFIED | Return the missing, conflicting, or refused binding to the owning workflow. Stop the affected acquisition or load. Mark dependent checks Not assessed |
| MTC.INPUT_REQUIRED or MTC.INVALID_FIELD | Report the field and original row. Ask for an explicit From Date when a new term omits it. For an overlength field report the supplied length and its limit. For resulting date order show both dates and the permitted correction |
| MTC.DUPLICATE_INPUT | Report exact keys and every original row. Stop the package before preparation |
| MTC.IDENTITY_UNVERIFIED or MTC.RESTRICTION_CONFLICT | Report complete evidence and affected identities. Ask for an identity or explicit restriction decision only when verified evidence supports it |
| MTC.LANGUAGE_REQUEST_UNQUALIFIED | Report an invalid or unsupported Update mapping or missing Create language evidence. Route a catalog or native package evidence gap to the owning workflow |
| MTC.LINKED_EFFECT_UNVERIFIED | When the post-import readback is incomplete, report the affected category, term and source linkage. Leave saved-state verification pending until the owning export workflow provides a complete result |
| Known effect on unrequested translations | Show the expected change and the linked translations it would affect. Hold the package while the parent update would change an unrequested translation or conflict with an explicit preservation requirement |
| MTC.BASELINE_UNVERIFIED or MTC.PACKAGE_MISMATCH | Name the missing row, linkage, header, unsupported change or unexpected value. Assign the issue to the input owner or workflow owner according to cause. Revalidate before approval |
| MTC.READBACK_MISMATCH | Report exact intended and saved values, affected keys, preservation differences, original process identifiers and evidence. Reconcile before any retry |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input or catalog mismatch | Invalid input, duplicate identities, wrong task, unqualified operation or malformed package | Hold until corrected and revalidated |
| Authentication, authorization or environment | Owner refuses access, context or destination | Return to the owning workflow. Dependent checks stay Not assessed |
| Process failed or uncertain | Owner reports failed, timed out or uncertain execution | Retain original process identity and diagnostics and verify saved state before a retry |
| Verified | Terminal result and independent readback match the exact approved result | Record the verified change and preservation evidence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTC.RESULT | decision | 60 | execution_gate | inspection->MTC.OBSERVED;configuration->MTC.READY;issues->MTC.ISSUES | MTC.VALUES | stop | Verify the final native archive against the plan and owner context. Preview the parent changes, qualified create translation strategy and saved translations to preserve. Verify Language, SourceLang and text independently after import |
| MTC.OBSERVED | terminal | 70 | terminal | none | MTC.RESULT | stop | Return verified baseline observations |
| MTC.READY | terminal | 80 | terminal | none | MTC.RESULT | stop | Hand the validated plan and archive to the owning approval workflow |
| MTC.ISSUES | terminal | 90 | terminal | none | none | stop | Return blockers with original input rows, owner, next action and dependent Not assessed checks |
