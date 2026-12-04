# Manage Interest Tiers Error Handling

Create and update have SME-confirmed static support; this graph does not execute or certify a live mutation. No mutation-success terminal is authored because candidate-dependent runtime qualification remains incomplete. Delete/copy/cleanup remain unresolved, not source-proven unsupported.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Unresolved contract | Return named capability gap: blanks, DFF, Status domain, translations, resolver/runtime/release qualification, or unresolved delete/copy/cleanup. Preserve confirmed create/update support and omitted-row preservation; never blanket all operations as unproven |
| IEX:::DAYS_TO_ERROR | Report child DaysStart/DaysTo and strict less-than requirement; do not rewrite business ranges |
| IEX:::NO_BUCKET_NAME or IEX:::DUPE_BUCKET_NAME | Report header identity and reference-set context; exact helper duplicate/match behavior remains TBD |
| IEX:::IEX_AGING_STATUS or IEX:::IEX_INVALID_AGING_TYPE | Report exact source message and applicable validator condition; do not fabricate allowed codes |
| IEX:::NON_SEQUENTIAL_BUCKETS or IEX:::NONCONTIGUOUS_BUCKETS | Report affected header/child context and original error; no automatic resequence or retry |
| IEX:::IEX_INVALID_SETID | Stop with set-resolution context; a public set result alone is not task eligibility |
| Import exception | Reviewed import calls MigratorHelper.readXML(migStatus, this.getAgingBuckets(), boRootElement, -1, true, true), commits only when this AM name equals its root AM name, and catches exceptions with migStatus.setProcessingError(e.getLocalizedMessage()). No explicit rollback appears in that catch. Helper/framework transaction atomicity, partial-write and exact recovery contract TBD |
| Uncertain earlier write | Stop before retry; reconciliation and safe verification method TBD. Never replay automatically |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Named contract or authority unavailable | Resolve the named evidence gap and recompile; no readiness override inferred |
| MISSING / blocked | Requested capability lacks required qualification | Explain exact gap; static create/update support is confirmed. Delete/copy/cleanup unresolved; requested blank updates remain blocked pending qualification. Every translation mutation is blocked under C7 and cannot be enabled by override before lifecycle confirmation |
| FAILED | Source validation or observed import failure | Disclose sanitized evidence; safe recovery/verification remains TBD before retry |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Handoff | Exact AR_MANAGE_INTEREST_TIERS task, status, node/action, observed facts, blockers, verified side effects and one safe next action; no verified side effects exist from authoring |
| Preview | Create/update operation, exact immutable target, allowed field changes and omitted existing-row preservation are confirmed statically by SME-IT-C1–C5. Candidate-specific blank/domain/translation behavior, runtime verification and release compatibility TBD before live readiness |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Partial source or resolver | Do not create missing setup, invent codes/defaults, copy general-aging rows, expose credentials, or claim a successful import |
| Unqualified requested capability | Do not import/delete/copy/clean up/retry an affected unresolved capability, change immutable keys, serialize audit values, clear blank cells, or infer defaults. Confirmed create/update support remains subject to candidate and runtime gates |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IT.GATE | step | 60 | execution_gate | blocked->RETURN_ISSUES | IT.DESIGN | stop | Static create/update supported; candidate/runtime qualification still blocks live readiness; no mutation transition |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return MISSING or FAILED with named blockers and safe next action |

Sources: SME-IT-C1–C7: product SME confirmed the bounded C1–C7 review with “confirm all”; unresolved clauses remain unresolved.  SRC-CODE-AGING-HEADER-EO: AgingBucketsEO.xml field validators157–231, SetId validator458–482 and entity validators656–720; SRC-CODE-AGING-CHILD-EO: AgingBucketLinesEO.xml method validators560–590; CS-AGING-AM-IMPL: AgingServiceAMImpl.java importData286–340, specifically readXML330–331, root-AM commit334–335 and catch338–340. Exact capture revisions and internal source locations are retained in the external SourceRegister.
