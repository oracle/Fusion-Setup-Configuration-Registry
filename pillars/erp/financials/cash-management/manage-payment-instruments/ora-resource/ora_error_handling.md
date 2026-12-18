# Manage Payment Instruments Error Handling

## Evidence Boundary

Package/template metadata establishes names and shape. Implementation sources establish the stated mappings and checks; they do not establish deployed release equivalence or successful import. Unresolved values and behavior remain blocked. A source example supplies business values only when the user explicitly selects it; its references still require verification in the chosen target.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/ambiguous business input | Ask only for exact missing mandatory/conditional value or target scope; preserve the resolved design; do not create a candidate. |
| CE_MIN_LESS_MAX_PAYMENT | Disclose the minimum/maximum conflict and request corrected values. |
| CE_NO_BU_ASSIGNED_PMT_INSTR | Disclose AP-use/BU assignment dependency; do not create an invented BU. |
| Group account identifier validation or CE_DB_CONN_FAILURE | Retain exact error and owning source boundary. Do not convert a SQL/connection failure into a user-value error or claim universal uniqueness scope. |
| Lookup unavailable, auth/authz, transport or timeout | Distinguish unavailable from zero matches. Use the declared workflow; do not silently switch APIs or retry a mutation. |
| Failed import, partial persistence or unknown outcome | Preserve failed attempt, process identity and allowed evidence. Obtain fresh exact-task state before considering a fresh candidate; never reuse/resubmit the failed or uncertain candidate. |
| Terminal success with failed rows or unresolved warnings | Not success. Resolve the exact row/process result; verify all requested/preserved/unrelated state through a fresh export. |
| Cleanup unsupported | Disclose retained data and limitation; never call end dating physical deletion or claim restoration without evidence. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation result | Exact task, environment, normalized business changes, missing requirements, warnings and source limitations |
| Data Loader handoff | Current task rules and immutable business preview under the selected core protocol; approval must bind the exact candidate |
| Completion | Terminal import status, row counts, warnings/errors, fresh-export reconciliation, preservation and cleanup/retained-state result |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Material input/evidence unresolved | Do not construct a candidate or fabricate values, identifiers, defaults or lookup mappings |
| Preview or input changed | Do not reuse approval; use a fresh governed session/candidate |
| Outcome uncertain | Do not retry or resubmit automatically |
| Protected material | Do not persist credentials, tokens or protected session payloads; follow current core retention rules |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PI.GATE | step | 60 | execution_gate | ready->PI.DONE;blocked->PI.ERROR | PI.DESIGN | stop | Return validated task-rule results to the governing Data Loader workflow; this node authorizes no write |
| PI.DONE | terminal | 80 | terminal | none | PI.GATE | stop | Task validation results ready for the next governed workflow step, not import success |
| PI.ERROR | step | 90 | error_handler | issues->RETURN_ISSUES | none | stop | Any missing, blocked, invalid, unavailable or uncertain result |
| RETURN_ISSUES | terminal | 100 | terminal | none | PI.ERROR | stop | Return exact issues and safe next action without side effects |

## Reference and helper diagnostics

Distinguish incomplete evidence from proven-invalid data. A mismatch between helper pairs or verified context stops preparation and asks for correction; do not silently omit a selected helper. Preserve unavailable API receipts and any corroborating UI evidence without converting them into a false successful API match. Terminal import success and fresh exact-task reconciliation are still required; export/schema evidence alone never qualifies an import.

<!-- E2E-DISCOVERY:PI-GROUP-IDENTIFIER-001 -->
## Group identifier correction and application boundary

For affected group-account after-images, ask for an explicit NetworkInstrumentIdentifier when absent or blank and reject the exact literal null. Never generate/default the ID. For creates and actual identifier/type changes, reject exact visible conflicts against another group alias in the baseline or complete requested graph, excluding the same exact target. Baseline-owned value swaps/reassignment are not qualified; ask for a separately reviewed design without inventing a temporary value. Preserve unchanged IDs on unrelated updates. Do not apply group-only rules to other types or infer case folding, trimming, precision units, a public resolver or complete global uniqueness. Fusion owns hidden records, collation, races and database errors. Source: SRC-PI-GROUP-IDENTIFIER-CONTRACT.
