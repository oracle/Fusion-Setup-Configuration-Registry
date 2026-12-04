# Reporting RBS Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input or reference | Name the missing field or unresolved business value; no guessed resource, class or partial package |
| Existing identity | Distinguish complete no-op, explicit supported description update, create conflict and unknown state |
| Header/version success but element failure | Report actual persisted/missing components and known request identities; never assume rollback, delete, repair or replay |
| Date validation failure | Preserve original requested dates and input; classify native error separately from local validation. Do not add a day, change dates or call an unsupported route to obtain success |
| Lost response or transport failure | Stop writes; reconcile original IDs through supported read/status workflows; unknown outcome never authorizes resubmission |
| Partial update or translation mismatch | Keep business completion pending; compare all fields/languages and graph rows, not only header description or process status |
| Staged Job create | Report Stage 1 terminal status and independent export separately from pending Stage 2. If either fails or is uncertain, stop; never report full completion or automatically submit or retry. Preserve exact dates and graph, including same-day dates |
| Bulk | Reject the entire original package when any input, reference or graph is invalid; after initiation report actual per-object outcomes and partial persistence without assuming rollback or replaying |
| No-op first stage with follow-up | Stop with FOLLOWUP_REQUIRES_SEPARATE_REQUEST; produce no empty ZIP and do not report the complete business request as configured. Evaluate the explicit follow-up separately against fresh state and normal gates |
| Reference pagination | Use the declared REST framework version and exhaust bounded pages. A missing framework header previously caused repeated pages and a 100-page stop; the corrected header diagnostic returned one exact match and an empty next page. Treat the earlier result as a resolver defect, not a target absence or setup change |
| Host handoff or approval rejection | Reconcile any prior execution and confirm no submission before a new host validates original input. Never transfer approval or reconstruct provider receipts. Do not evade denial by changing hosts; require fresh validation, preview and explicit approval for the concrete action through the Data Loader workflow |
| Unsupported mapping | Explain the exact missing executable contract; do not reinterpret a resource type or complete setup through UI |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, authoritative evidence or approval missing | Resolve the named prerequisite at its owning gate |
| UNSUPPORTED | No declared operation/type mapping | Preserve state; source and review a contract before expanding scope |
| FAILED | Schema, preparation, process or verification failed | Retain permitted diagnostics and exact original input reference; no automatic replay |
| UNKNOWN | Submission or persistence uncertain | Reconcile the original request with read-only status and complete task export |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation | Business request, explicit versus omitted values, documented defaults, exact identity and evidence limits |
| Execution | Owning Loader receipt/status, no credentials or captured internal objects |
| Business result | Separate accepted initiation, terminal dataset status, native row diagnostics and independent saved graph |
| Preservation | Every protected group and unrequested field; blank versus N is not assumed equal |
| Review | Local tests or prepared input do not establish live Pass; unsupported/unexecuted coverage remains explicit |
| UI scope | R05/R15 supersession and the approved actual UI-field scope are recorded in the acceptance decision; optional class, alias and extra native fields unavailable in that UI are classified separately from observed UI-field parity |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing/unsupported route | No browser execution, arbitrary API/importer or prerequisite creation |
| Partial or uncertain result | No automatic retry, deletion, extra version or corrective replay |
| Working creation | No implied freeze, project assignment, allocation activation or summarization |
| Session boundary | No pillar-owned copies of provider internals or reconstructed receipts; persist only Core-prescribed artifacts and the Data Loader-managed execution evidence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RRBS.PREVIEW | step | 70 | execution_gate | ready->RRBS.VALIDATED;issues->RRBS.ISSUES | RRBS.DESIGN | stop | Require normal source validation, exact prepared-archive inspection and ordered task rules through the Data Loader workflow; return ready for preview, never approval |
| RRBS.VALIDATED | terminal | 80 | terminal | none | RRBS.PREVIEW | stop | VALIDATED_FOR_PREVIEW only; no execution or completion claim |
| RRBS.NO_CHANGE | terminal | 90 | terminal | none | RRBS.DESIGN | stop | ALREADY_CONFIGURED only from complete verified expected-state comparison; no write |
| RRBS.READ_RESULT | terminal | 95 | terminal | none | RRBS.DESIGN | stop | Return verified current state without applying defaults or writing |
| RRBS.REFUSED | terminal | 100 | terminal | none | none | stop | UNSUPPORTED with exact affected request and no mutation |
| RRBS.ISSUES | terminal | 110 | terminal | none | none | stop | MISSING or FAILED with evidence, missing requirement and safe next step |

## Controlled fixture inspection

`scripts/inspect_controlled_result.py` inspects synthetic acceptance data only. Its exact fixture schema requires `fixture_mode: true`, a request containing `name`, `version`, and unique `expected_elements`, and a result containing `process_status`, boolean `header` and `version`, and unique `elements`. It reports complete only when the status is COMPLETED, both parents are present, and the elements exactly match; otherwise it reports incomplete and disables automatic replay. This fixture inspector is not a Data Loader adapter or a classifier for ordinary live workflow results. Live outcomes require the declared status and independent readback workflow.

The same module exposes `validate_candidate_parent(expected_name, expected_version, elements)` for a request-bound candidate check. It rejects any candidate element whose header or version differs from that request, including when the wrong parent exists in the baseline. Global `prepare_original_input.validate_joins` checks referential existence and does not establish candidate ownership. The preparation helper calls this guard for the requested create candidate before joining it with baseline rows. Controlled tests cover the guard; this is not a claim of independent live import acceptance.
