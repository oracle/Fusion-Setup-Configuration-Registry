# Execution Gate and Recovery

Use Core Data Loader's live preview and approval, memory-only capture, error
classification and no-write-retry rules. The Communicate session validates task identity
and consumes approval once; no saved preview or second prompt is used. The gate
is not applicable during preview. Parent Plan Copy execution owns final status
and log verification. Retain recovery identifiers only in the host session after
partial failure. Read-only monitoring requires a separate user request.
Use scripts/monitor_import.py with the retained import name, Plan Copy ID and
mapping request ID; it requires no ZIP and rejects non-GET calls. Import and
monitoring failure events preserve the parent's failureClass and stage. Failures
before mapping submission lack the required request ID and cannot use this route.
Automated Communicate evaluation is unavailable.
Parent contract: [Execution Gate and Recovery](../../../../benefits-configuration/benefits-eligibility/eligibility-profiles/ora-resource/ora_error_handling.md). Load it for this node; the child overrides above take precedence.

For the confirmed supporting-object HCM_LOOKUPS response-shape mismatch, return
`exclusionProposal` while remaining failed. The host may offer an explicit
whole-tab scope reduction using `--exclude-affected-tab` plus `--exclusion-reason`.
Show removed objects, dependent criteria and population impact before scope consent.
Restart validation; require nonempty profiles, all remaining references and fresh
final import approval. No implicit exclusion, lookup waiver or write retry is
permitted. Other failure classes retain the parent stop/recovery behavior.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COMM_ELIG.GATE | decision | 5 | execution_gate | approved->COMM_ELIG.READY;approval_missing->COMM_ELIG.AWAITING | COMM_ELIG.DESIGN | stop | Immediately before approved native Plan Copy execution. |
| COMM_ELIG.READY | terminal | 6 | terminal | none | COMM_ELIG.GATE | stop | All preparation and approval gates have passed. |
| COMM_ELIG.AWAITING | terminal | 7 | terminal | none | COMM_ELIG.GATE | stop | Preview is ready; wait for standalone approval. |
| COMM_ELIG.FAILED | terminal | 8 | terminal | none | none | stop | A validation, dependency, lookup, design, or execution blocker is present. |
